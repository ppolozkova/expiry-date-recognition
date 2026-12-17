from score import *
def confidence(boxes):
 b=[r for r in boxes if decide([r])['unique']]
 return max((r['score'] for r in b),default=0)
for file in ['new','norm']:
 a=list(csv.DictReader(open('results/'+file+'.csv')))
 o=list(map(json.loads,open('results/'+file+'.jsonl')))
 assert len(a)==len(o)==6000
 assert len(set(r['image'] for r in a))==6000
 by_name={r['image']:r for r in o}
 assert len(by_name)==len(a)
 scores=[confidence(by_name[r['image']]['boxes']) for r in a]
 n=sum(bool(r['context']) for r in a if r['split']=='validation')
 s=sorted([c for c,r in zip(scores,a) if r['split']=='validation' and r['unique']],reverse=True)
 t=s[min(n,len(s))-1];print(file,n,t)
 for c,r in zip(scores,a):r['matched']=r['unique'] if c>=t else ''
 with open('results/'+file+'.csv','w') as f:
  w=csv.DictWriter(f,a[0]);w.writeheader();w.writerows(a)
