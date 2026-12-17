from PIL import Image,ImageDraw
import json
a={r['image']:r for r in map(json.loads,open('results/new.jsonl'))}
out=Image.new('RGB',(720,360),'white')
for i,name in enumerate(['0369_2.jpg','0379_0.jpg','0559_0.jpg']):
 im=Image.open('data/corpus/images/'+name)
 b=next(b for b in a[name]['boxes'] if '/' in b['text'] or '.' in b['text'] or '-' in b['text'])
 print(name,b['text'])
 y=max(0,min(220,int(sum(p[1] for p in b['polygon'])/4)-60))
 out.paste(im.crop((0,y,720,y+120)),(0,120*i))
out.save('../figures/errors.png')
