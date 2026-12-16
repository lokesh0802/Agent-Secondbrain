import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
import yaml

@dataclass
class Document:
    path: str
    raw: str
    meta: dict
    body: str

    @property
    def id(self):
        return self.meta['id']

    @property
    def sections(self):
        parts = re.split(r'^## (.+)$', self.body, flags=re.M)
        return [(parts[i].strip(), parts[i+1].strip()) for i in range(1, len(parts), 2)] or [(self.meta['title'], self.body)]

def parse(path, raw):
    if not raw.startswith('---\n'):
        raise ValueError(f'{path}: missing YAML frontmatter')
    parts = raw.split('---', 2)
    if len(parts) != 3:
        raise ValueError(f'{path}: incomplete YAML frontmatter')
    meta = yaml.safe_load(parts[1])
    if not isinstance(meta, dict):
        raise ValueError(f'{path}: frontmatter must be an object')
    return Document(str(path), raw, meta, parts[2].strip())

def digest(raw):
    return hashlib.sha256(raw.encode()).hexdigest()

class Knowledge:
    def __init__(self, root, db=None, overlay=None, conn=None):
        self.root = Path(root)
        self.docs = {}
        revisions = {}
        if db:
            for row in db.list('revision', conn):
                revisions[row['payload']['path']] = row['payload']['raw']
        revisions.update(overlay or {})
        for folder in ('knowledge', 'recipes'):
            for p in sorted((self.root / folder).rglob('*.md')):
                rel = str(p.relative_to(self.root))
                doc = parse(rel, revisions.get(rel, p.read_text()))
                if doc.id in self.docs:
                    raise ValueError('Duplicate knowledge ID: ' + doc.id)
                self.docs[doc.id] = doc
        self.routing = json.loads((self.root / 'knowledge/routing-index.json').read_text())
        self.fingerprint = digest(''.join(d.raw for d in self.docs.values()) + json.dumps(self.routing, sort_keys=True))

    def by_path(self, path):
        return next((d for d in self.docs.values() if d.path == path or d.id == path), None)

    def graph(self):
        return {'nodes': [dict(id=d.id, path=d.path, **{k: str(d.meta.get(k, '')) for k in ('title','version','owner','risk_level')}) for d in self.docs.values()], 'edges': [{'source': d.id, 'target': ref, 'kind': 'depends_on'} for d in self.docs.values() for ref in d.meta.get('depends_on', [])]}
