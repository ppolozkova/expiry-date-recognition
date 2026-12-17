"""Align publication metadata to the original series without changing source labels."""
import json,sys,shutil
from pathlib import Path
out=Path(sys.argv[1])/'challenge'
out.mkdir(parents=True,exist_ok=True)
def uniform(r):
    r=dict(r)
    r['material']='flat'
    r['matrix']=[[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]]
    r['lines']=[dict(b,polygon=[[float(x),float(y)] for x,y in b['polygon']]) for b in r['lines']]
    r['file_name']=r.pop('image')
    return r
with open(out/'metadata.jsonl','w') as f:
 for row in map(json.loads,open('data/layout/manifest.jsonl')):
    target=out/row['image']
    if (Path('data/layout/images')/row['image']).exists():
        shutil.copyfile(Path('data/layout/images')/row['image'],target)
    assert target.is_file()
    print(json.dumps(uniform(row)),file=f)
