from methods import methods
from collections import defaultdict
import numpy as np,json,csv
def read(name):return list(map(json.loads,open(('data/' if '/' in name else 'results/')+name+'.jsonl')))
def save(name,rows):
 with open('results/'+name+'.csv','w') as f:
    w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
summaries=[]
def evaluate(name,manifest,raw,subsets,bootstrap=False):
 assert len(raw)==len(manifest)
 pred=[]
 by_name={r['image']:r for r in raw}
 assert len(by_name)==len(manifest)
 for m in manifest:
    b=by_name[m['image']]
    assert m['image']==b['image']
    if not m.get('target') and name=='products':continue
    scores=methods(b['boxes'])
    pred.append(dict(image=m['image'],group=m.get('group',m['image']),scenario=m.get('scenario','multi' if m.get('other_date') else 'single'),target=m.get('target') or '',**scores))
 save(name+'_decisions',pred)
 for case in ['all']+subsets:
    a=[r for r in pred if case=='all' or r['scenario']==case]
    for k in scores:
        g=defaultdict(list)
        for r in a:g[r['group']].append((int(bool(r[k]) and r[k]==r['target']),int(bool(r[k]) and r[k]!=r['target']),int(bool(r['target']))))
        mat=np.array([np.sum(v,axis=0) for v in g.values()])
        c,w,p=mat.sum(axis=0)
        summaries.append(dict(dataset=name,case=case,method=k,N=len(a),P=p,correct=c,wrong=w,answers=c+w))
        if bootstrap and case=='all':
            assert mat.shape==(400,3) and len(a)==1200
            idx=np.random.default_rng(42).integers(400,size=(10000,400))
            x,y,z=mat[idx].sum(1).T
            rates=np.column_stack([x/z,y/len(a)])
            if k=='previous':ref=rates
            if k=="fifo":queue=rates
            if k=="linked":print("linked minus fifo",np.percentile(100*(rates-queue),[2.5,97.5],axis=0).round(2).tolist())
            if k!="previous":print(k,'minus previous, columns recall/error',np.percentile(100*(rates-ref),[2.5,97.5],axis=0).round(2).tolist())
m=read('layout/manifest')
cases=sorted({r['scenario'] for r in m})
evaluate('layout',m,read('layout'),cases,True)
evaluate('oracle',m[::3],[dict(image=r['image'],boxes=[dict(b,score=1.) for b in r['lines']]) for r in m[::3]],cases)
for f in ['new','norm']:
 m=read('corpus/manifest')
 names={r['image'] for r in m if r['split']=='test'}
 evaluate(f,[r for r in m if r['split']=='test'],[o for o in read(f) if o['image'] in names],[])
assert len(read('products'))==665
evaluate('products',read('products_meta'),read('products'),['single','multi'])
save('additional',summaries)
