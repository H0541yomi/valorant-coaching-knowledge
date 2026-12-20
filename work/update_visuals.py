from pathlib import Path
p=Path('work/build.py');s=p.read_text()
s=s.replace('rules=[];sources=',"""visuals={1:(131,'Omen smoke preview'),312:(454,'Ascent Lane sightline'),325:(963,'Haven containment diagram'),326:(996,'Lotus door route diagram'),349:(373,'Ascent B plant comparison'),350:(459,'Hookah wire alignment'),356:(1798,'Split CT approach'),357:(3256,'deeper Omen smoke preview'),362:(853,'Bind rotation diagram'),366:(1819,'Cascade in the duel')}
visual_by_video={}
rules=[];sources=""")
s=s.replace(' if n in screens:\n  rules',""" if j in visuals:
  sec,detail=visuals[j]
  assert Path(f'work/stills/{n}_{sec}.png').exists()
  visual_by_video[n]=detail+' at '+time(sec)
  rules[-1]['source'].update(frame_url=link(n,sec),frame_context=detail)
 if n in screens:
  rules""")
s=s.replace(" (out/(scope+'.md')).write_text", """  if 'frame_url' in src:lines.extend([f"[View frame · {src['frame_context']}]({src['frame_url']})",''])
 (out/(scope+'.md')).write_text""")
s=s.replace("visual_inspection=('student notes", "visual_inspection=(visual_by_video[n] if n in visual_by_video else 'student notes")
s=s.replace("+' [Source ↗]('+p['source_url']+')' for p", "+' [Source ↗]('+p['source_url']+')'+(' · [On-screen notes]('+p['notes_screen_url']+')' if p['notes_screen_url'] else '') for p")
s=s.replace("i=x['id'];t=read(n);d=meta(n)", "i=x['id'];t=[(sec,b) for sec,b in read(n) if b.strip()];d=meta(n)")
s=s.replace("title=x['title'],url=link(n)", "title=x['title'].strip('\\u200b ') or 'Untitled upload ('+i+')',url=link(n)").replace("title=v[n]['title'],seconds=s", "title=v[n]['title'].strip('\\u200b ') or 'Untitled upload ('+v[n]['id']+')',seconds=s")
p.write_text(s)
p=Path('work/package.py');s=p.read_text().replace('Some notes were read using OCR alongside captions.',"Selected map diagrams and gameplay stills are linked via frame_url on {sum('frame_url' in x['source'] for x in g+m)} rules. Some notes were read using OCR alongside captions.".replace("'frame_url' in x['source']",'"frame_url" in x["source"]'))
s=s.replace('Scanned all {sum','Scanned all {sum').replace('This is a text pattern scan','This is a text pattern scan')
p.write_text(s)
p=Path('work/browser.js');s=p.read_text().replace("b.querySelector('span').innerText","b.querySelector('span')?.innerText??''");p.write_text(s)
p=Path('coaching/README.md');s=p.read_text().replace('This is a text pattern scan with selected passages read in context.', 'The scan groups all nonempty captions by time. It excludes six other-game uploads and two comedy uploads from the coaching candidate search. I read selected passages in context.').replace('**Partial collection,','**Partial coaching review,');p.write_text(s)
