import csv
for f in ['new','norm']:
 a=list(csv.DictReader(open('results/'+f+'.csv')))
 print(f,'linked disagreement',sum(r['linked']!=r['context'] for r in a))
 b=[r for r in a if r['split']=='test']
 print('wrong',[(r['image'],r['target'],r['context']) for r in b if r['context'] and r['target']!=r['context']][:6])
 for k in ['context','keyword','unique','matched']:
  print(k,sum(r[k]==r['target'] and bool(r[k]) for r in b if r['scenario']=='separate'))
