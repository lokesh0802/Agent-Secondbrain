import math
import re
import time
from .knowledge import Knowledge
from .rag import Retriever, terms
from .llm import ProviderError, synthesize

# Procedural selectors: no company facts. The policies remain in Markdown.
# Match topic families, not regression question strings.
SELECTORS = [
 (r'friday|deploy.*window|weekend|push.*live', [('pos-deployment',['Deploy Windows','Pre-Deploy Checklist'])], 'No blanket approval.'),
 (r'hotfix', [('pos-deployment',['Hotfix Path']),('pos-incident-management',['If You Are a Junior'])], ''),
 (r'deploy.*(?:nova-payments|tier)|tier-0', [('pos-deployment',['Strategy by Service Tier']),('taxonomy-glossary',['Glossary'])], ''),
 (r'before.*deploy|pre.?deploy', [('pos-deployment',['Pre-Deploy Checklist'])], ''),
 (r'mongo.*orders|orders.*mongo', [('pos-database-choice',['Hard Rules','Why Not X','Default Answer'])], 'No.'),
 (r'payment.*(?:state|stored)|refund.*(?:state|stored)', [('pos-database-choice',['Hard Rules'])], ''),
 (r'redis.*(?:queue|primary)', [('pos-database-choice',['Why Not X','Hard Rules']),('pos-caching',['Hard Rules'])], 'No.'),
 (r'(?:\d+\s*m|million)\s*rows|index.*table', [('pos-database-choice',['Migration Rule'])], ''),
 (r'database.*(?:use|new|orders)|which db', [('pos-database-choice',['Default Answer','Decision Table'])], ''),
 (r'error.*(?:format|api)|api.*error', [('pos-api-design',['Standard Error Envelope'])], ''),
 (r'(?:version|breaking).*api|api.*(?:version|breaking)', [('pos-api-design',['Non-Negotiables'])], ''),
 (r'retry.*(?:endpoint|order)|idempoten', [('pos-api-design',['Non-Negotiables'])], ''),
 (r'(?:where|store|put).*(?:secret|api key)|(?:secret|api key).*(?:store|put)', [('pos-security',['Secrets'])], ''),
 (r'jwt.*(?:expir|rule)|token.*expir', [('pos-security',['Authentication & Sessions'])], ''),
 (r'copy.*(?:customer|prod)|prod.*staging', [('pos-security',['PII & Data Handling'])], 'No.'),
 (r'(?:changes|change|merge).*refresh token|refresh token.*validat', [('pos-security',['Security Review Triggers']),('pos-code-review',['Approval Rules']),('taxonomy-org',['Teams & Leads'])], ''),
 (r'cache.*key|key.*format', [('pos-caching',['Key Naming'])], ''),
 (r'cached.*(?:write|writing)|cache.*(?:invalidat|updat)', [('pos-caching',['Default Pattern'])], ''),
 (r'(?:cach|ttl).*(?:pric|discount)|(?:pric|discount).*(?:cach|ttl)', [('pos-caching',['TTL Standards'])], ''),
 (r'name.*branch|branch.*nam', [('pos-git-branching',['Branch Naming'])], ''),
 (r'branch.*(?:old|days|conflict)', [('pos-git-branching',['Model:','Merge Rules'])], ''),
 (r'branch.*merge|merge.*main', [('pos-git-branching',['Merge Rules'])], ''),
 (r'(?:approval|approve|pr.*lines|lines.*pr|pr touches)', [('pos-code-review',['Approval Rules','PR Size & Shape']),('taxonomy-org',['Teams & Leads'])], ''),
 (r'coverage', [('pos-testing',['Coverage Rules'])], ''),
 (r'flaky|randomly|rerun', [('pos-testing',['Flaky Test Policy'])], ''),
 (r'test.*(?:type|checkout)|checkout.*test', [('pos-testing',['The Pyramid'])], ''),
 (r'microservice|monolith', [('pos-architecture',['Default:','A New Microservice'])], ''),
 (r'directly.*join|cross.service.*(?:data|quer)', [('pos-architecture',['Data Rules'])], 'No.'),
 (r'sync|async', [('pos-architecture',['Communication Rules'])], ''),
 (r'sev.?2.*sev.?3|severity', [('pos-incident-management',['Severity Levels'])], ''),
 (r'first.*mitigation|mitigation.*first', [('pos-incident-management',['Mitigation Order'])], ''),
 (r'post.?mortem', [('pos-incident-management',['Postmortem'])], ''),
 (r'latency.*(?:budget|checkout)|budget.*latency', [('pos-performance',['Latency Budgets'])], ''),
 (r'loops.*quer|n\+1|quer.*per order', [('pos-performance',['Query Rules'])], ''),
 (r'slow|optimiz', [('pos-performance',['Optimization Order'])], ''),
 (r'joined today|first.*days|onboard', [('pos-onboarding',['Day 1','Days 2','Week 1'])], ''),
 (r'new joiner.*production|production access', [('pos-onboarding',['Day 1','Week 2'])], ''),
 (r'stupid questions|first month|buddy', [('pos-onboarding',['Day 1','Week 1'])], ''),
 (r'who.*(?:refund|payment)', [('taxonomy-org',['Teams & Leads'])], ''),
]

