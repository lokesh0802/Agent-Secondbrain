import re
from .knowledge import Knowledge

def lint(kb: Knowledge):
    errors, warnings = [], []
    known = set(kb.docs) | {'routing-index'}
    for doc in kb.docs.values():
        required = ('id','title','version','owner','last_reviewed','depends_on','referenced_by')
        for field in required:
            if field not in doc.meta:
                errors.append(f'{doc.id}: missing {field}')
        if not re.fullmatch(r'\d+\.\d+\.\d+', str(doc.meta.get('version',''))):
            errors.append(f'{doc.id}: invalid semantic version')
        if len(doc.raw.encode()) > 8192:
            errors.append(f'{doc.id}: exceeds 8 KB budget')
        for key in ('depends_on','referenced_by'):
            refs = doc.meta.get(key, [])
            if not isinstance(refs, list):
                errors.append(f'{doc.id}: {key} must be a list')
                continue
            for ref in refs:
                if ref not in known:
                    errors.append(f'{doc.id}: dangling {key}: {ref}')
        for ref in doc.meta.get('depends_on', []):
            if ref in kb.docs and doc.id not in kb.docs[ref].meta.get('referenced_by', []):
                errors.append(f'{ref}: missing reverse reference to {doc.id}')
    visited, active = set(), set()
    def visit(id, trail):
        if id in active:
            errors.append('Dependency cycle: ' + ' → '.join(trail + [id])); return
        if id in visited or id not in kb.docs:
            return
        active.add(id)
        for child in kb.docs[id].meta.get('depends_on', []):
            visit(child, trail + [id])
        active.remove(id); visited.add(id)
    for id in kb.docs:
        visit(id, [])
    for entry in kb.routing['entries']:
        if entry['file'] not in known:
            errors.append('Routing points at missing file: ' + entry['file'])
    return {'pass': not errors, 'errors': errors, 'warnings': warnings, 'files_checked': len(kb.docs)}
