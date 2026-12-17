from pathlib import Path
import datetime,json,sys
root=Path(sys.argv[1])
a=json.load(open(root/'annotations.json'))
assert len(a)==665
with open(root/'manifest.jsonl','w') as f,open('results/products_meta.jsonl','w') as out:
 for name,r in sorted(a.items()):
    b,=[x for x in r['ann'] if x['cls']=='exp']
    z={x['cls']:x['transcription'].strip() for x in b['dmy_ann']}
    try:
        y=z['year']
        assert len(y) in (2,4) and all(z[k].isascii() and z[k].isdigit() for k in ('year','day','month'))
        t=datetime.date(int(y)+(2000 if len(y)==2 else 0),int(z['month']),int(z['day'])).isoformat()
    except (ValueError,AssertionError,KeyError):t=None
    print(json.dumps(dict(image=name)),file=f)
    print(json.dumps(dict(image=name,target=t,other_date=any(x['cls']=='date' for x in r['ann']))),file=out)
