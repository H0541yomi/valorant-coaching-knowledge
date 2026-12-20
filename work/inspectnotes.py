from read import *
for line in open('work/recaps.log'):
 n,s=map(int,line.split())
 if n<int(sys.argv[1]):continue
 f=Path(f'work/stills/{n}_{s}.txt')
 if not f.exists():continue
 print(n,s,' '.join(x.strip() for x in f.read_text().splitlines() if re.search(r'focus|notes|aim|attack|defen|round|team|lurk|enemy|play|oppon|peek|position|react|smok|advant|sure|post|if you|never|fight|before|more|want|shoot|aggress',x,re.I))[:int(sys.argv[2])])
