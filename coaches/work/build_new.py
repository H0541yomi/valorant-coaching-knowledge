"""Builds per-coach rules.jsonl for bonkar, Dopai and CHARLATAN from the merged pipe-format file coaches/work/rules.

Purpose: turn reviewer output (9 pipe fields per rule, plus RANK/NONE lines) into the same kind of source-linked JSONL records the Woohoojin library uses.
Run from the project root: python3 coaches/work/build_new.py
"""
import csv
import json
from pathlib import Path

MAPS = {'Ascent', 'Bind', 'Breeze', 'Fracture', 'Haven', 'Icebox', 'Lotus', 'Pearl', 'Split', 'Sunset', 'Abyss', 'Corrode', 'Summit'}
COACH_PREFIX = {'bonkar': 'B', 'dopai': 'D', 'charlatan': 'C'}
videos = [json.loads(line) for line in open('coaches/work/videos.jsonl')]
VIDEO_READS = json.load(open('work/ranks_video.json'))
FOOTAGE = {}
for _line in open('coaches/work/footage.txt', encoding='utf-8'):
    _parts = _line.rstrip('\n').split('|')
    FOOTAGE[_parts[0]] = _parts


def video_rank(video_number, rank_lines):
    """Pick the best known rank for a video: spoken coached-player rank first, then title/description rank from the inventory, else unknown."""
    for seconds, rank, who in rank_lines.get(video_number, []):
        if who in ('coached player', 'viewer'):
            return {'player_rank': rank, 'rank_source': 'transcript', 'rank_subject': who}
    video = videos[video_number]
    graphic = VIDEO_READS.get(video['id'])
    if graphic and graphic['rank'] not in ('unknown', 'not_applicable', 'multiple') and graphic['confidence'] in ('high', 'medium'):
        return {'player_rank': graphic['rank'], 'rank_source': 'video_graphic', 'rank_subject': 'coached player'}
    if video['player_rank'] != 'unknown':
        return {'player_rank': video['player_rank'], 'rank_source': video['rank_source'], 'rank_subject': 'unverified'}
    for seconds, rank, who in rank_lines.get(video_number, []):
        return {'player_rank': rank, 'rank_source': 'transcript', 'rank_subject': who}
    if graphic and graphic['rank'] in ('not_applicable', 'multiple'):
        return {'player_rank': graphic['rank'], 'rank_source': 'video_graphic', 'rank_subject': graphic['rank']}
    if graphic and graphic['rank'] != 'unknown':
        return {'player_rank': 'unknown', 'rank_source': 'video_graphic', 'rank_subject': 'unknown', 'rank_candidate': graphic['rank']}
    return {'player_rank': 'unknown', 'rank_source': 'none', 'rank_subject': 'unknown'}


HD_IDS = set(open('coaches/work/footage_hd_ids.txt').read().split()) if Path('coaches/work/footage_hd_ids.txt').exists() else set()
# Rules rescued by the second-chance review (frames taken later in the passage: 9 and 16 seconds after the start for general rules, 16 and 24 for map rules).
LATE_IDS = set(open('coaches/work/footage_late_ids.txt').read().split()) if Path('coaches/work/footage_late_ids.txt').exists() else set()


