from read import *
for n in range(int(sys.argv[1]),int(sys.argv[2])):
 t=read(n)
 if not t:continue
 print(n,v[n]['title'][:47],t[-1][0])
 u=' '.join(b for s,b in t if s>t[-1][0]-150)
 a=list(re.finditer(r'focus point|defense we|on offense|next week|we need to|our notes|want you to|next vod|three things|homework|on attack|work on|we have to|on defense',u,re.I))
 if a:print(u[max(0,a[-min(3,len(a))].start()-15):][:480])
