import json, csv, zipfile, re, collections
from pathlib import Path
out=Path('coaching')
def items(name):return list(map(json.loads,(out/(name+'.jsonl')).read_text().splitlines()))
g,m,p,q,a=map(items,['general','map','assignments','notes_index','review_queue'])
ag=items('agent_rules');ro=items('role_rules');g=g+[x for x in ag if x['scope']=='agent']  # agent-only rules count with general for totals
rows=list(csv.DictReader((out/'coverage.csv').open(encoding='utf-8-sig')))
lookup={r['video_id']:r for r in rows}
assert len(rows)==len(lookup)==662
ids={r['id'] for r in g+m};assert len(ids)==len(g+m)
assert all(set(x['related_rule_ids'])<=ids for x in p)
for r in g+m:
 s=r['source'];v=lookup[s['video_id']]
 assert r['id'] in v['reviewed_rules'].split() and 0<=s['seconds']<int(v['duration_s'])
 assert s['url']==v['url']+('&t='+str(s['seconds'])+'s' if s['seconds'] else '')
 assert r['id'] in (out/({'agent':'agent_rules'}.get(r['scope'],r['scope'])+'.md')).read_text()
text=(out/'README.md').read_text()
def sub(pattern,new):
 global text
 text,count=re.subn(pattern,lambda match:new,text)
 assert count==1,pattern
maps=sorted({x['map'] for x in m});names=', '.join(maps[:-1])+' and '+maps[-1]
sub(r'\d+ examples of student assignments',f'{len(p)} examples of student assignments')
sub(r'The \d+ rules include .*? uploads\.',f"The {len(ids)} rules include {len([x for x in g if x['scope']=='general'])} general lessons, {len([x for x in g if x['scope']=='agent'])} agent-specific lessons and {len(m)} for {names}. {len(ag)} rules name an agent and are listed in agent_rules.jsonl, including {len([x for x in ag if x['scope']=='map'])} that are also map rules. {len(ro)} rules fit one or more roles (duelist, dive duelist, flash initiator, recon initiator, initiator, sentinel, smokes) and are listed in role_rules.jsonl. They use passages or screens from {len(set(x['source']['video_id'] for x in g+m))} uploads.")
sub(r'YouTube limited .*?requests.*?collection\.',"YouTube limited direct caption requests. The virtual browser recovered more transcripts through YouTube’s transcript panel. No upload was watched end to end for this collection.")
caps=[x for x in rows if int(x['caption_segments'])]
secs=sum(int(r['duration_s']) for r in caps)
sub(r'Scanned all .*?listed runtime\.',f"Scanned all {sum(int(r['caption_segments']) for r in caps):,} saved caption segments from {len(caps)} uploads totaling {secs//3600} h {secs//60%60:02} min of listed runtime.")
text=text.replace('stills and a sampled','stills, a Haven Garage smoke diagram at 17:07 and a sampled')
u=sum(bool(int(x['caption_segments']) or int(x['storyboard_samples'])) for x in rows)
sub(r'\| Gaps \| .*? \|',f'| Gaps | Every upload transcript has now been read through for coaching content: {sum(bool(x["reviewed_rules"]) for x in rows)} contributed rules and {sum(x["review_status"].startswith("transcript_reviewed") for x in rows)} had no coaching content. {sum(x["review_status"]=="not_reviewed" for x in rows)} are unreviewed. Footage was not watched end to end, and rules from the latest pass rest on captions alone. |')
extra=sum('student notes at' in x['visual_inspection'] for x in rows)
sub(r'\| Visual reading \| .*? \|',f'| Visual reading | Inspected a 31-frame contact sheet, selected stills, a Haven Garage diagram, a sampled Lotus Brimstone clip and {extra} more student note screens via the browser. Selected map diagrams and gameplay stills are linked via frame_url on {sum("frame_url" in x["source"] for x in g+m)} rules. Some notes were read using OCR alongside captions. A notes screen linked to a review may cover only some of the advice. |')
c=collections.Counter(x['signal'] for x in q)
sub(r'contains [\d,]+ locations\..*?observed note screens\.',f"contains {len(q):,} locations. The signals are {c['chapter']} chapter labels, {c['spoken_cue']} speech cues, {c['tracker_layout_only']} possible tracker layouts and {c['notes_seen']} observed note screens.")
sub(r'contains [\d,]+ candidate windows',f'contains {len(a):,} candidate windows')
(out/'README.md').write_text(text)
file=Path('woohoojin-coaching.zip')
with zipfile.ZipFile(file,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for f in sorted(out.iterdir()):
  if f.is_file() and f.suffix in ['.md','.csv','.jsonl','.py']:z.write(f)
with zipfile.ZipFile(file) as z:assert z.testzip() is None
print(len(ids),len(p),len(caps),u,len(a),c)
