from read import *
for i,line in enumerate(open('work/rules'),1):
 n,s,cat,*_=line.strip().split('|');n=int(n);s=int(s)
 if s>=v[n]['duration']:print('invalid',i)
 if i in [8,9,33,34,35,38,39,40,41,42,43,44,45,46,47,48,49,50,51]:
  print(i,n,s,' '.join(b for a,b in read(n) if s-2<=a<s+17))
