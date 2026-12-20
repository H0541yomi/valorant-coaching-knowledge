"""Validates a new-coach rule file against coaches/work/read.py; prints problems, exits 1 on any."""
import json, sys
sys.path.insert(0, "coaches/work")
from read import read, v

MAPS = {'Ascent','Bind','Breeze','Fracture','Haven','Icebox','Lotus','Pearl','Split','Sunset','Abyss','Corrode','Summit'}

def main(path, allowed):
    """Check each line: 9 pipe fields, allowed video index, valid second, sane category, Screen field, and that every allowed video is covered by rules or NONE."""
    problems = 0; covered = set()
    for number, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('NONE|'):
            covered.add(int(line.split('|')[1])); continue
        if line.startswith('RANK|'):
            p = line.split('|')
            if len(p) != 5 or int(p[1]) not in allowed: print(number, 'bad RANK line'); problems += 1
            continue
        if line.startswith('SET|'): continue
        parts = line.split('|')
        if len(parts) != 9: print(number, 'fields', len(parts)); problems += 1; continue
        n, seconds, category = int(parts[0]), int(parts[1]), parts[2]; covered.add(n)
        if n not in allowed: print(number, 'video not in slice', n); problems += 1
        elif not (0 <= seconds < v[n]['duration']): print(number, 'bad seconds', n, seconds); problems += 1
        if '/' in category and category.split('/')[0] not in MAPS: print(number, 'bad map in category', category); problems += 1
        if any(not p.strip() for p in parts[2:]): print(number, 'empty field'); problems += 1
        if not (parts[8] == 'no' or parts[8].startswith('yes - ')): print(number, 'Screen field must be "no" or "yes - ..."'); problems += 1
    for n in sorted(set(allowed) - covered): print('video not covered', n); problems += 1
    return problems

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1], set(json.load(open(sys.argv[2])))) else 0)
