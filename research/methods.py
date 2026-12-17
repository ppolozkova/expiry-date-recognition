from score import decide,role,D
import re
def previous(boxes):
    # Compare with a baseline using just the previous block in reading order.
    lines=sorted(boxes,key=lambda b:(min(t[1] for t in b['polygon']),min(t[0] for t in b['polygon'])))
    prev='';found=set()
    for b in lines:
        s=re.sub(r'\s','',b['text'].upper())
        d=decide([dict(b,text=prev+' '+s)])['keyword']
        if d:found.add(d)
        prev=s if s in ('EXP','USEBY','BESTBEFORE') else ''
    return next(iter(found)) if len(found)==1 else ''
def fifo(boxes):
    lines=sorted(boxes,key=lambda b:(min(t[1] for t in b['polygon']),min(t[0] for t in b['polygon'])))
    waiting=[];found=set()
    for b in lines:
        s=re.sub(r'\s','',b['text'].upper())
        if not D.search(s):
            if role(s):waiting.append(s)
            continue
        if not role(s) and waiting:s=waiting.pop(0)+s
        d=decide([dict(b,text=s)])['keyword']
        if d:found.add(d)
    return next(iter(found)) if len(found)==1 else ''
def methods(b):
    p=decide(b)
    return dict(previous=previous(b),fifo=fifo(b),**{k:p[k] for k in ['linked','context','unique','keyword']})
