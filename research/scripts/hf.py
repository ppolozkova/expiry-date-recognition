import os,json,shutil
os.makedirs('hf',exist_ok=True)
for l in open('data/corpus/manifest.jsonl'):
 r=json.loads(l)
 path='hf/'+r['split']
 os.makedirs(path,exist_ok=True)
 if not os.path.exists(path+'/'+r['image']):os.link('data/corpus/images/'+r['image'],path+'/'+r['image'])
 with open(path+'/metadata.jsonl','a' if r['image'] not in ['0000_0.jpg','0006_0.jpg','0008_0.jpg'] else 'w') as f:
  r['file_name']=r.pop('image')
  print(json.dumps(r),file=f)
