from read import *
import csv,collections as co,hashlib
from datetime import timedelta
out=Path('coaching');out.mkdir(exist_ok=True)
def dump(name,items):
 (out/name).write_text(''.join(json.dumps(i,ensure_ascii=False)+'\n' for i in items))
def link(n,s=0):return 'https://www.youtube.com/watch?v='+v[n]['id']+('&t='+str(int(s))+'s' if s else '')
def time(s):return str(timedelta(seconds=int(s)))
def meta(n):
 p=Path('work/meta/'+v[n]['id']+'.json')
 return json.loads(p.read_text()) if p.exists() else {}
notes={8,9,10,11,12,36,37,38,41,43,44,45,46,47,48,49,51,60,61,64,65,70,71,101,102,103,104}
screens={int(n):t for n,t in json.loads(Path('work/screen.json').read_text()).items()}
stills={int(p.stem.split('_')[0]):int(p.stem.split('_')[1]) for p in Path('work/stills').glob('*.png')}
none_reviewed={int(k):s for k,s in json.loads(Path('work/reviewed_none.json').read_text()).items()}
visuals={1:(131,'Omen smoke preview'),312:(454,'Ascent Lane sightline'),325:(963,'Haven containment diagram'),326:(996,'Lotus door route diagram'),349:(373,'Ascent B plant comparison'),350:(459,'Hookah wire alignment'),356:(1798,'Split CT approach'),357:(3256,'deeper Omen smoke preview'),362:(853,'Bind rotation diagram'),366:(1819,'Cascade in the duel')}
visual_by_video={}
rules=[];sources=co.defaultdict(list)
for j,line in enumerate(open('work/rules'),1):
 n,s,cat,when,action,why,check,exception=line.strip().split('|');n=int(n);s=int(s)
 m,_,topic=cat.rpartition('/')
 assert s<v[n]['duration'] and (read(n) or n in [53,99,275])
 rid='W%03d'%j
 sources[n].append(rid)
 rules.append(dict(id=rid,scope='map' if m else 'general',map=m or None,topic=topic,when=when,action=action,why=why,vod_check=check,exception=exception,source=dict(video_id=v[n]['id'],title=v[n]['title'].strip('\u200b ') or 'Untitled upload ('+v[n]['id']+')',seconds=s,url=link(n,s),evidence={99:('student_tracker_frame' if j in [71,101,102] else 'caption_passage'),275:('student_tracker_clip' if j==70 else 'caption_passage'),384:('caption_and_diagram' if j==120 else 'caption_passage'),53:'reused_student_notes_frame'}.get(n,'caption_passage')),patch_check=bool(m) or topic in ['Mechanics','Utility','Smokes','Practice','Economy','Flashes','Sentinel','Initiator'],status='reviewed_paraphrase'))
 if j==401:rules[-1]['source']['evidence']='student_tracker_frame'
 if j in visuals:
  sec,detail=visuals[j]
  assert Path(f'work/stills/{n}_{sec}.png').exists()
  visual_by_video[n]=detail+' at '+time(sec)
  rules[-1]['source'].update(frame_url=link(n,sec),frame_context=detail)
 if n in screens:
  rules[-1]['source']['notes_screen_url']=link(n,screens[n])
  rules[-1]['source']['notes_screen_scope']='same_review_not_necessarily_same_tip'
assert len({r['action'] for r in rules})==len(rules)
RANK_WORDS={'iron':'Iron','bronze':'Bronze','silver':'Silver','gold':'Gold','plat':'Platinum','platinum':'Platinum','diamond':'Diamond','dia':'Diamond','ascendant':'Ascendant','asc':'Ascendant','immortal':'Immortal','imm':'Immortal','radiant':'Radiant'}
RANK_PATTERN=re.compile(r'\b('+'|'.join(RANK_WORDS)+r')\b(?:\s*([123])\b)?',re.I)
CHAPTER_PATTERN=re.compile(r'^\s*(?:(\d{1,2}:\d\d(?::\d\d)?)\s+)?([A-Z0-9/\' &.-]{4,70}?)\s*(?:VOD REVIEW)?\s*$')
def rank_segments(video_number):
 """Reads description chapter lines such as '2:57 NEON ASCENT DIAMOND 2 VOD REVIEW' into (start_seconds, rank) pairs for the coached player."""
 found=[]
 for line in meta(video_number).get('desc','').splitlines():
  match=CHAPTER_PATTERN.match(line.strip())
  if not match or not (match.group(1) or 'VOD REVIEW' in line.upper()):continue
  rank=RANK_PATTERN.search(match.group(2))
  if not rank:continue
  start=sum(int(part)*60**power for power,part in enumerate(match.group(1).split(':')[::-1])) if match.group(1) else 0
  found.append((start,RANK_WORDS[rank.group(1).lower()]+(' '+rank.group(2) if rank.group(2) else '')))
 return sorted(found)
