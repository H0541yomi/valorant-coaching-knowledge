import json,requests,concurrent.futures as cf,time,sys
from pathlib import Path
def get(x):
 i=x['id'];f=Path('work/meta/'+i+'.json')
 try:
  if not f.exists():
   s=requests.get('https://www.youtube.com/watch?v='+i,timeout=18).text
   p=json.JSONDecoder().raw_decode(s.split('var ytInitialPlayerResponse = ')[1])[0]
   f.write_text(json.dumps(dict(desc=p['videoDetails']['shortDescription'],date=p['microformat']['playerMicroformatRenderer']['publishDate'][:10],spec=p.get('storyboards',{}).get('playerStoryboardSpecRenderer',{}).get('spec'))))
  spec=json.loads(f.read_text())['spec'].split('|');a=spec[-1].split('#');n=(int(a[2])-1)//(int(a[3])*int(a[4]))
  target=Path('work/frames/'+i+'.jpg')
  if not target.exists():
   url=spec[0].replace('$L',str(len(spec)-2)).replace('$N',a[6].replace('$M',str(n)))+'&sigh='+a[-1]
   r=requests.get(url,timeout=20);r.raise_for_status();target.write_bytes(r.content)
  print(i,'ok',flush=True)
 except Exception as e:print(i,str(e)[:60],flush=True)
 time.sleep(.4)
v=list(map(json.loads,open('work/all.jsonl')))
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,v))
