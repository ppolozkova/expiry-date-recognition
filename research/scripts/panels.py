from PIL import Image,ImageDraw
from pathlib import Path
import json
a={r['image']:r for r in map(json.loads,open('results/layout.jsonl'))}
out=Image.new('RGB',(800,640),'white')
for j,f in enumerate(['L0000_0.jpg','L0001_0.jpg']):
 im=Image.open(Path('data/layout/images')/f)
 draw=ImageDraw.Draw(im)
 for b in a[f]['boxes']:
    draw.polygon([tuple(t) for t in b['polygon']],outline='#164a93',width=3)
 out.paste(im,(0,j*320))
out.save('../figures/columns.png')