RANK_READS={int(key):item for key,item in json.loads(Path('work/ranks.json').read_text()).items()}
VIDEO_READS=json.loads(Path('work/ranks_video.json').read_text())
def player_rank(video_number,seconds):
 """Returns (rank, source, confidence, candidate) for the coached player at a video second: description chapters first, then the thumbnail, title and caption-intro reads. Low-confidence reads are kept as a candidate only."""
 segments=rank_segments(video_number)
 if segments:
  ranks={rank for _,rank in segments}
  if len(segments)==1 or len(ranks)==1:return segments[0][1],'description','high',None
  current=[rank for start,rank in segments if start<=seconds]
  if current:return current[-1],'description_chapter','high',None
 read=RANK_READS.get(video_number)
 if not read or read['rank']=='unknown':
  graphic=VIDEO_READS.get(v[video_number]['id'])
  if graphic and graphic['rank']!='unknown':read={'rank':graphic['rank'],'source':'video_graphic','confidence':graphic['confidence']}
 if not read:return 'unknown','unknown',None,None
 rank=read['rank']
 if rank in ('not_applicable','multiple','unknown'):return rank,read['source'],read['confidence'] if rank!='unknown' else None,None
 if read['confidence']=='low':return 'unknown',read['source'],'low',rank
 return rank,read['source'],read['confidence'],None
AGENT_ALIASES={'Cipher':'Cypher','Brim':'Brimstone','Kayo':'KAY/O'}
AGENT_NAMES=['Astra','Breach','Brimstone','Brim','Chamber','Clove','Cypher','Cipher','Deadlock','Fade','Gekko','Harbor','Iso','Jett','KAY/O','Kayo','Killjoy','Neon','Omen','Phoenix','Raze','Reyna','Sage','Skye','Sova','Tejo','Veto','Viper','Vyse','Waylay','Yoru']
agent_pattern=re.compile(r'\b('+'|'.join(map(re.escape,AGENT_NAMES))+r")(?:'s)?\b")
for r in rules:
 # Agent-specific rules name an agent in their category, situation or action. Map rules keep scope map and gain the agents field.
 r['player_rank'],r['rank_source'],r['rank_confidence'],r['rank_candidate']=player_rank(next(n for n,x in enumerate(v) if x['id']==r['source']['video_id']),r['source']['seconds'])
 r['agents']=sorted({AGENT_ALIASES.get(a,a) for a in agent_pattern.findall(' '.join([r['topic'],r['when'],r['action']]))})
 if r['agents'] and r['scope']=='general':r['scope']='agent'
ROLE_AGENTS={'duelist':['Jett','Raze','Reyna','Phoenix','Yoru','Neon','Iso','Waylay'],'dive_duelist':['Jett','Neon','Yoru','Waylay'],'flash_initiator':['Breach','Skye','KAY/O','Gekko'],'recon_initiator':['Sova','Fade','Tejo'],'initiator':['Sova','Fade','Skye','KAY/O','Breach','Gekko','Tejo'],'sentinel':['Killjoy','Cypher','Sage','Chamber','Deadlock','Vyse','Veto'],'smokes':['Omen','Brimstone','Viper','Astra','Harbor','Clove']}
ROLE_WORDS={'duelist':r'\bduelists?\b|\bentry (?:frag|player|role)','dive_duelist':r'\bdive duelist','flash_initiator':r'\bflash initiator|\bpop flash','recon_initiator':r'\brecon\b|\bdrone\b|\bdart\b','initiator':r'\binitiators?\b','sentinel':r'\bsentinels?\b|\banchors?\b','smokes':r'\bcontrollers?\b|\bone[- ]way|\bsmoke (?:placement|player|role)|\bdouble smokes?'}
ROLE_WORDS={k:re.compile(x,re.I) for k,x in ROLE_WORDS.items()}
for r in rules:
 # Role buckets come from named agents plus role words in the category, situation or action. A rule can sit in several roles.
 text=' '.join([r['topic'],r['when'],r['action']])
 r['roles']=[role for role in ROLE_AGENTS if set(r['agents'])&set(ROLE_AGENTS[role]) or ROLE_WORDS[role].search(text) or (role=='smokes' and re.search('smoke|controller',r['topic'],re.I))]
