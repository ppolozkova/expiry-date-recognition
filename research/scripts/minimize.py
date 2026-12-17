"""Keep only features used by the date and marker parser for public distribution."""
import re,sys,json
from methods import methods
from score import D,M
with open('results/products.jsonl','w') as f:
 for r in map(json.loads,open(sys.argv[1])):
    before=methods(r['boxes'])
    for b in r['boxes']:
        s=re.sub(r'\s','',b['text'].upper())
        safe=['#']*len(s)
        for pattern in (M,D):
            for m in pattern.finditer(s):safe[m.start():m.end()]=m[0]
        b['text']=''.join(safe)
    assert methods(r['boxes'])==before
    print(json.dumps(r),file=f)
