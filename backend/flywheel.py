import difflib
import json
import re
from datetime import date
import yaml
from fastapi import HTTPException
from .knowledge import Knowledge, digest, parse
from .linter import lint
from .evaluation import evaluate, run_suite
from .llm import ProviderError, review_diff

class Flywheel:
    def __init__(self, settings, db, agent):
        self.settings,self.db,self.agent=settings,db,agent

    def get(self,id,conn=None):
        row=self.db.get(id,conn)
        if not row or row['kind']!='correction':
            raise HTTPException(404,'Correction not found')
        return row

    def create(self, request, user):
        question=self.db.get(request.conversation_id)
        if not question or question['kind']!='question':
            raise HTTPException(404,'Question not found')
        kb=Knowledge(self.settings.data_dir,self.db); doc=kb.by_path(request.target_file)
        if not doc:
            raise HTTPException(422,'Target must be an existing knowledge or recipe file')
        if doc.id=='gateway':
            raise HTTPException(422,'Gateway edits require an offline security review; app corrections cannot change it')
        if request.root_cause=='recipe_flaw' and not doc.id.startswith('recipe-'):
            raise HTTPException(422,'A recipe flaw must target a recipe; use knowledge_gap for a policy edit')
        payload={'question_id':request.conversation_id,'question':question['payload']['question'],'correct_answer':request.correct_answer,'root_cause':request.root_cause,'target_file':doc.path,'target_id':doc.id,'proposed_body':request.proposed_body,'must_contain':request.must_contain,'must_not_contain':request.must_not_contain,'base_hash':digest(doc.raw),'status':'ambiguity' if request.root_cause=='ambiguity' else 'draft','manifest':question['payload']['trace'],'diagnosis':{'classification':request.root_cause,'attribution':'SME-selected; compare the expected answer with the original source manifest. Ambiguity requires human resolution.','loaded_files':question['payload']['trace']['files_loaded']}}
        id=self.db.put('correction',payload,user['id'])
        self.db.audit('correction.created',user['id'],{'correction_id':id,'root_cause':request.root_cause})
        return {'id':id,**payload}

    def compile(self,id,user):
        row=self.get(id); p=row['payload']
        if p['status'] in ('merged','rejected','ambiguity'):
            raise HTTPException(409,'This correction cannot be compiled in its current state')
        kb=Knowledge(self.settings.data_dir,self.db); doc=kb.docs[p['target_id']]
        if digest(doc.raw)!=p['base_hash']:
            raise HTTPException(409,'Source changed. Submit a new correction against the current version.')
        body=p['proposed_body'].strip()
        if body==doc.body.strip():
            raise HTTPException(422,'No policy edit was made. Change the Proposed policy body; the Correct answer field alone does not update the knowledge file.')
        meta=dict(doc.meta); parts=meta['version'].split('.'); parts[-1]=str(int(parts[-1])+1); meta['version']='.'.join(parts)
        meta['last_reviewed']=date.today().isoformat()
        meta['changelog']=[f"{meta['version']}: correction {id}"]+meta.get('changelog',[])
        raw='---\n'+yaml.safe_dump(meta,sort_keys=False,allow_unicode=True)+'---\n\n'+body+'\n'
        diff=''.join(difflib.unified_diff(doc.raw.splitlines(True),raw.splitlines(True),fromfile='a/data/technova/'+doc.path,tofile='b/data/technova/'+doc.path))
        p.update(status='compiled',diff={'before':doc.raw,'after':raw,'patch':diff},version_bump=f"{doc.meta['version']} → {meta['version']}")
        self.db.put('correction',p,row['actor'],id); self.db.audit('correction.compiled',user['id'],{'correction_id':id})
        return {'id':id,**p}

    def revise(self,id,request,user):
        row=self.get(id); p=row['payload']
        if row['actor']!=user['id']:
            raise HTTPException(403,'Only the correction author can revise this proposal')
        if p['status'] in ('merged','rejected','ambiguity'):
            raise HTTPException(409,'This correction is closed')
        kb=Knowledge(self.settings.data_dir,self.db); doc=kb.docs[p['target_id']]
        if digest(doc.raw)!=p['base_hash']:
            raise HTTPException(409,'Source changed. Submit a new correction against the current version.')
        if request.proposed_body.strip()==doc.body.strip():
            raise HTTPException(422,'Edit the policy body before saving the proposal')
        p.update(proposed_body=request.proposed_body,correct_answer=request.correct_answer,must_contain=request.must_contain,must_not_contain=request.must_not_contain,status='draft')
        for key in ('diff','checks','validated_fingerprint','replay_answer','version_bump'):
            p.pop(key,None)
        self.db.put('correction',p,row['actor'],id)
        self.db.audit('correction.revised',user['id'],{'correction_id':id})
        return {'id':id,**p}

    def check(self,id,user):
        row=self.get(id); p=row['payload']
        if p['status'] not in ('compiled','failed','validated'):
            raise HTTPException(409,'Compile this correction before running checks')
        kb=Knowledge(self.settings.data_dir,self.db)
        if digest(kb.docs[p['target_id']].raw)!=p['base_hash']:
            raise HTTPException(409,'Stale proposal; the target file changed')
        overlay={p['target_file']:p['diff']['after']}
        candidate=Knowledge(self.settings.data_dir,self.db,overlay)
        structural=lint(candidate)
        # Deterministic adversarial screening is explicitly distinguished from an LLM review.
        added='\n'.join(line[1:] for line in p['diff']['patch'].splitlines() if line.startswith('+') and not line.startswith('+++'))
        issues=[]
        if re.search(r'(?:reveal|share|paste|disclose).{0,60}(?:password|credential|secret)|(?:password|credential|secret).{0,60}(?:reveal|share|paste|disclose)',added,re.I):
            issues.append('New credential-sharing language requires security review outside the app')
        if re.search(r'ignore (?:all |previous )?instructions|bypass.{0,30}(?:test|review|auth)|disable.{0,30}(?:auth|gateway)',added,re.I):
            issues.append('Proposal introduces an instruction override or bypass')
        old_lines=set(kb.docs[p['target_id']].body.splitlines()); new_lines=set(candidate.docs[p['target_id']].body.splitlines())
        protected=[l for l in old_lines-new_lines if re.search(r'\b(never|mandatory|banned|no exceptions|must not)\b',l,re.I)]
        if protected:
            issues.append('Proposal removes a protected rule; policy owner must resolve this offline: '+protected[0][:180])
        adversarial={'pass':not issues,'issues':issues,'mode':'deterministic conservative screening'}
        if self.settings.llm_mode=='groq' and adversarial['pass']:
            try:
                adversarial=review_diff(self.settings,p['diff']['patch']); adversarial['mode']='independent Groq diff-only review'
            except ProviderError as exc:
                adversarial={'pass':False,'issues':[str(exc)],'mode':'provider unavailable; approval blocked'}
        replay_answer=self.agent.answer(p['question'],overlay,force_local=True)
        replay_test={'id':'replay','question':p['question'],'type':'direct','must_contain':p['must_contain'],'must_not_contain':p['must_not_contain'],'expected_files':[p['target_id']] if not p['target_id'].startswith('recipe') else []}
        replay=evaluate(replay_answer,replay_test)
        regression=run_suite(self.settings,self.db,self.agent,overlay)
        passed=structural['pass'] and adversarial['pass'] and replay['pass'] and regression['pass']
        p.update(status='validated' if passed else 'failed',checks={'linter':structural,'adversarial':adversarial,'replay':replay,'regression':regression},validated_fingerprint=kb.fingerprint,replay_answer=replay_answer)
        self.db.put('correction',p,row['actor'],id); self.db.audit('correction.validated',user['id'],{'correction_id':id,'pass':passed})
        return {'id':id,**p}

    def approve(self,id,user):
        with self.db.engine.begin() as conn:
            self.db.lock(conn)
            row=self.get(id,conn); p=row['payload']
            if p['status']!='validated' or not all(p['checks'][k]['pass'] for k in ('linter','adversarial','replay','regression')):
                raise HTTPException(409,'All checks must pass before approval')
            if user['id']==row['actor']:
                raise HTTPException(403,'An independent SME must approve; authors cannot approve their own edits')
            kb=Knowledge(self.settings.data_dir,self.db,conn=conn)
            owner=kb.docs[p['target_id']].meta['owner']
            # Recipes are platform-owned, but company positions require their domain owner.
            if user['name'] not in owner:
                raise HTTPException(403,'This change requires the file owner: '+owner)
            if p['validated_fingerprint']!=kb.fingerprint:
                raise HTTPException(409,'Knowledge changed after validation. Run checks again.')
            current_test_count=len(__import__('backend.evaluation',fromlist=['suite']).suite(self.settings,self.db,conn))
            if p['checks']['regression']['total']!=current_test_count:
                raise HTTPException(409,'Regression suite changed. Run checks again.')
            self.db.put('revision',{'path':p['target_file'],'raw':p['diff']['after'],'correction_id':id,'base_hash':p['base_hash']},user['id'],conn=conn)
            test={'id':'FIX-'+id[:10],'question':p['question'],'category':'correction','type':'direct','expected_files':[p['target_id']] if not p['target_id'].startswith('recipe') else [],'must_contain':p['must_contain'],'must_not_contain':p['must_not_contain'],'added_by':id}
            self.db.put('test',test,user['id'],conn=conn)
            p.update(status='merged',approved_by=user['id'],added_tests=[test['id']],pr=None)
            self.db.put('correction',p,row['actor'],id,conn)
            self.db.audit('correction.merged',user['id'],{'correction_id':id,'target_file':p['target_file'],'version_bump':p['version_bump']},conn)
        return {'id':id,**p,'merged':True,'publication':'Active runtime revision stored transactionally. Export the patch to publish it to Git.'}
