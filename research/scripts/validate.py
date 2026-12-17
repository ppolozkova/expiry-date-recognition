from score import *
meta={r['image']:r for r in map(json.loads,open('data/corpus/manifest.jsonl'))}
assert len(meta)==6000
assert len(set(tuple(b['text'] for b in r['lines']) for r in meta.values()))==1000
assert len({r['group'] for r in meta.values()})==1000
for r in meta.values():
 assert all(0<x<720 and 0<y<340 for b in r['lines'] for x,y in b['polygon'])
 assert bool(r['target'])==any(b['role']=='expiry' for b in r['lines'])
for file in ['new','norm']:
 a=[(decide(r['boxes']),meta[r['image']]['target'] or '') for r in map(json.loads,open('results/'+file+'.jsonl')) if meta[r['image']]['split']=='validation']
 for k in ['unique','keyword','context','strict','linked']:
  print(file,len(a),k,sum(bool(p[k]) and p[k]==t for p,t in a),sum(bool(p[k]) and p[k]!=t for p,t in a))
