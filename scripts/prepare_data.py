"""Normalize dependency metadata in the working copy; preserve the supplied pack."""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import yaml
from backend.knowledge import Knowledge
root=Path(__file__).resolve().parents[1]/'data/technova'
kb=Knowledge(root)
# These are conceptual cross-references, not prerequisite-loading dependencies.
remove={'taxonomy-stack':['pos-database-choice','pos-architecture'], 'pos-incident-management':['pos-deployment'], 'pos-code-review':['pos-git-branching','pos-testing'], 'pos-performance':['pos-caching','pos-database-choice']}
for id, refs in remove.items():
    d=kb.docs[id]
    d.meta['related_to']=sorted(set(d.meta.get('related_to',[])+refs))
    d.meta['depends_on']=[r for r in d.meta['depends_on'] if r not in refs]
for d in kb.docs.values():
    d.meta['referenced_by']=sorted(o.id for o in kb.docs.values() if d.id in o.meta.get('depends_on',[]))
    (root/d.path).write_text('---\n'+yaml.safe_dump(d.meta,sort_keys=False,allow_unicode=True)+'---\n\n'+d.body+'\n')
# Broaden phrasing coverage without embedding any answers in routing.
p=root/'knowledge/routing-index.json'; routing=json.loads(p.read_text())
extra={'pos-deployment':['friday','push','tier-0'], 'pos-database-choice':['stored','stores','index','rows','data store'], 'pos-caching':['cached','cache key'], 'pos-code-review':['approvals','pr size','pr touches'], 'pos-performance':['queries','loops','optimize'], 'pos-architecture':['sync','async','join','directly'], 'pos-onboarding':['stupid questions','production access','first month'], 'taxonomy-glossary':['tier-0']}
for e in routing['entries']:
    e['triggers']=list(dict.fromkeys(e['triggers']+extra.get(e['file'],[])))
routing['rag_triggers']=['runbook','rfc','postmortem','reference','adr']
p.write_text(json.dumps(routing,indent=2)+'\n')
print('Prepared dependency graph and routing aliases. Original pack untouched.')
