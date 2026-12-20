from read import *
lo,hi=map(int,sys.argv[1:3])
rgx=re.compile(sys.argv[3] if len(sys.argv)>3 else r"\b(?:the reason why|the problem with|you should|you need to|always want to|what you want to|you never want|you have to|you wanna|make sure|important to|good habit|rule of thumb)\b",re.I)
for n in range(lo,hi):
 t=read(n); options=[]
 for j,(s,b) in enumerate(t):
  m=rgx.search(b)
  if not m:continue
  c=' '.join(vv for _,vv in t[j:j+5])[m.start():]
  score=len(set(re.findall(r'\b(?:because|if|when|instead|why|so that|unless|whenever|otherwise|timing|angle|smoke|utility|peeking|enemy|enemies|site|team|rotate|opponent|trip|teammate|control|flash|round|ult|lur[ki]+|operator|nade|fight|gun|crosshair)\b',c[:370].lower())))
  options.append((score,s,c[:int(sys.argv[4]) if len(sys.argv)>4 else 240]))
 if options:
  _,s,c=max(options);print(n,s,c)
