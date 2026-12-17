"""Fresh layout challenge. Fixed seed and dimensions, independent of OCR output."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np, random, json, datetime, cv2
root=Path('layout')
(root/'images').mkdir(parents=True,exist_ok=True)
seed=981742
rng=random.Random(seed)
noise=np.random.default_rng(seed)
with open(root/'manifest.jsonl','w') as f:
 for i in range(400):
    case=['columns','staggered','inline','absent','conflict'][i%5]
    m=datetime.date(2027,1,1)+datetime.timedelta(days=rng.randrange(730))
    e=m+datetime.timedelta(days=rng.randint(30,540))
    fmt=rng.choice(['%d/%m/%Y','%Y-%m-%d','%d.%m.%Y'])
    pair=[(rng.choice(['MFG','PROD']),m.strftime(fmt),'manufacture'),(rng.choice(['EXP','USE BY','BEST BEFORE']),e.strftime(fmt),'expiry')]
    if case=='absent':pair[1]=('PACKED',m.strftime(fmt),'packed')
    if case=='conflict':pair[0]=('EXP',m.strftime(fmt),'unknown_date');pair[1]=('USE BY',e.strftime(fmt),'unknown_date')
    if i//5%2:pair.reverse()
    fontname=rng.choice(['Arial','Arial Bold','Verdana','Courier New Bold'])
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/'+fontname+'.ttf',rng.randint(26,31))
    im=Image.new('RGB',(800,320),rng.choice([(230,221,204),(185,205,210),(215,205,176)]))
    draw=ImageDraw.Draw(im); lines=[]
    def line(x,y,t,k):
        draw.text((x,y),t,font=font,fill=(28,30,31))
        l,u,r,b=draw.textbbox((x,y),t,font=font)
        assert 0<l<r<800 and 0<u<b<320
        lines.append(dict(text=t,role=k,polygon=[[l,u],[r,u],[r,b],[l,b]]))
    for j,(key,value,role) in enumerate(pair):
        x=55+385*j+rng.randrange(-12,13)
        y=40+rng.randrange(-6,7)+(j*40 if case=='staggered' else 0)
        if case=='inline':line(70,35+j*78,key+' '+value,role)
        else:
            line(x,y,key,role+'_label')
            line(x+rng.randrange(-14,15),y+rng.randint(53,70),value,role)
    line(60,235,'LOT '+str(820000+i),'lot')
    for j,cond in enumerate(['clean','shadow','motion']):
        a=np.array(im)
        if j==1:
            a=np.clip(a*(.45+.55*np.arange(800)[None,:,None]/800)+noise.normal(0,2,a.shape),0,255).astype('uint8')
        if j==2:a=cv2.blur(a,(7,1))
        name=f'L{i:04}_{j}.jpg'
        Image.fromarray(a).save(root/'images'/name,quality=92)
        print(json.dumps(dict(image=name,group=1000+i,split='challenge',seed=seed,scenario=case,condition=cond,font=fontname,print_type='solid',lines=lines,target=e.isoformat() if i%5<3 else None)),file=f)