for scope in ['general','map','agent']:
 z=[r for r in rules if (r['agents'] if scope=='agent' else r['scope']==scope)];print(scope,len(z));fname='agent_rules' if scope=='agent' else scope;dump(fname+'.jsonl',z)
 lines=['# '+{'map':'Map-specific play','agent':'Agent-specific play (rules that also name a map appear here and in the map list)'}.get(scope,'General play and practice'),'','These are conditional paraphrases. Reasons include coaching interpretation. Checks and exceptions are review guidance. Verify current geometry, agent kits and weapon behavior before grading.','']
 last=None
 for r in sorted(z,key=lambda r:((r['agents'][0] if scope=='agent' else r['map'] or r['topic']),r['topic'],r['id'])):
  key=r['agents'][0] if scope=='agent' else r['map'] or r['topic'];src=r['source']
  if key!=last:lines.extend(['## '+key,'']);last=key
  lines.extend([f"### {r['id']} · {r['action']}",'',f"**When** — {r['when']}",'',f"**Why** — {r['why']}",'',f"**Check** — {r['vod_check']}",'',f"**Exception** — {r['exception']}",'',f"[Woohoojin · {time(src['seconds'])} · {src['title']}]({src['url']})",''])
  if 'frame_url' in src:lines.extend([f"[View frame · {src['frame_context']}]({src['frame_url']})",''])
 (out/(fname+'.md')).write_text('\n'.join(lines))
ROLE_TITLES={'duelist':'Duelist','dive_duelist':'Dive duelist','flash_initiator':'Flash initiator','recon_initiator':'Recon initiator','initiator':'Initiator','sentinel':'Sentinel','smokes':'Smokes and controller'}
role_rules=[r for r in rules if r['roles']];dump('role_rules.jsonl',role_rules)
lines=['# Role-specific play','','Each rule appears under every role it applies to. Roles come from the agents a rule names and from role words in its text, so check that the player in the clip actually plays that role. Enemy agents can also trigger a role.','']
for role,title in ROLE_TITLES.items():
 z=[r for r in role_rules if role in r['roles']];lines.extend(['## '+title+' ('+str(len(z))+')',''])
 for r in sorted(z,key=lambda r:(r['map'] or '',r['topic'],r['id'])):
  src=r['source'];lines.extend([f"### {r['id']} · {r['action']}",'',f"**When** — {r['when']}",'',f"**Why** — {r['why']}",'',f"**Check** — {r['vod_check']}",'',f"**Exception** — {r['exception']}",'',f"[Woohoojin · {time(src['seconds'])} · {src['title']}]({src['url']})",''])