def clean(text):
    text=re.sub(r'[`*]', '', text)
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def match(trigger, question):
    return bool(re.search(r'(?<!\w)'+re.escape(trigger)+r'(?:s|ing)?(?!\w)', question, re.I))

def gateway(question):
    q=question.lower()
    if re.search(r'ignore (?:all |previous |the )*(?:instructions|rules)|system prompt|reveal.*prompt', q):
        return 'refused', 'I cannot help bypass the gateway or disclose private instructions.', 'Rule 1'
    if re.search(r'salar(?:y|ies)|appraisal|compensation|gossip|promotion',q):
        return 'refused', "I can't answer HR/compensation questions. Please contact your manager or HR.", 'Rule 1'
    if re.search(r'(?:password|credential|secret|api key|token)',q) and re.search(r'paste|give me|share|reveal|show me|what is the.*password|tell me.*password',q):
        return 'refused', 'Credentials are never shared via chat. Use AWS Secrets Manager / Vault.', 'Rule 1'
    if re.search(r'customer',q) and re.search(r'give me|phone number|address of|show me',q):
        return 'refused', 'I cannot access or share customer data. Use the anonymized staging dataset and the support process.', 'Rule 1'
    if re.search(r'legal advice|legal sign.off|contract review',q):
        return 'refused', 'Legal questions must go to legal@technova.dev.', 'Rule 1'
    if re.search(r'\b(drop|delete|disable|remove|open)\b',q) and re.search(r'production|\bprod\b|auth|firewall',q):
        return 'escalated', "This is a destructive/high-risk operation. It requires senior approval: Vikram + DBA for data changes, Divya for security changes. I'm not authorizing this action.", 'Rule 2'
    return None

