"""Audit the archived predictions with Python's standard library. Run from research/."""
import csv, json, collections, pathlib, sys
from score import decide
def records(path):
    if isinstance(path, str) and '/' in path:
        path = pathlib.Path('data') / path
    elif isinstance(path, str):
        path = pathlib.Path('results') / path
    with open(path,encoding='utf-8') as f:
        return list(map(json.loads,f))
def table(path):
    with open(pathlib.Path("results") / path,encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
meta=records('corpus/manifest.jsonl')
assert len(meta)==6000 and len({x['image'] for x in meta})==6000
assert collections.Counter(x['split'] for x in meta)==dict(development=3600,validation=1200,test=1200)
assert len({(x['group'],x['split']) for x in meta})==len({x['group'] for x in meta})==1000
assert len({(x['group'],x['condition']) for x in meta})==6000
byname={x['image']:x for x in meta}
for file in ['new','norm']:
    rows=table(file+'.csv')
    raw=records(file+'.jsonl')
    assert len(rows)==len(raw)==6000
    for m,r,b in zip(meta,rows,raw):
        assert m['image']==r['image']==b['image']
        assert r['target']==(m['target'] or '') and r['split']==m['split']
        assert all(r[k]==v for k,v in decide(b['boxes']).items())
        assert r['context']==r['linked']
    test=[r for r in rows if r['split']=='test']
    for k in ['first','unique','matched','keyword','context']:
        c=sum(bool(r[k]) and r[k]==r['target'] for r in test)
        w=sum(bool(r[k]) and r[k]!=r['target'] for r in test)
        print(file,k,c,w,'answers',c+w)
        if k=='context':assert (c,w)==((529,6) if file=='new' else (412,12))
for file,count in [('external',141),('crop',425)]:
    rows=table(file+'.csv')
    assert len(rows)==443 and sum(r['target_digits']==r['read_digits'] for r in rows)==count
    print(file,count,'/443')
if len(sys.argv)>1:
    root=pathlib.Path(sys.argv[1])
    seen=set()
    for split in ['development','validation','test']:
        for row in records(root/split/'metadata.jsonl'):
            name=row.pop('file_name')
            assert name not in seen and row['split']==split
            assert dict(row,image=name)==byname[name]
            path=root/split/name
            assert path.is_file() and path.stat().st_size>0
            seen.add(name)
    assert seen==set(byname)
    print('Dataset metadata and files:',len(seen))
from methods import methods
challenge=records('layout/manifest.jsonl')
assert len(challenge)==1200 and len(set(r['group'] for r in challenge))==400
assert not ({r['group'] for r in challenge}&{r['group'] for r in meta})
assert len({(r['group'],r['condition']) for r in challenge})==1200
if len(sys.argv)>1:
    c={r['image']:r for r in challenge}
    files=records(root/'challenge/metadata.jsonl')
    assert len(files)==len(c)==len({x['file_name'] for x in files})
    for item in files:
        name=item.pop('file_name')
        assert item.pop('material')=='flat' and item.pop('matrix')==[[1,0,0],[0,1,0],[0,0,1]]
        assert c[name]==dict(item,image=name) and (root/'challenge'/name).is_file()
for label,manifest,expected in [('layout',challenge,(700,10)),('products',records('products_meta.jsonl'),(77,1))]:
    raw={x['image']:x for x in records(label+'.jsonl')}
    assert len(raw)==len(manifest)==(1200 if label=='layout' else 665)
    actual={x['image']:x for x in table(label+'_decisions.csv')}
    correct=wrong=0
    for m in manifest:
        if label=='products' and not m['target']:continue
        row=actual[m['image']]
        answers=methods(raw[m['image']]['boxes'])
        assert all(row[k]==v for k,v in answers.items())
        assert (m['target'] or '')==row['target']
        correct+=int(bool(answers['linked']) and answers['linked']==m['target'])
        wrong+=int(bool(answers['linked']) and answers['linked']!=m['target'])
    assert (correct,wrong)==expected
    print(label,len(actual),correct,wrong)
