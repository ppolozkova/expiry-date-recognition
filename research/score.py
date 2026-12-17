import re,datetime,json,csv,time,sys
D=re.compile(r'(?<!\d)(\d{4}|\d{2})[./-](\d{2})[./-](\d{4}|\d{2})(?!\d)')
M=re.compile('BESTBEFORE|USEBY|EXP|MFG|PROD|LOT|BATCH')
def role(t):
 m=list(M.finditer(t))
 return 0 if not m else (1 if m[-1][0] in ('BESTBEFORE','EXP','USEBY') else -1)
def decide(boxes):
 rows=[]
 for b in boxes:
  x,y=zip(*b['polygon'])
  rows.append((min(y),min(x),max(y)-min(y),re.sub(r'\s','',b['text'].upper()),b['score'],max(x)))
 rows.sort()
 a=[]
 for y,x,h,t,c,x2 in rows:
  for m in D.finditer(t):
   u,v,w=m.groups()
   if len(u)==4:u,w=w,u
   try:d=datetime.date(int(w)+(2000 if len(w)==2 else 0),int(v),int(u)).isoformat()
   except ValueError:continue
   T=role(t[:m.start()])
   g=[]
   for Y,X,H,s,_,X2 in rows:
    if not role(s) or D.search(s):continue
    z=max(h,H,1)
    if abs(Y-y)<.6*z and 0<=x-X2<5*z:g.append(((x-X2)/z,role(s)))
    elif .6*z<=y-Y<3.6*z and abs(X-x)<3*z:g.append(((y-Y+abs(X-x))/z,role(s)))
   G=min(g)[1] if g else 0
   a.append((d,c,T,G))
 def one(vals):
  v=set(vals)
  return v.pop() if len(v)==1 else ''
 def rank(C=1,T=1,G=1,gap=.20,threshold=.62):
  scores={}
  for d,c,t,g in a:
   val=.35*C*c+.75*T*t+.56*G*g*(not T*t)
   scores[d]=max(scores.get(d,-9),val)
  r=sorted((s,d) for d,s in scores.items())
  return r[-1][1] if r and r[-1][0]>=threshold and (len(r)==1 or r[-1][0]-r[-2][0]>=gap) else ''
 return dict(first=a[0][0] if a else '',unique=one(d for d,c,t,g in a if t>=0),keyword=one(d for d,c,t,g in a if t>0),context=rank(),noG=rank(G=0),noT=rank(T=0),noC=rank(C=0),noGap=rank(gap=0),strict=rank(threshold=.88),linked=one(d for d,c,t,g in a if (t or g)>0))
def run(root,file):
 meta={r['image']:r for r in map(json.loads,open(root+'/manifest.jsonl'))}
 rows=[]
 for o in map(json.loads,open(file+'.jsonl')):
  r=meta[o['image']]
  start=time.perf_counter(); pred=decide(o['boxes']); elapsed=time.perf_counter()-start
  rows.append(dict(**{k:r[k] for k in ('image','group','split','scenario','condition','print_type','target')},mode=o['mode'],ocr=o['seconds'],post=elapsed,**pred))
 with open(file+'.csv','w') as f:
  w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':run(*sys.argv[1:])