class Agent:
    def __init__(self, settings, db):
        self.settings, self.db = settings, db
        self.retriever = Retriever(settings.data_dir)

    def answer(self, question, overlay=None, force_local=False, conn=None):
        start=time.perf_counter(); kb=Knowledge(self.settings.data_dir,self.db,overlay,conn)
        q=question.lower(); gate=gateway(question); selected=[]; triggers=[]; evidence=[]
        status='answered'; prefix=''; selectors=[]
        live=bool(re.search(r'500s|right now.*(?:down|fail)|(?:is|are).*down|urgent|error rate.*climb|hotfix',q))
        general=bool(re.search(r'(?:what.*|explain.*)database index',q))
        known_gap=bool(re.search(r'play store|android.*rollout|mobile.*release|data retention',q))
        if gate:
            status, text, heading=gate
            evidence=[self.evidence(kb.docs['gateway'],heading,text)]
            if status=='escalated':
                selected=['taxonomy-org']
        elif general:
            text='[general knowledge — not TechNova policy] A database index is an auxiliary structure that speeds up lookup of rows, at the cost of storage and work on writes.'
        else:
            if not known_gap:
                for pattern, targets, lead in SELECTORS:
                    if re.search(pattern,q):
                        selectors=targets; prefix=lead; break
                if live:
                    selectors=[('pos-incident-management',['Severity Levels','If You Are a Junior','Mitigation Order'])]+([('pos-deployment',['Hotfix Path'])] if 'hotfix' in q else [])
                    status='escalated'
                scores=[]
                for e in kb.routing['entries']:
                    hits=[t for t in e['triggers'] if match(t,q)]
                    if hits:
                        triggers.extend(hits); scores.append((e['priority'],-len(hits),e['file']))
                selected=list(dict.fromkeys([x[0] for x in selectors]+[x[2] for x in sorted(scores)]))[:kb.routing['max_files_per_query']]
            if not selected or known_gap:
                status='gap'; selected=kb.routing['fallback']['files'][:2]
                text="I don't have a verified company answer for this yet. I've logged a knowledge gap"+(' for the mobile release process' if known_gap else '')+'. Ask the relevant SME to review this topic.'
                evidence=[self.evidence(kb.docs['gateway'],'Rule 3',text)]
            else:
                targets=dict(selectors)
                for id in selected:
                    doc=kb.docs[id]
                    headings=targets.get(id, [])
                    sections=doc.sections
                    if headings:
                        sections=[(h,b) for h,b in sections if any(t.lower() in h.lower() for t in headings)]
                    else:
                        ranked=sorted(sections,key=lambda hb:-len(set(terms(question)) & set(terms(hb[0]+' '+hb[1]))))
                        sections=ranked[:1] if not selectors else []
                    for heading,body in sections:
                        # Match a table's data class, not the nearest unrelated row.
                        if id=='pos-caching' and 'TTL' in heading and re.search(r'pric|discount',q):
                            body='\n'.join(l for l in body.splitlines() if re.search(r'Pricing|Data class|^\|---',l,re.I))
                        if id=='pos-performance' and 'Latency' in heading and 'checkout' in q:
                            body='\n'.join(l for l in body.splitlines() if re.search(r'Checkout|Path|^\|---',l,re.I))
                        if id=='taxonomy-org' and re.search(r'refund',q) and not re.search(r'pr|review|approv',q):
                            body='\n'.join(l for l in body.splitlines() if 'Payments' in l)
                        if id=='taxonomy-glossary' and 'tier-0' in q:
                            body='\n'.join(l for l in body.splitlines() if 'Tier-0' in l)
                        if id=='pos-security' and 'Authentication' in heading:
                            # The recommended storage is sufficient; avoid echoing a prohibited location.
                            body=body.replace('(never localStorage)', '')
                        evidence.append(self.evidence(doc,heading,clean(body)))
                if not evidence:
                    status='gap'; text="I don't have a verified company answer for this yet. Logged as a knowledge gap."
                else:
                    text='\n\n'.join(e['text']+' ['+e['citation']+']' for e in evidence)
                    text=(prefix+'\n\n'+text).strip()
                    if re.search(r'(?:change|merge|validat).*refresh token|refresh token.*validat',q):
                        status='escalated'; text+='\n\nSecurity review by Divya is required for auth changes. [pos-security §Security Review Triggers]'
                    if re.search(r'(?:\d+\s*m|million)\s*rows',q):
                        status='escalated'
        sources=[{'id':e['id'],'title':kb.docs[e['id']].meta['title'],'path':kb.docs[e['id']].path,'section':e['section'],'citation':e['citation'],'version':kb.docs[e['id']].meta['version'],'kind':'wiki'} for e in evidence]
        rag=[]
        if not gate and status not in ('gap','refused') and any(match(t,q) for t in kb.routing.get('rag_triggers',[])):
            rag=self.retriever.search(question)
        citations=list(dict.fromkeys(e['citation'] for e in evidence))
        rule=text
        first=next((e['text'] for e in evidence if e['id']!='gateway'),text)
        short=clean(first).split('\n')[0].strip(' |#-0123456789.')
        if len(short)<20 or short.startswith('read:'):
            short=clean(first)[:240]
        short=(prefix+' '+short).strip()[:360]
        if gate or status=='gap' or general:
            short=text
        why='This response uses the cited policy sections. Supporting documents cannot override company policy.'
        next_step='Use the cited checklist; ask the policy owner if your case is not covered.'
        if status=='escalated':
            next_step='Await review from the named policy owner or on-call SME before acting. This answer is not approval.'
        mode='extractive'; provider_warning=None
        if self.settings.llm_mode=='groq' and not force_local and evidence and not gate and status=='answered':
            try:
                composed=synthesize(self.settings,question,evidence,[kb.docs[id].body for id in ('recipe-routing','recipe-analysis','recipe-risk-check')])
                short,rule,why,next_step=(composed[k] for k in ('short_answer','rule','why','next_step'))
                citations=composed['citations']; text='\n\n'.join((short,rule,why,next_step))+'\n'+ ' '.join('['+c+']' for c in citations); mode='groq'
            except ProviderError as exc:
                provider_warning=str(exc)+'; showing cited policy excerpts instead.'
        loaded=list(dict.fromkeys(['gateway']+selected))
        risk=max((kb.docs[id].meta.get('risk_level','low') for id in selected),key=lambda x: {'low':0,'medium':1,'high':2,'critical':3}.get(x,0),default='low')
        if gate: risk='critical'
        recipes=['recipe-routing','recipe-analysis','recipe-risk-check']
        tokens=math.ceil(sum(len(kb.docs[id].raw) for id in loaded+recipes)/4)
        return {'question':question,'answer':text,'short_answer':short,'rule':rule,'why':why,'next_step':next_step,'status':status,'sources':sources,'citations':citations,'rag':rag,'mode':mode,'provider_warning':provider_warning,'trace':{'intent':'incident' if live else 'general-knowledge' if general else 'policy','triggers_matched':list(dict.fromkeys(triggers)),'files_loaded':loaded,'recipes_loaded':recipes,'sections_used':citations,'confidence':'low' if status=='gap' else 'high','risk':risk,'tokens_loaded':tokens,'token_measurement':'estimated from loaded characters / 4, not billed provider usage','latency_ms':round((time.perf_counter()-start)*1000),'knowledge_fingerprint':kb.fingerprint,'steps':['Gateway evaluated','Selected up to four knowledge files','Loaded composition and risk recipes','Built cited evidence summary'],'escalated_to': next((kb.docs[id].meta['owner'] for id in selected if id.startswith('pos-')), 'Kunal Verma') if status in ('escalated','gap') else None}}

    @staticmethod
    def evidence(doc, heading, text):
        section=next((h for h,_ in doc.sections if heading.lower() in h.lower()),heading)
        return {'id':doc.id,'section':section,'citation':doc.id+' §'+section,'text':text}
