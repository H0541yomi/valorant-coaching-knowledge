from read import *
import requests,io,concurrent.futures as cf,time,numpy as np
from PIL import Image
Path('work/scan').mkdir(exist_ok=True)
def scan(x):
 i=x['id']; f=Path('work/meta/'+i+'.json');out=Path('work/scan/'+i+'.json')
 if not f.exists() or out.exists():return
 try:
  spec=json.loads(f.read_text())['spec'].split('|');a=spec[2].split('#');w,h,c,n,m,ms=map(int,a[:6]);scores=[]
  for k in range((c+n*m-1)//(n*m)):
   url=spec[0].replace('$L','1').replace('$N',a[6].replace('$M',str(k)))+'&sigh='+a[-1]
   r=requests.get(url,timeout=15);r.raise_for_status()
   im=np.array(Image.open(io.BytesIO(r.content)).convert('RGB')).astype('float32')
   for j in range(min(n*m,c-len(scores))):
    y=j//n*h;x0=j%n*w;z=im[y+h//4:y+3*h//4,x0+w//4:x0+3*w//4]
    if z.size==0:raise ValueError('empty')
    scores.append([round(len(scores)*ms/1000,2),round(float(np.mean(np.max(abs(z-[9,21,27]),axis=2)<12)),3),round(float(z.std()),1)])
  out.write_text(json.dumps(scores));print(i,len(scores),flush=True)
 except Exception as e:print(i,str(e)[:60],flush=True)
with cf.ThreadPoolExecutor(5) as ex:
 for _ in range(12):
  list(ex.map(scan,v))
  if len(list(Path('work/scan').glob('*')))>=len(v)-5:break
  time.sleep(12)
