from read import *
p=Path('work/more_sets.json');a=json.loads(p.read_text())
for row in sys.stdin:
 if not row.strip():continue
 n,s,title,steps,refs,follow=row.strip().split('|');n=int(n);s=int(s)
 assert len(steps.split('~'))<=3 and s<v[n]['duration']
 if not any(x[0]==n for x in a):a.append([n,s,title,steps.split('~'),['W%03d'%int(x) for x in refs.split()],follow])
p.write_text(json.dumps(a,ensure_ascii=False,indent=1));print('additional sets',len(a))