def apply_footage(rule):
    """Record the footage review result on a rule: clarified rules get the frame description, the improved visual check and a frame link and no longer need a screen check; reviewed-but-unclear ones are marked so; the rest stay unreviewed."""
    result = FOOTAGE.get(rule['id'])
    if not result:
        rule['screen_status'] = 'not_reviewed' if rule['screen_needed'] else 'not_needed'
        return
    rule['screen_status'] = 'clarified' if result[1] == 'clarified' else 'unclear_after_review'
    if result[1] == 'clarified':
        rule['screen_needed'] = False
        rule['frame_shows'] = result[2]
        rule['vod_check_visual'] = result[3]
        rule['frame_url'] = '%s&t=%ds' % (rule['source']['url'].split('&t=')[0], rule['source']['seconds'] + 4)
        if rule['id'] in LATE_IDS:
            offsets = (16, 24) if rule['map'] else (9, 16)
            rule['frame_url'] = '%s&t=%ds' % (rule['source']['url'].split('&t=')[0], rule['source']['seconds'] + offsets[0])
            rule['frame_basis'] = 'two 640x360 frames captured from the playing video %d and %d seconds after the passage start (second-chance review; the first frame at 3 seconds was unclear)' % offsets
        elif rule['id'] in HD_IDS:
            rule['frame_url'] = '%s&t=%ds' % (rule['source']['url'].split('&t=')[0], rule['source']['seconds'] + 3)
            rule['frame_basis'] = 'one or two 640x360 frames captured from the playing video 3 (and 9) seconds after the passage start'
        else:
            rule['frame_basis'] = 'one 320x180 storyboard still taken 4 seconds after the passage start'


def update_coverage(coach, reviewed_ids, none_ids):
    """Mark each video row in coaches/<coach>/coverage.csv as reviewed, reviewed_no_coaching, or leave it as it was (not_reviewed or no_captions)."""
    path = Path('coaches/%s/coverage.csv' % coach)
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    for row in rows:
        if row['video_id'] in reviewed_ids:
            row['review_status'] = 'reviewed'
        elif row['video_id'] in none_ids:
            row['review_status'] = 'reviewed_no_coaching'
    with open(path, 'w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    """Read coaches/work/rules, normalize categories, write coaches/<coach>/rules.jsonl and print counts."""
    rank_lines = {}
    none_videos = set()
    rules_by_coach = {coach: [] for coach in COACH_PREFIX}
    for line in open('coaches/work/rules', encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith(('SET|', '#')):
            continue
        if line.startswith('NONE|'):
            none_videos.add(int(line.split('|')[1]))
            continue
        parts = line.split('|')
        if parts[0] == 'RANK':
            rank_lines.setdefault(int(parts[1]), []).append((int(parts[2]), parts[3], parts[4]))
            continue
        video_number, seconds, category, situation, action, reason, vod_check, exception, screen = parts
        video_number, seconds = int(video_number), int(seconds)
        if '/' not in category and category.split(' ')[0] in MAPS and len(category.split(' ')) > 1:
            category = category.split(' ')[0] + '/' + category.split(' ', 1)[1]
        map_name, _, topic = category.partition('/') if '/' in category else (None, '', category)
        video = videos[video_number]
        rules_by_coach[video['coach']].append({
            'coach': video['coach'], 'scope': 'map' if map_name else 'general', 'map': map_name, 'topic': topic,
            'when': situation, 'action': action, 'why': reason, 'vod_check': vod_check, 'exception': exception,
            'screen_needed': screen != 'no', 'screen_note': screen[6:] if screen != 'no' else '',
            'source': {'video_id': video['id'], 'title': video['title'], 'seconds': seconds,
                       'url': 'https://www.youtube.com/watch?v=%s&t=%ds' % (video['id'], seconds), 'evidence': 'caption_passage', 'upload_date': video['date']},
            '_video_number': video_number,
        })
    for coach, rules in rules_by_coach.items():
        with open('coaches/%s/rules.jsonl' % coach, 'w', encoding='utf-8') as handle:
            for index, rule in enumerate(rules, 1):
                rule['id'] = '%s%04d' % (COACH_PREFIX[coach], index)
                rule.update(video_rank(rule.pop('_video_number'), rank_lines))
                apply_footage(rule)
                handle.write(json.dumps(rule, ensure_ascii=False) + '\n')
        update_coverage(coach, {rule['source']['video_id'] for rule in rules}, {videos[number]['id'] for number in none_videos if videos[number]['coach'] == coach})
        print(coach, len(rules), 'rules,', sum(rule['screen_needed'] for rule in rules), 'need screen check')


if __name__ == '__main__':
    main()