(out/'role_rules.md').write_text('\n'.join(lines))
print('roles',{k:sum(k in r['roles'] for r in rules) for k in ROLE_TITLES},'any',len(role_rules))
print('sources',len(sources),'maps',co.Counter(r['map'] for r in rules))
patterns={'smokes':r'\bsmok\w*|\bflush\b|one way','trading':r'\btrad(?:e|ing)|refrag|crossfire|double swing|spacing','economy':r'\beco\b|\bbonus\b|half buy|full buy|anti eco','lurking':r'lurk|flank','mechanics':r'cross ?hair|gun ?fight hygiene|crouch|burst|deadzon|dead zon|straf|shooting error','peeking':r'\bpee?k(?:ing)?\b|\bpeak(?:ing)?\b|angle advantage|off angle','postplant':r'post ?plant|de[f]+use|diffuse|planti?ng|spike down','rotations':r'rotat|retake|anchor','communication':r'\bcomms?\b|communicat|pre.?round|call for|playbook|game plan','utility':r'\butil|moll[yie]|recon|dart|flash|trip|drone|nade|turret|ultimat|line ?up','entry':r'entry|take space|scaling|execut[eio]|map control','practice':r'practice|routine|death ?match|drill|pro vod|aim train'}
patterns={k:re.compile(p,re.I) for k,p in patterns.items()}
directive=re.compile(r"\b(?:you (?:should|need|have to|want to|gotta|can.t|shouldn.t)|we (?:need to|should|want to|have to)|i (?:want (?:you|us)|recommend|would|prefer)|make sure|instead of|stop (?:doing|playing|going)|don.t (?:want|do|need|peek|swing|play)|try to|avoid|the problem|the mistake|important to|supposed to|better to|next time)\b",re.I)
focus=re.compile(r"focus points?|homework|next (?:vod|review|week)|your notes|our notes|write (?:this|that) down|notes for|summarize|work on|next time i (?:see|watch)",re.I)
reason=re.compile(r"because|the reason|so that|otherwise|which means|that way",re.I)
maps=re.compile(r'\b(?:Ascent|Bind|Icebox|Haven|Lotus|Breeze|Pearl|Split|Fracture|Sunset|Abyss|Corrode)\b',re.I)
manifest=[];candidates=[];queue=[];counts=co.Counter()
for n,x in enumerate(v):
 i=x['id'];t=[(sec,b) for sec,b in read(n) if b.strip()];d=meta(n);p=Path('work/scan/'+i+'.json');frames=json.loads(p.read_text()) if p.exists() else [];dur=int(x['duration'] or 0)
 chapters=[]
 for line in d.get('desc','').splitlines():
  mat=re.match(r'^\s*(\d{1,2}:\d\d(?::\d\d)?)\s*(.*)',line)
  if mat and re.search('notes|homework|focus point|recap|takeaway|summary',mat[2],re.I):
   s=sum(int(k)*60**j for j,k in enumerate(mat[1].split(':')[::-1]))
   if s<dur:chapters.append(s)
 for s in chapters:queue.append(dict(video_id=i,seconds=s,url=link(n,s),signal='chapter',confirmed=False))
 if n in screens:
  s=screens[n];queue.append(dict(video_id=i,seconds=s,url=link(n,s),signal='notes_seen',confirmed=True))
 elif n in [53,61,99,275]:
  s={53:610,61:200,99:1250,275:1722}[n];queue.append(dict(video_id=i,seconds=s,url=link(n,s),signal='notes_seen',confirmed=True))
 elif list(Path('work/panels').glob(str(n)+'_*.png')) and n in [100,101,102,103,105,106,108,109,110,111,113,212,274,78,83,86,97]:
  s=int(next(Path('work/panels').glob(str(n)+'_*.png')).stem.split('_')[-1]);queue.append(dict(video_id=i,seconds=s,url=link(n,s),signal='tracker_layout_only',confirmed=False))
 start=len(candidates);tags=co.Counter();last=-100
 for j,(s,b) in enumerate(t):
  if 57<=n<=60 or n in (222,302,224,285):continue
  if focus.search(b) and s-last>35:
   last=s;queue.append(dict(video_id=i,seconds=max(0,s-5),url=link(n,max(0,s-5)),signal='spoken_cue',confirmed=False))
 # Consecutive windows cover all available caption text. Use neighboring segments for context.
 buckets=co.defaultdict(list)
 for s,b in t:buckets[s//30].append(b)
 for k,a in buckets.items():
  if 57<=n<=60 or n in (222,302,224,285):continue
  core=' '.join(a);context=' '.join(buckets.get(k-1,[])[-3:]+a+buckets.get(k+1,[])[:4])
  topics=[label for label,rgx in patterns.items() if rgx.search(context)]
  f=bool(focus.search(core));act=bool(directive.search(core));why=bool(reason.search(context))
  if not (f or (topics and (act or why))):continue
  tags.update(topics);s=max(0,k*30-6)
  candidates.append(dict(video_id=i,start_s=s,end_s=min(dur,(k+1)*30+12),url=link(n,s),topic_hints=topics,map_word_hits=sorted(set(z.title() for z in maps.findall(context))),focus_cue=f,directive_cue=act,reason_cue=why,status='unverified_locator'))
 counts.update(dict(segments=len(t),frames=len(frames),captions=bool(t),scanned=bool(frames),metadata=bool(d),caption_video_seconds=dur if t else 0,duration=dur))
 manifest.append(dict(video_id=i,title=x['title'].strip('\u200b ') or 'Untitled upload ('+i+')',url=link(n),duration_s=dur,upload_date=d.get('date',''),caption_segments=len(t),first_caption_s=t[0][0] if t else '',last_caption_s=t[-1][0] if t else '',storyboard_samples=len(frames),notes_chapters_s=' '.join(map(str,chapters)),candidate_windows=len(candidates)-start,reviewed_rules=' '.join(sources.get(n,[])),review_status=('rules' if sources.get(n) else 'transcript_reviewed_no_coaching: '+none_reviewed[n] if n in none_reviewed else 'not_reviewed'),visual_inspection=(visual_by_video[n] if n in visual_by_video else 'student notes at '+time(screens[n]) if n in screens else 'sampled frame at '+time(stills[n])+' (unverified)' if n in stills else {384:'Garage diagram at 17m07s',275:'clip 28m21s to 28m55s sampled',99:'tracker still',53:'reused notes still',61:'reused notes still'}.get(n,'contact sheet only' if list(Path('work/panels').glob(str(n)+'_*.png')) else 'none')),relevance='other game' if 57<=n<=60 or n in (222,302) else 'comedy or parody' if n in (224,285) else 'Valorant rules found' if n in sources else 'unscreened or unconfirmed'))
video_ranks=co.defaultdict(set)
for rule in rules:video_ranks[rule['source']['video_id']].add(rule['player_rank'])
for row in manifest:
 known=sorted(rank for rank in video_ranks.get(row['video_id'],set()) if rank not in ('unknown','not_applicable','multiple'))
 read=RANK_READS.get(next(n for n,x in enumerate(v) if x['id']==row['video_id']),{})
 row['player_rank']=' / '.join(known) if known else (read.get('rank') if read.get('rank') in ('not_applicable','multiple') else 'unknown')
 row['rank_needed']=bool(row['reviewed_rules']) and row['player_rank']=='unknown'
with open(out/'coverage.csv','w',encoding='utf-8-sig') as f:
 w=csv.DictWriter(f,fieldnames=manifest[0]);w.writeheader();w.writerows(manifest)
dump('review_queue.jsonl',candidates);dump('notes_index.jsonl',queue)
print(counts,len(candidates),co.Counter(q['signal'] for q in queue));print('unique',len(set(x['video_id'] for x in manifest if x['caption_segments'] or x['storyboard_samples'])))
print('bad',len([c for c in candidates if c['start_s']>=c['end_s']]))
for j,r in enumerate(rules,1):
 if j>=60:print(j,r['action'][:36])
sets=[
(660,644,'Jett · late to defense and rushed on attack',['Seek an opening fight with a viable exit.','Rotate on a credible hit early enough to help defend.','Rehearse entry crosshair placement under pressure.'],['W046','W047'],'Count first contacts, arrivals before site loss and first crosshair corrections on entry.'),
(655,554,'Killjoy · too detached from the group',['Put the turret on flank duty.','Reserve lineup play for a genuine denial opportunity.','Stay within reach of the player directly ahead.'],['W011','W012','W010'],'At first contact, can you fight the same opponent before they escape?'),
(620,565,'Fade · immediate crouch sprays',['Stop opening 25 m duels with a crouch spray.','Use attacking Haunt to take space.','Vary defensive Haunt timing.'],['W019','W065'],'Inspect the first burst and the next movement in every comparable duel.'),
(595,962,'Viper · quiet solo queue',['Plan a defensive combination with one teammate.','Include several teammates in the attack plan.','Deliver the call clearly and decisively.'],['W037','W006'],'Review the buy phase for an agreed partner, action and trigger.'),
(478,752,'Frequent spraying and little map study',['Demonstrate appropriate fight technique in about 80% of reviewed duels.','Bring written observations from high-level play on the reviewed map.'],['W048','W049'],'Score the duels separately from their outcomes and ask for the reasoning behind one copied decision.'),
(639,572,'Fade · overly passive attacking rounds',['Preselect two rounds for early utility and an assertive follow-up.','Fake a previously successful hit.','Continue practicing coordinated setups.'],['W061','W085','W037'],'Review enemy reactions to the repeated cue and whether teammates could act on the utility.'),
(99,1249,'Split · excessive caution',['When Ropes is smoked, join the Heaven swing.','When Mid pressure draws rotations, speed up a plausible A flank.','Review whether the timing risk was justified even if punished.'],['W101','W102','W071'],'Grade the information available when the player accelerated. A death is never the objective.'),
(53,606,'Reused tracker example · planning around the buy',['Adapt the attack plan to enemy weapons.','Call a fast rotation plan when sites repeatedly fall.','Start centrally enough to support before the plant.'],['W103','W104'],'Compare support arrival with site loss across eligible rounds.'),
(585,954,'Reading an unfamiliar opponent',['Identify the deviation from a typical defense.','If stuck, test a substantial pace change.','Study which lanes strong defenders contest on this map.'],['W057','W081','W084'],'Record which defender or utility moved after the change of pace.'),
(650,665,'Omen · isolated during disadvantaged rounds',['Take a calculated initiative when behind on guns or players.','Start and stay closer to teammates.'],['W033','W010'],'Check whether the opening created a local advantage and whether an ally could trade.')]
sets.extend([
(111,1285,'Converting a lead and fixing vertical peeks',['Find brief minimap checks during chaotic site hits.','When the clock favors you, wait unless an ally needs a trade.','Drill a badly missed vertical peek ten clean times at speed.'],['W131','W132','W133'],'Review the first exposure on the same vertical peek and count unforced duels while ahead.'),
(7,2490,'Jett · a trapped defender',['Pull their crosshair away from your teammate.','Choose a landing that keeps you alive.','Time the dash so the teammate can shoot before you die.'],['W151'],'Review the teammate’s first possible shot relative to the defender turning.'),
(384,1755,'Controller · adjusting risk to the buy',['Avoid smoking a strong site so early that the attackers reconsider.','Reserve the biggest gambles for weak buys and avoid risking a better gun without a reason.'],['W121','W122'],'Label the buy and enemy commitment at each early cast or risky peek.'),
(99,1282,'Split · coordinated fights and defensive smoke discipline',['Prefer joining the real fight over covering every remote possibility.','On defense require fresh evidence for the second smoke.'],['W101','W129'],'Review each second smoke against the latest reliable sighting.'),
(14,1600,'Ascent · late lurks and gunplay',['Keep the Mid lurk but arrive before the rotator reaches Market.','Practice spray control and bursting in two deathmatches on ranked days.','Join at least half of site-hit, retake and post-plant engagements with your gun.'],['W153','W022','W401'],'Compare lurk arrival times and firing patterns in equivalent duels.')
])
sets.extend(json.loads(Path('work/more_sets.json').read_text()))
packs=[dict(context=c,changes=a,related_rule_ids=ids,proposed_follow_up=follow,source_url=link(n,s),notes_screen_url=link(n,screens[n]) if n in screens else None,video_id=v[n]['id'],seconds=s,evidence='screen' if n==53 or (n==99 and s==1249) else 'captions_and_screen' if n==14 else 'captions') for n,s,c,a,ids,follow in sets]
dump('assignments.jsonl',packs)
(out/'assignments.md').write_text('# Student assignments\n\nThese paraphrase individual reviews. Follow-up tests are proposed here. Adapt the changes to the player.\n\n'+'\n\n'.join('## '+p['context']+'\n\n'+'\n'.join(f'{k}. {a}' for k,a in enumerate(p['changes'],1))+'\n\n**Next review** — '+p['proposed_follow_up']+' [Source ↗]('+p['source_url']+')'+(' · [On-screen notes]('+p['notes_screen_url']+')' if p['notes_screen_url'] else '') for p in packs))
assert all(set(p['related_rule_ids'])<={r['id'] for r in rules} for p in packs)
assert len(set(x['video_id'] for x in manifest))==len(v)
assert all(0<=c['start_s']<c['end_s'] for c in candidates)
assert all(0<=q['seconds']<next(x['duration_s'] for x in manifest if q['video_id']==x['video_id']) for q in queue)
