import sys,json,time,cv2,glob,numpy as np
from rapidocr import RapidOCR,LangRec,OCRVersion,ModelType
cv2.setNumThreads(1)
root,v,out=sys.argv[1:4]
p={'Global.use_cls':False,'Det.limit_type':'max','Det.limit_side_len':640,'EngineConfig.onnxruntime.intra_op_num_threads':2,'EngineConfig.onnxruntime.inter_op_num_threads':1}
for k in ['Det','Rec']:
 p[k+'.ocr_version']=OCRVersion('PP-OCRv'+v)
 p[k+'.model_type']=ModelType('tiny' if v=='6' else 'mobile')
 p[k+'.model_path']=glob.glob('*v'+v+'_'+k.lower()+'*.onnx')[0]
if v=='5':p['Rec.lang_type']=LangRec.EN
eng=RapidOCR(params=p)
def prep(im):
 g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
 bg=cv2.GaussianBlur(g.astype('float32'),(0,0),17)
 n=cv2.divide(g,np.maximum(bg,1),scale=215,dtype=cv2.CV_8U)
 return cv2.cvtColor(cv2.threshold(n,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)[1],cv2.COLOR_GRAY2BGR)
with open(out,'w') as f:
 for i,l in enumerate(open(root+'/manifest.jsonl')):
  r=json.loads(l)
  if len(sys.argv)>4 and i>=int(sys.argv[4]):break
  im=cv2.imread(root+'/images/'+r['image'])
  for mode in (['raw','norm'] if root=='data' else [sys.argv[5] if len(sys.argv)>5 else 'raw']):
   t=time.perf_counter()
   a=eng(im,use_det=False,use_cls=False)
   b=[dict(text=x,score=float(y),polygon=[[0,0],[im.shape[1],0],[im.shape[1],im.shape[0]],[0,im.shape[0]]]) for x,y in zip(a.txts,a.scores)] if a.txts else []
   print(json.dumps(dict(image=r['image'],mode=mode,v=v,seconds=time.perf_counter()-t,boxes=b)),file=f,flush=True)
  if i%100==0:print(i,flush=True)
