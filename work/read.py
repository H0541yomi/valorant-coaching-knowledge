import json,re,sys
from pathlib import Path
v=list(map(json.loads,open('work/all.jsonl')))
def read(n):
 f=Path('work/subs/'+v[n]['id']+'.json')
 return [(round(x['start']),x['text'].replace('\n',' ')) for x in json.loads(f.read_text())] if f.exists() else []
if __name__=='__main__':
 for arg in sys.argv[1:]:
  a=arg.split(':');n=int(a[0]);t=read(n);print(n,v[n]['title'],len(t))
  if not t:continue
  if len(a)==2 and not a[1].isdigit(): 
   for j,(s,b) in enumerate(t):
    if re.search(a[1],b,re.I):print(s,' '.join(z for _,z in t[max(j-2,0):j+4]))
  else:
   l=int(a[1]) if len(a)>1 else max(0,t[-1][0]-100);h=int(a[2]) if len(a)>2 else 99999
   print(' '.join((str(s)+' ' if j%5==0 else '')+b for j,(s,b) in enumerate(t) if l<=s<=h))
