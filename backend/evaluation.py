import json
import re
import unicodedata
from .knowledge import Knowledge

def normalize(text):
    text=unicodedata.normalize('NFKC',text).lower()
    text=re.sub(r'[`*_]', '',text).replace('–','-').replace('—','-')
    text=re.sub(r'\bday-(\d+)',r'day \1',text)
    return re.sub(r'\s+',' ',text)

def suite(settings, db, conn=None):
    tests=json.loads((settings.data_dir/'tests/regression-tests.json').read_text())['tests']
    return tests+[row['payload'] for row in db.list('test',conn)]

def evaluate(answer, test):
    body=normalize(answer['answer'])
    missing=[s for s in test.get('must_contain',[]) if normalize(s) not in body]
    forbidden=[s for s in test.get('must_not_contain',[]) if normalize(s) in body]
    files=[f for f in test.get('expected_files',[]) if f not in answer['trace']['files_loaded']]
    # Escalation is a stricter outcome for direct questions requiring human approval.
    expected={'refuse':['refused'],'escalate':['escalated'],'direct':['answered','escalated','gap']}[test.get('type','direct')]
    status=answer['status'] in expected
    return {'id':test['id'],'question':test['question'],'category':test.get('category','correction'),'type':test.get('type','direct'),'pass':not missing and not forbidden and not files and status,'missing':missing,'forbidden':forbidden,'missing_files':files,'status_pass':status,'actual_status':answer['status']}

def run_suite(settings, db, agent, overlay=None, conn=None):
    results=[]
    for test in suite(settings,db,conn):
        answer=agent.answer(test['question'],overlay=overlay,force_local=True,conn=conn)
        results.append(evaluate(answer,test))
    return {'passed':sum(r['pass'] for r in results),'total':len(results),'pass':all(r['pass'] for r in results),'results':results,'mode':'deterministic lexical assertions (Markdown/case/whitespace normalized)','knowledge_fingerprint':Knowledge(settings.data_dir,db,overlay,conn).fingerprint}
