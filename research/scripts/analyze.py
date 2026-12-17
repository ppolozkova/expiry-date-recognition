import csv,numpy as np,sys
def stats(a,k):
 x=np.array([[bool(r[k]) and r[k]==r['target'],bool(r[k]) and r[k]!=r['target'],not r[k] and not r['target'],not r[k] and bool(r['target']),bool(r['target'])] for r in a])
 c,w,n,m,p=x.sum(0)
 return [len(a),p,c,w,n,m,c+w,c/p if p else '',w/len(a),(c+w)/len(a),c/(c+w) if c+w else '',n/(len(a)-p) if p<len(a) else '',np.mean([float(r['ocr']) for r in a]),np.mean([float(r['post']) for r in a])]
with open('results/summary.csv','w') as f:
 w=csv.writer(f)
 w.writerow('file mode split subset method N positives correct wrong correct_null missed answers recall error coverage precision specificity ocr_s post_s'.split())
 for file in sys.argv[1:]:
  a=list(csv.DictReader(open('results/'+file+'.csv')))
  for mode in sorted(set(r['mode'] for r in a)):
   for split in ['all','development','validation','test']:
    b=[r for r in a if r['mode']==mode and (split=='all' or r['split']==split)]
    if not b:continue
    for field in ['all','scenario','condition','print_type']:
     for val in (['all'] if field=='all' else sorted(set(r[field] for r in b))):
      s=[r for r in b if val=='all' or r[field]==val]
      for k in list(a[0])[10:]:
       w.writerow([file,mode,split,val,k]+stats(s,k))
    if split=='test' and len(b)==1200:
     groups={}
     for row in b: groups.setdefault(int(row['group']),[]).append(row)
     assert len(groups)==200 and all(len(g)==6 for g in groups.values())
     def measures(k):
      return np.array([np.sum([[int(bool(r[k]) and r[k]==r['target']),int(bool(r[k]) and r[k]!=r['target']),int(bool(r['target']))] for r in groups[i]],axis=0) for i in sorted(groups)])
     idx=np.random.default_rng(42).integers(200,size=(10000,200))
     def boot(k):
      x,y,p=measures(k)[idx].sum(1).T
      return np.array([x/p,y/1200])
     for k in ['unique','keyword','linked','noG','matched']:
      print(file,k,np.percentile((boot('context')-boot(k))*100,[2.5,97.5],axis=1).round(2).tolist())
