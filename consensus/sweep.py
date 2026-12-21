"""Writes review chunks for the second merge pass (semantic sweep).

Purpose: the first pass only compared rules that share many words, so it misses duplicates worded differently (especially across coaches).
This pass lists every canonical rule from consensus/rules.jsonl in topic order, in chunks of about 600, so a reviewer can spot same-advice rules that sit near each other.
Run: python3 consensus/sweep.py OUTPUT_DIRECTORY. Writes OUTPUT_DIRECTORY/sweep_NN.txt (reviewer input) and consensus/sweep_chunks.jsonl (chunk membership used to validate verdicts).
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

STOP = set('the a an and or of to in on at for with is are be it its this that you your they their them as by from when if then so not no do does into up out can will should must may more most than too very each any all one two player players enemy enemies team round rounds'.split())
CHUNK = 600


def keyword(rule, frequency, count):
    """Return the rarest-but-not-singleton significant word of the rule's action; rules about one idea tend to share it, so sorting by it puts them next to each other."""
    words = [word.rstrip('s') for word in re.findall(r"[a-z]+", rule['action'].lower()) if word not in STOP and len(word) > 3]
    scored = [(math.log(count / frequency[word]), word) for word in set(words) if 2 <= frequency[word] < count * 0.08]
    return max(scored)[1] if scored else 'zzz'


def main():
    """Sort canonical rules by map, topic and keyword, cut them into chunks and write the reviewer files and the membership file."""
    output_directory = Path(sys.argv[1])
    rules = [json.loads(line) for line in open('consensus/rules.jsonl', encoding='utf-8')]
    frequency = collections.Counter(word.rstrip('s') for rule in rules for word in set(re.findall(r"[a-z]+", rule['action'].lower())))
    rules.sort(key=lambda rule: (rule['map'] or '', ','.join(rule['agents'][:1]), rule['topic'].lower(), keyword(rule, frequency, len(rules)), rule['action']))
    with open('consensus/sweep_chunks.jsonl', 'w') as members_handle:
        for number in range(0, len(rules), CHUNK):
            chunk = rules[number:number + CHUNK]
            index = number // CHUNK
            lines = ['%s|%s|%s|%s|%s|%s' % (rule['id'], rule['coach'], rule['map'] or '-', rule['topic'], ','.join(rule['agents']) or '-', rule['action'][:220]) for rule in chunk]
            (output_directory / ('sweep_%02d.txt' % index)).write_text('\n'.join(lines) + '\n', encoding='utf-8')
            members_handle.write(json.dumps({'chunk': 'S%02d' % index, 'members': [rule['id'] for rule in chunk]}) + '\n')
    print(len(rules), 'rules in', (len(rules) + CHUNK - 1) // CHUNK, 'chunks')


if __name__ == '__main__':
    main()
