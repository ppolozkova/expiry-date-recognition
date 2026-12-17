import argparse, datetime as dt, json, random
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont

def generate(root,n=40,seed=2026):
 rng=random.Random(seed); nr=np.random.default_rng(seed); root=Path(root); (root/'images').mkdir(parents=True,exist_ok=True)
 fonts=[str(Path('/System/Library/Fonts/Supplemental')/(x+'.ttf')) for x in ['Arial','Arial Bold','Courier New Bold','Verdana']]
 cv2.setNumThreads(1)
 W,H=720,340; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); xx/=W; yy/=H
 records=[]
 for i in range(n):
  split='development' if i%10<6 else 'validation' if i%10<8 else 'test'; s=['single','multiple','separate','absent','ambiguous'][i//10%5] if n>=50 else ['single','multiple','separate','absent','ambiguous'][i%5]
  m=dt.date(2024,1,1)+dt.timedelta(days=rng.randrange(900)); e=m+dt.timedelta(days=rng.randrange(20,600)); fmt=rng.choice(['%d.%m.%Y','%d/%m/%Y','%Y-%m-%d','%d/%m/%y']); a,b=m.strftime(fmt),e.strftime(fmt); key=rng.choice(['EXP','USE BY','BEST BEFORE']); lot=rng.choice([str(rng.randrange(100000,999999)),m.strftime('%Y%m%d')]);
  lines={'single':[(key+' '+b,'expiry'),('LOT '+lot,'lot')], 'multiple':[('MFG '+a,'manufacture'),(key+' '+b,'expiry'),('LOT '+lot,'lot')], 'separate':[('MFG '+a,'manufacture'),(key,'expiry_label'),(b,'expiry'),('LOT '+lot,'lot')], 'absent':[('MFG '+a,'manufacture'),('LOT '+lot,'lot')], 'ambiguous':[(a,'unknown_date'),(b,'unknown_date'),('LOT '+lot,'lot')]}[s]
  if i%3==0: lines=[(t.replace("MFG","PROD").replace("LOT","BATCH"),r) for t,r in lines]
  if s=="separate":
   blocks=[lines[:1],lines[1:3],lines[3:]]
   rng.shuffle(blocks); lines=sum(blocks,[])
  else: rng.shuffle(lines)
  material=rng.choice(['paper','plastic','foil','carton']); base={'paper':[230,224,208],'plastic':[165,203,212],'foil':[190,193,198],'carton':[199,169,126]}[material]; coarse=cv2.resize(nr.normal(0,1,(12,24)).astype('float32'),(W,H),interpolation=cv2.INTER_CUBIC); tex=coarse*4+nr.normal(0,1.3,(H,W));
  if material=='foil': tex+=8*np.sin(35*xx+8*yy)+9*np.sin(12*xx+5*yy)
  if material=='carton': tex+=2*np.sin(220*yy)
  bg=np.clip(np.array(base)[None,None,:]+tex[:,:,None],0,255).astype('uint8'); im=Image.fromarray(bg); d=ImageDraw.Draw(im); d.rectangle((0,0,W,13),fill=tuple(max(0,v-40) for v in base)); d.rectangle((0,H-15,W,H),fill=tuple(max(0,v-30) for v in base)); font=ImageFont.truetype(rng.choice(fonts),rng.randint(29,34)); x=rng.randint(48,85); y=rng.randint(42,48); dot=(i//50+i%10)%4==0; boxes=[]
  for line,role in lines:
   x1=x+rng.randint(-8,8); mask=Image.new('L',(W,H)); md=ImageDraw.Draw(mask); md.text((x1,y),line,font=font,fill=255); bb=mask.getbbox(); alpha=np.asarray(mask).astype('float32')/255
   if dot:
    # sample actual glyph mask on a regular printer grid, then draw dots
    pts=np.zeros((H,W),np.uint8)
    for cy in range(2,H,4):
     for cx in range(2,W,4):
      if alpha[cy,cx]>.35: cv2.circle(pts,(cx,cy),1,255,-1,cv2.LINE_AA)
    alpha=pts.astype('float32')/255
   bb=Image.fromarray(np.uint8(alpha*255)).getbbox()
   assert bb and bb[0]>0 and bb[2]<W-1
   arr=np.asarray(im).astype('float32'); im=Image.fromarray(np.uint8(arr*(1-alpha[:,:,None])+np.array([28,30,32])*alpha[:,:,None])); boxes.append(dict(text=line,role=role,polygon=[[bb[0],bb[1]],[bb[2],bb[1]],[bb[2],bb[3]],[bb[0],bb[3]]])); y+=65
  orig=np.asarray(im).astype('float32')
  for k,cond in enumerate(['clean','uneven_light','shadow_blur','glare','motion','low_resolution']):
   z=orig.copy(); M=np.eye(3,dtype='float32')
   if k==1:
    light=.55+.45*(xx if i%2 else 1-xx); z*=light[:,:,None]; z+=nr.normal(0,1.5,z.shape)
   if k==2:
    light=.48+.52/(1+np.exp(np.clip(-(xx+.35*yy-.65)*35,-60,60))); z*=light[:,:,None]; z=cv2.GaussianBlur(z,(5,5),.85); z+=nr.normal(0,2,z.shape); angle=rng.uniform(-4,4); M[:2]=cv2.getRotationMatrix2D((W/2,H/2),angle,1); z=cv2.warpPerspective(z,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
   if k==3: z+= (145*np.exp(-((xx+.2*yy-.48)/.12)**2))[:,:,None]
   if k==4: z=cv2.blur(z,(9,1))
   if k==5: z=cv2.resize(cv2.resize(z,(216,102),interpolation=cv2.INTER_AREA),(W,H))
   name=f'{i:04d}_{k}.jpg'; Image.fromarray(np.clip(z,0,255).astype('uint8')).save(root/'images'/name,quality=92); labels=[]
   for b0 in boxes:
    pp=cv2.perspectiveTransform(np.array([b0['polygon']],dtype='float32'),M)[0]; assert np.all(pp>0) and np.all(pp<[W,H]); labels.append(dict(text=b0['text'],role=b0['role'],polygon=pp.round(2).tolist()))
   records.append(dict(seed=seed,font=Path(font.path).name,matrix=M.tolist(),image=name,group=i,split=split,scenario=s,condition=cond,material=material,print_type='dot' if dot else 'solid',target=e.isoformat() if s not in ['absent','ambiguous'] else None,lines=labels))
 (root/'manifest.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default='data/corpus');p.add_argument('--groups',type=int,default=1000);p.add_argument('--seed',type=int,default=171226);a=p.parse_args();generate(a.out,a.groups,a.seed)
