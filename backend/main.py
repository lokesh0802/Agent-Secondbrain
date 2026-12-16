import hashlib
import json
import re
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from threading import Lock
from typing import Literal, Optional
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text
from .agent import Agent
from .config import Settings
from .db import Database
from .evaluation import run_suite, suite
from .flywheel import Flywheel
from .knowledge import Knowledge
from .linter import lint

class Ask(BaseModel):
    question: str = Field(min_length=3,max_length=4000)
    user_id: Optional[str] = None
    @field_validator('question')
    @classmethod
    def nonblank(cls,v):
        if len(v.strip())<3: raise ValueError('Enter a question with at least three characters')
        return v.strip()

class Feedback(BaseModel):
    conversation_id: str
    verdict: Literal['up','down','escalate']

class Correction(BaseModel):
    conversation_id: str
    correct_answer: str = Field(min_length=5,max_length=4000)
    root_cause: Literal['knowledge_gap','recipe_flaw','ambiguity']
    target_file: str
    proposed_body: str = Field(min_length=20,max_length=7600)
    must_contain: list[str] = Field(min_length=1,max_length=10)
    must_not_contain: list[str] = Field(default_factory=list,max_length=10)
    @field_validator('must_contain','must_not_contain')
    @classmethod
    def assertions(cls,v):
        if any(not s.strip() or len(s)>300 for s in v): raise ValueError('Assertions must be nonempty and at most 300 characters')
        return [s.strip() for s in v]

class Reject(BaseModel):
    reason: str = Field(min_length=5,max_length=1000)

class Resolution(BaseModel):
    outcome: str = Field(min_length=5,max_length=2000)

# Redact likely pasted secrets before persistence or provider calls.
def redact(question):
    question=re.sub(r'\b(?:gsk_|sk-)[A-Za-z0-9_-]{12,}', '[REDACTED]',question)
    question=re.sub(r'(?i)((?:password|api_key|secret|access_token)\s*[:=]\s*)[^\s,;]+',r'\1[REDACTED]',question)
    return question

