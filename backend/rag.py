"""Bounded lexical retrieval; supplemental documents never become policy."""
import math
import re
from collections import Counter
from .knowledge import parse

STOP = {'the','a','an','of','for','and','to','is','in','on','with','what','how','can','i','we','our','do','it','should','be','from','this','that','my','are','as'}
def terms(text):
    return [w for w in re.findall(r'[a-z0-9]+', text.lower()) if w not in STOP and len(w) > 1]

class Retriever:
    def __init__(self, root):
        self.chunks = []
        for p in sorted((root / 'rag').glob('*.md')):
            doc = parse(str(p.relative_to(root)), p.read_text())
            words = doc.body.split()
            for n, start in enumerate(range(0, len(words), 320)):
                chunk = ' '.join(words[start:start+384])
                self.chunks.append({'id': f'{doc.id}#{n+1}', 'title': doc.meta['title'], 'text': chunk, 'path': doc.path, 'kind': 'rag', 'metadata': doc.meta, 'counts': Counter(terms(chunk))})

    def search(self, question, limit=3):
        q = Counter(terms(question)); scored=[]; size=len(self.chunks)
        for chunk in self.chunks:
            counts=chunk['counts']; score=0.0
            for term in q:
                df=sum(term in c['counts'] for c in self.chunks)
                score += (1 + math.log(counts[term])) * math.log(1 + size/(1+df)) if counts[term] else 0
            if score:
                scored.append((score / math.sqrt(max(1,sum(counts.values()))), chunk))
        return [{k:v for k,v in c.items() if k!='counts'} | {'score':round(s,4)} for s,c in sorted(scored,key=lambda x:-x[0])[:limit]]
