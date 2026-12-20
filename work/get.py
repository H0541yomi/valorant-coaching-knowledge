import json,sys,concurrent.futures as cf,os,time,requests
from youtube_transcript_api import YouTubeTranscriptApi
from pathlib import Path
def get(x):
 i=x['id']; f=Path('work/subs/'+i+'.json')
 if f.exists():return
 try:
  t=YouTubeTranscriptApi().fetch(i);f.write_text(json.dumps(t.to_raw_data()));print(i,len(t),flush=True)
 except Exception as e:print(i,type(e).__name__,flush=True)
 time.sleep(0.6)
v=list(map(json.loads,open('work/all.jsonl')))
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,v[::-1]))
