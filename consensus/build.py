"""Builds the merged (consensus) rule library from reviewer verdicts.

Purpose: give agents one canonical rule per idea, with which coaches agree and where they conflict, without deleting the per-coach source files.
Pass 1 verdicts (consensus/judged/judged_*.txt) refer to clusters in consensus/clusters.jsonl; pass 2 verdicts (consensus/judged/sweep_*.txt) refer to chunks in
consensus/sweep_chunks.jsonl, which list the canonical ids left after pass 1. Verdict lines: GROUP|label|canonical|others|note and CONFLICT|label|ids|note.
Writes consensus/rules.jsonl and consensus/conflicts.jsonl. Run: python3 consensus/build.py [--pass1-only] (pass 1 only is what sweep.py needs as input).
"""
import glob
import json
import sys


def read_verdicts(pattern, memberships, claimed):
    """Parse verdict files matching pattern; keep only lines whose ids all belong to their cluster or chunk and (for groups) are not already claimed. Returns (groups, conflicts, skipped_count)."""
    groups, conflicts, skipped = [], [], 0
    for path in sorted(glob.glob(pattern)):
        for line in open(path, encoding='utf-8'):
            parts = line.rstrip('\n').split('|')
            if parts[0] not in ('GROUP', 'CONFLICT') or len(parts) < (5 if parts[0] == 'GROUP' else 4):
                continue
            label = int(parts[1]) if parts[1].isdigit() else parts[1]
            note = parts[-1]
            raw = [parts[2]] + parts[3].split(',') if parts[0] == 'GROUP' else parts[2].split(',')
            ids = [item.strip() for item in raw if item.strip()]
            if label not in memberships or not set(ids) <= memberships[label] or len(set(ids)) != len(ids) or len(ids) < 2:
                skipped += 1
                continue
            if parts[0] == 'GROUP':
                if claimed & set(ids):
                    skipped += 1
                    continue
                claimed |= set(ids)
                groups.append((ids, note))
            else:
                conflicts.append({'label': label, 'ids': ids, 'note': note})
    return groups, conflicts, skipped


def memberships_from(path, key):
    """Load a membership file into {label: set of ids}."""
    result = {}
    for line in open(path):
        row = json.loads(line)
        result[row[key]] = set(row['members'])
    return result


def main():
    """Apply pass 1 (and pass 2 unless --pass1-only) to all rules, write the canonical records and conflicts, print counts."""
    rules = {}
    for line in open('consensus/all_rules.jsonl', encoding='utf-8'):
        rule = json.loads(line)
        rules[rule['id']] = rule
    members = {rule_id: [rule_id] for rule_id in rules}
    notes = {}
    conflicts, skipped_total = [], 0
    stages = [('consensus/judged/judged_*.txt', memberships_from('consensus/clusters.jsonl', 'cluster'))]
    if '--pass1-only' not in sys.argv:
        stages.append(('consensus/judged/sweep_*.txt', memberships_from('consensus/sweep_chunks.jsonl', 'chunk')))
    for pattern, memberships in stages:
        groups, found, skipped = read_verdicts(pattern, memberships, set())
        conflicts += found
        skipped_total += skipped
        for ids, note in groups:
            canonical, others = ids[0], ids[1:]
            if canonical not in members or any(other not in members for other in others):
                skipped_total += 1
                continue
            for other in others:
                members[canonical] += members.pop(other)
            notes[canonical] = (notes[canonical] + ' / ' if canonical in notes else '') + note
    with open('consensus/rules.jsonl', 'w', encoding='utf-8') as handle:
        for rule_id, merged in members.items():
            record = dict(rules[rule_id])
            record['merged_ids'] = merged
            record['also_said_by'] = [{'id': other, 'coach': rules[other]['coach'], 'url': rules[other]['source']['url'], 'player_rank': rules[other].get('player_rank', 'unknown')} for other in merged[1:]]
            record['coaches'] = sorted({rules[other]['coach'] for other in merged})
            record['agreement'] = len(record['coaches'])
            record['merge_note'] = notes.get(rule_id, '')
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
    with open('consensus/conflicts.jsonl', 'w', encoding='utf-8') as handle:
        for conflict in conflicts:
            handle.write(json.dumps(conflict, ensure_ascii=False) + '\n')
    cross = sum(1 for merged in members.values() if len({rules[other]['coach'] for other in merged}) > 1)
    print(len(rules), 'rules ->', len(members), 'canonical;', sum(1 for merged in members.values() if len(merged) > 1), 'merged groups;', len(conflicts), 'conflicts;', skipped_total, 'verdict lines skipped;', cross, 'canonical rules backed by 2+ coaches')


if __name__ == '__main__':
    main()