def create_app(settings=None):
    settings=settings or Settings(); settings.validate()
    db=Database(settings.database_url); agent=Agent(settings,db); flywheel=Flywheel(settings,db,agent)
    users=json.loads((settings.data_dir/'personas/users.json').read_text())['users']
    user_map={u['id']:u for u in users}
    app=FastAPI(title='TechNova Second Brain',version='1.0.0')
    app.state.db=db; app.state.agent=agent; app.state.settings=settings
    app.add_middleware(CORSMiddleware,allow_origins=settings.origins,allow_methods=['GET','POST'],allow_headers=['Authorization','Content-Type','X-Demo-User'],allow_credentials=False)
    limits=defaultdict(deque); lock=Lock()

    def identity(authorization: Optional[str]=Header(default=None),x_demo_user:Optional[str]=Header(default=None)):
        id=None
        if settings.mode=='demo':
            id=x_demo_user or 'u-001'
        elif authorization and authorization.startswith('Bearer '):
            id=settings.token_hashes.get(hashlib.sha256(authorization[7:].encode()).hexdigest())
        if id not in user_map:
            raise HTTPException(401,'Authentication required')
        return user_map[id]

    def permission(name):
        def check(user=Depends(identity)):
            if name not in user['permissions']: raise HTTPException(403,'Requires '+name+' permission')
            return user
        return check

    def own_question(id,user):
        row=db.get(id)
        if not row or row['kind']!='question': raise HTTPException(404,'Question not found')
        if row['actor']!=user['id'] and not any(p in user['permissions'] for p in ('correct','admin')):
            raise HTTPException(403,'You may only access your own questions')
        return row

    @app.get('/healthz')
    def health(): return {'status':'ok'}

    @app.get('/readyz')
    def ready():
        with db.engine.connect() as c: c.execute(text('SELECT 1'))
        return {'status':'ready','knowledge_files':len(Knowledge(settings.data_dir,db).docs)}

    @app.get('/api/config')
    def config(): return {'mode':settings.mode,'answer_mode':settings.llm_mode,'company':'TechNova Labs','data_label':'Fictional company data supplied with the project'}

    @app.get('/api/users')
    def directory(user=Depends(identity)):
        return users if settings.mode=='demo' else [user]

    @app.get('/api/me')
    def me(user=Depends(identity)): return user

    @app.post('/api/ask')
    @app.post('/ask',include_in_schema=False)
    def ask(body:Ask,user=Depends(permission('ask'))):
        if body.user_id and body.user_id!=user['id']: raise HTTPException(403,'user_id must match authenticated identity')
        with lock:
            bucket=limits[user['id']]; t=time.monotonic()
            while bucket and t-bucket[0]>60: bucket.popleft()
            if len(bucket)>=30: raise HTTPException(429,'Please wait before asking another question',headers={'Retry-After':'60'})
            bucket.append(t)
        answer=agent.answer(redact(body.question)); id=db.put('question',answer,user['id'])
        db.audit('question.asked',user['id'],{'question_id':id,'status':answer['status']})
        return {'id':id,**answer}

    @app.get('/api/history')
    def history(user=Depends(identity)):
        return [{'id':r['id'],'created_at':r['created_at'],**r['payload']} for r in reversed(db.list('question')) if r['actor']==user['id']][:100]

    @app.post('/api/feedback')
    def feedback(body:Feedback,user=Depends(identity)):
        own_question(body.conversation_id,user)
        db.put('feedback',body.model_dump(),user['id'],id=f'feedback:{user["id"]}:{body.conversation_id}')
        db.audit('feedback.'+body.verdict,user['id'],{'question_id':body.conversation_id})
        return {'saved':True,'message':'Sent to the SME review queue.' if body.verdict!='up' else 'Thanks — feedback saved.'}

    @app.get('/api/review-queue')
    def queue(user=Depends(permission('correct'))):
        flags={r['payload']['conversation_id'] for r in db.list('feedback') if r['payload']['verdict']!='up'}
        resolved={r['payload']['question_id'] for r in db.list('resolution')}
        return [{'id':r['id'],'created_at':r['created_at'],'actor':r['actor'],**r['payload'],'flagged':r['id'] in flags} for r in reversed(db.list('question')) if r['id'] not in resolved and (r['id'] in flags or r['payload']['status'] in ('gap','escalated'))]

    @app.post('/api/review-queue/{id}/resolve')
    def resolve(id:str,body:Resolution,user=Depends(permission('approve'))):
        own_question(id,user)
        db.put('resolution',{'question_id':id,'outcome':body.outcome},user['id'])
        db.audit('escalation.resolved',user['id'],{'question_id':id,'outcome':body.outcome})
        return {'resolved':True}

    @app.get('/api/corrections')
    def corrections(user=Depends(permission('correct'))):
        return [{'id':r['id'],'submitted_by':r['actor'],'created_at':r['created_at'],**r['payload']} for r in reversed(db.list('correction'))]

    @app.post('/api/corrections')
    @app.post('/correct',include_in_schema=False)
    def correct(body:Correction,user=Depends(permission('correct'))): return flywheel.create(body,user)

    @app.post('/api/corrections/{id}/compile')
    @app.post('/compile/{id}',include_in_schema=False)
    def compile(id:str,user=Depends(permission('correct'))): return flywheel.compile(id,user)

    @app.post('/api/corrections/{id}/revise')
    def revise(id:str,body:Correction,user=Depends(permission('correct'))):
        if flywheel.get(id)['payload']['question_id']!=body.conversation_id:
            raise HTTPException(422,'Correction question cannot be changed')
        return flywheel.revise(id,body,user)

    @app.post('/api/corrections/{id}/checks')
    @app.post('/validate/{id}',include_in_schema=False)
    def checks(id:str,user=Depends(permission('correct'))): return flywheel.check(id,user)

    @app.post('/api/corrections/{id}/approve')
    @app.post('/approve/{id}',include_in_schema=False)
    def approve(id:str,user=Depends(permission('approve'))): return flywheel.approve(id,user)

    @app.post('/api/corrections/{id}/reject')
    def reject(id:str,body:Reject,user=Depends(permission('approve'))):
        with db.engine.begin() as conn:
            db.lock(conn); row=flywheel.get(id,conn); p=row['payload']
            if p['status'] in ('merged','rejected'): raise HTTPException(409,'Correction is already closed')
            p.update(status='rejected',rejection_reason=body.reason)
            db.put('correction',p,row['actor'],id,conn); db.audit('correction.rejected',user['id'],{'correction_id':id,'reason':body.reason},conn)
        return {'id':id,**p}

    @app.get('/api/corrections/{id}/patch',response_class=PlainTextResponse)
    def patch(id:str,user=Depends(permission('correct'))):
        p=flywheel.get(id)['payload']
        if 'diff' not in p: raise HTTPException(409,'Compile the correction first')
        return p['diff']['patch']

    @app.get('/api/knowledge/tree')
    def tree(user=Depends(identity)): return Knowledge(settings.data_dir,db).graph()['nodes']

    @app.get('/api/knowledge/graph')
    @app.get('/knowledge/graph',include_in_schema=False)
    def graph(user=Depends(identity)): return Knowledge(settings.data_dir,db).graph()

    @app.get('/api/knowledge/file')
    def file(path:str,user=Depends(identity)):
        doc=Knowledge(settings.data_dir,db).by_path(path)
        if not doc: raise HTTPException(404,'Knowledge file not found')
        return {'path':doc.path,'raw':doc.raw,'body':doc.body,'meta':doc.meta}

    @app.get('/api/tests')
    def tests(category:Optional[str]=None,type:Optional[str]=None,q:str='',user=Depends(permission('admin'))):
        return [t for t in suite(settings,db) if (not category or t.get('category')==category) and (not type or t['type']==type) and q.lower() in t['question'].lower()]

    @app.post('/api/tests/run')
    def test_run(user=Depends(permission('admin'))):
        result=run_suite(settings,db,agent); result['linter']=lint(Knowledge(settings.data_dir,db))
        db.put('test_run',result,user['id']); db.audit('tests.run',user['id'],{'passed':result['passed'],'total':result['total']})
        return result

    @app.get('/api/metrics')
    @app.get('/metrics',include_in_schema=False)
    def metrics(user=Depends(permission('admin'))):
        questions=db.list('question'); feedback=db.list('feedback'); corrections=db.list('correction'); runs=db.list('test_run')
        rated=[r for r in feedback if r['payload']['verdict'] in ('up','down')]
        latest=runs[-1]['payload'] if runs else None
        fingerprint=Knowledge(settings.data_dir,db).fingerprint
        if latest and latest['knowledge_fingerprint']!=fingerprint: latest=None
        return {'questions':len(questions),'helpful_rate':sum(r['payload']['verdict']=='up' for r in rated)/len(rated) if rated else None,'rated_answers':len(rated),'accuracy':None,'tokens_per_answer':round(sum(r['payload']['trace']['tokens_loaded'] for r in questions)/len(questions)) if questions else None,'fixes_merged':sum(r['payload']['status']=='merged' for r in corrections),'regression_pass_rate':latest['passed']/latest['total'] if latest else None,'suite_size':len(suite(settings,db)),'gaps':sum(r['payload']['status']=='gap' for r in questions),'sample':json.loads((settings.data_dir/'metrics/launch-metrics.json').read_text()),'sample_label':'Illustrative launch metrics from supplied data, not live measurements'}

    @app.get('/api/audit')
    def audit(user=Depends(permission('admin'))): return list(reversed(db.list('audit')))[:200]

    @app.get('/api/examples')
    def examples(user=Depends(identity)):
        return {'conversations':json.loads((settings.data_dir/'conversations/sample-conversations.json').read_text())['conversations'],'corrections':json.loads((settings.data_dir/'corrections/sample-corrections.json').read_text())['corrections'],'label':'Historical fictional fixtures; not live pipeline results'}
    return app

app=create_app()
