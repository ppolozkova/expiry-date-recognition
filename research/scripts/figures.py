from PIL import Image,ImageDraw
import json
a={r['image']:r for r in map(json.loads,open('results/new.jsonl'))}
def panel(names,out,mark):
 im=Image.new('RGB',(1440,340*(len(names)//2)),'white')
 for i,n in enumerate(names):
  f=n+'.jpg';p=Image.open('data/corpus/images/'+f)
  if mark:
   for b in a[f]['boxes']:
    ImageDraw.Draw(p).polygon([tuple(x) for x in b['polygon']],outline='#0050cc',width=4)
  im.paste(p,(i%2*720,i//2*340))
 im.save('../figures/'+out+'.jpg',quality=96)
panel(['0000_0','0012_2','0031_3','0042_4'],'samples',False)
panel(['0021_0','0011_1'],'boxes',True)
