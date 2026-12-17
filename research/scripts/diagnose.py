from score import D,decide
from methods import methods
import csv,json,re,collections
m={r['image']:r for r in map(json.loads,open('results/products_meta.jsonl'))}
counts=collections.Counter()
with open('results/products_diagnostic.csv','w') as f:
 w=csv.writer(f);w.writerow(['image','target_in_candidates','any_candidate','linked','other_date'])
 for b in map(json.loads,open('results/products.jsonl')):
    r=m[b['image']];t=r['target']
    if not t:continue
    values=set()
    for box in b['boxes']:
        for d in D.finditer(re.sub(r'\s','',box['text'])):
            v=decide([dict(box,text=d[0])])['first']
            if v:values.add(v)
    y=methods(b['boxes'])['linked']
    label='correct' if y==t else 'wrong' if y else 'reject'
    w.writerow([b['image'],t in values,bool(values),label,r['other_date']])
    counts[(t in values,label)]+=1
print(counts)
