from read import *
import csv
rows=list(csv.DictReader(open('coaching/coverage.csv',encoding='utf-8-sig')))
for n in range(int(sys.argv[1]),int(sys.argv[2])):
 t=read(n)
 if not t:continue
 dur=v[n]['duration']
 cutoff=next((i for i,(s,b) in enumerate(t) if s>dur-90 and re.search("did you know|every weekday|enjoy the (?:content|video)|streaming right now|hey woo|you know that I stream|live on (?:twitch|stream)",b,re.I)),len(t))
 a=t[:cutoff];start=int(rows[n]['notes_chapters_s'].split()[-1]) if rows[n]['notes_chapters_s'] else dur-150
 if not a:continue
 print(n,v[n]['title'][:30], ' '.join(str(s)+' '+b for s,b in a if s>=start-6)[:int(sys.argv[3])])
