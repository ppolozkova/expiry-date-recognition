import json,re,sys,csv
root='real/Date-Real/'
a=json.load(open(root+'annotations.json'))
with open(root+'manifest.jsonl','w') as f:
 for name in sorted(a): print(json.dumps(dict(image=name)),file=f)
if len(sys.argv)>1:
 with open('results/external.csv','w') as f:
  w=csv.writer(f);w.writerow(['image','target_digits','read_digits','match'])
  for o in map(json.loads,open('results/real.jsonl')):
   b=sorted(a[o['image']]['ann'],key=lambda x:x['bbox'][0])
   if len(b)!=3 or not all(re.fullmatch('[0-9]+',x['transcription']) for x in b):continue
   t=''.join(x['transcription'] for x in b)
   y=re.sub('[^0-9]','',''.join(x['text'] for x in sorted(o['boxes'],key=lambda x:min(p[0] for p in x['polygon']))))
   w.writerow([o['image'],t,y,int(t==y)])
