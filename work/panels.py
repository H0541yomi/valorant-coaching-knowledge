from read import *
from PIL import Image,ImageDraw
import io,requests,concurrent.futures as cf
Path('work/panels').mkdir(exist_ok=True)
def load(n):
 i=v[n]['id'];f=Path('work/scan/'+i+'.json')
 if not f.exists() or n in range(57,61):return
 a=json.loads(f.read_text());ts=[s for s,p,d in a if p>.47 and d>4 and s>v[n]['duration']*.52]
 if not ts:return
 spec=json.loads(Path('work/meta/'+i+'.json').read_text())['spec'].split('|');a=spec[-1].split('#');w,h,c,cols,rows,ms=map(int,a[:6]);s=ts[-1];j=int(s*1000/ms);k=j//(cols*rows)
 url=spec[0].replace('$L',str(len(spec)-2)).replace('$N',a[6].replace('$M',str(k)))+'&sigh='+a[-1]
 try:
  r=requests.get(url,timeout=10);r.raise_for_status();im=Image.open(io.BytesIO(r.content));x=j%cols*w;y=j//cols%rows*h;im=im.crop((x,y,x+w,y+h));ImageDraw.Draw(im).text((0,0),f'{n}@{s}',fill='red');im.save(f'work/panels/{n}_{int(s)}.png')
 except Exception as e:print(n,str(e)[:40])
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(load,range(len(v))))
ims=sorted(Path('work/panels').glob('*'));print(len(ims));out=Image.new('RGB',(1280,180*((len(ims)+3)//4)))
for j,f in enumerate(ims):out.paste(Image.open(f),(j%4*320,j//4*180))
out.save('work/grid.jpg',quality=95)
