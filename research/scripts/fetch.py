import hashlib,requests,pathlib
for l in open('hashes'):
 h,name=l.split()
 version='PP-OCRv6' if 'v6' in name else 'PP-OCRv5'
 kind='det' if '_det_' in name else 'rec'
 url=f'https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/{version}/{kind}/{name}'
 b=requests.get(url,timeout=180);b.raise_for_status()
 assert hashlib.sha256(b.content).hexdigest()==h
 pathlib.Path(name).write_bytes(b.content)
