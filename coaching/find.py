"""Offline retrieval. Example: python3 find.py --map Split --query Heaven"""
import argparse,json,pathlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--map',help='Include general rules and only this map')
p.add_argument('--query',default='',help='Space-separated terms, all required')
p.add_argument('--topic',default='')
p.add_argument('--rank',default='',help='Only rules whose coached player rank starts with this, such as Diamond')
p.add_argument('--role',default='',help='Only rules tagged with this role, such as sentinel or smokes')
p.add_argument('--agent',default='',help='Only rules naming this agent')
p.add_argument('--json',action='store_true')
a=p.parse_args()
seen=set()
for file in ['general.jsonl','map.jsonl','agent_rules.jsonl','role_rules.jsonl']:
 for line in pathlib.Path(__file__).with_name(file).read_text().splitlines():
  r=json.loads(line)
  if r['id'] in seen:continue
  seen.add(r['id'])
  if a.map and r['map'] and r['map'].casefold()!=a.map.casefold():continue
  if a.agent and a.agent.casefold() not in [x.casefold() for x in r.get('agents',[])]:continue
  if a.rank and not str(r.get('player_rank','')).casefold().startswith(a.rank.casefold()):continue
  if a.role and a.role.casefold() not in r.get('roles',[]):continue
  if a.topic.casefold() not in r['topic'].casefold():continue
  if not all(t in ' '.join(str(v) for k,v in r.items() if k!='source').casefold() for t in a.query.casefold().split()):continue
  if a.json:print(line)
  else:print(r['id'],r['map'] or 'General','·',r['topic'],'\n',r['when'],'→',r['action'],'\n',r['why'],'\n Check —',r['vod_check'],'\n Exception —',r['exception'],'\n',r['source']['url'],'\n')
