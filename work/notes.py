from read import *
import subprocess,concurrent.futures as cf
Path('work/ocr').mkdir(exist_ok=True)
def notes(n):
 x=v[n]; i=x['id'];f=Path('work/scan/'+i+'.json');o=Path('work/ocr/'+i+'.png')
 if not f.exists() or o.exists() or x['duration']<180:return
 a=json.loads(f.read_text());ts=[s for s,p,d in a if p>.58 and d>4 and s>x['duration']*.63]
 if not ts:return
 s=int(ts[-1]);u='https://www.youtube.com/watch?v='+i
 try:
  url=subprocess.check_output(['work/env/bin/yt-dlp','--no-warnings','-g','-f','bv[height=1080][ext=mp4]/bv[height=720]/bv',u],timeout=50,stderr=subprocess.DEVNULL).decode().strip()
  subprocess.run(['ffmpeg','-loglevel','error','-ss',str(s),'-i',url,'-frames:v','1','-vf','crop=iw*0.76:ih*0.65:iw*0.17:ih*0.18','-y',str(o)],timeout=35,stderr=subprocess.DEVNULL,check=True)
  subprocess.run(['tesseract',str(o),str(o.with_suffix('')),'--psm','6'],stderr=subprocess.DEVNULL)
  print(n,s,o.stat().st_size,flush=True)
 except Exception as e:print(n,s,type(e).__name__,flush=True)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(notes,[275]+list(range(len(v)))))
