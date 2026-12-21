"""Prepares near-duplicate merging across all four coaches.

Purpose: put Woohoojin's rules and the bonkar/Dopai/CHARLATAN rules in one normalized list (agents and roles tagged the same way as work/build.py),
then find candidate duplicate clusters with a small TF-IDF cosine search so reviewers only judge plausible groups.
Run from the repository root: python3 consensus/prepare.py [threshold]
Writes consensus/all_rules.jsonl, consensus/clusters.jsonl (multi-rule clusters) and prints cluster-size counts.
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

AGENT_ALIASES = {'Cipher': 'Cypher', 'Brim': 'Brimstone', 'Kayo': 'KAY/O'}
AGENT_NAMES = ['Astra', 'Breach', 'Brimstone', 'Brim', 'Chamber', 'Clove', 'Cypher', 'Cipher', 'Deadlock', 'Fade', 'Gekko', 'Harbor', 'Iso', 'Jett', 'KAY/O', 'Kayo', 'Killjoy', 'Neon', 'Omen', 'Phoenix', 'Raze', 'Reyna', 'Sage', 'Skye', 'Sova', 'Tejo', 'Veto', 'Viper', 'Vyse', 'Waylay', 'Yoru']
AGENT_PATTERN = re.compile(r'\b(' + '|'.join(map(re.escape, AGENT_NAMES)) + r")(?:'s)?\b")
ROLE_AGENTS = {'duelist': ['Jett', 'Raze', 'Reyna', 'Phoenix', 'Yoru', 'Neon', 'Iso', 'Waylay'], 'dive_duelist': ['Jett', 'Neon', 'Yoru', 'Waylay'], 'flash_initiator': ['Breach', 'Skye', 'KAY/O', 'Gekko'], 'recon_initiator': ['Sova', 'Fade', 'Tejo'], 'initiator': ['Sova', 'Fade', 'Skye', 'KAY/O', 'Breach', 'Gekko', 'Tejo'], 'sentinel': ['Killjoy', 'Cypher', 'Sage', 'Chamber', 'Deadlock', 'Vyse', 'Veto'], 'smokes': ['Omen', 'Brimstone', 'Viper', 'Astra', 'Harbor', 'Clove']}
ROLE_WORDS = {'duelist': r'\bduelists?\b|\bentry (?:frag|player|role)', 'dive_duelist': r'\bdive duelist', 'flash_initiator': r'\bflash initiator|\bpop flash', 'recon_initiator': r'\brecon\b|\bdrone\b|\bdart\b', 'initiator': r'\binitiators?\b', 'sentinel': r'\bsentinels?\b|\banchors?\b', 'smokes': r'\bcontrollers?\b|\bone[- ]way|\bsmoke (?:placement|player|role)|\bdouble smokes?'}
ROLE_WORDS = {key: re.compile(pattern, re.I) for key, pattern in ROLE_WORDS.items()}
STOP = set('the a an and or of to in on at for with is are be it its this that you your they their them as by from when if then so not no do does into up out can will should must may more most than too very each any all one two'.split())


def tag(rule):
    """Add the agents and roles fields to a rule that lacks them, using the same word lists as work/build.py."""
    text = ' '.join([rule['topic'], rule['when'], rule['action']])
    rule['agents'] = sorted({AGENT_ALIASES.get(name, name) for name in AGENT_PATTERN.findall(text)})
    rule['roles'] = [role for role in ROLE_AGENTS if set(rule['agents']) & set(ROLE_AGENTS[role]) or ROLE_WORDS[role].search(text) or (role == 'smokes' and re.search('smoke|controller', rule['topic'], re.I))]
    return rule


def load_all():
    """Load Woohoojin's published rules (deduplicated by id) and the three new coaches' rules into one list with a coach field."""
    rules = {}
    for name in ('general', 'map', 'agent_rules'):
        for line in open('coaching/%s.jsonl' % name, encoding='utf-8'):
            rule = json.loads(line)
            rule['coach'] = 'woohoojin'
            rules[rule['id']] = rule
    for coach in ('bonkar', 'dopai', 'charlatan'):
        for line in open('coaches/%s/rules.jsonl' % coach, encoding='utf-8'):
            rule = tag(json.loads(line))
            rules[rule['id']] = rule
    return list(rules.values())


def tokens(rule):
    """Return unigram and bigram tokens of a rule's action and situation (stop words dropped, light plural stemming)."""
    words = [word.rstrip('s') if len(word) > 4 else word for word in re.findall(r"[a-z0-9']+", (rule['action'] + ' ' + rule['when']).lower()) if word not in STOP]
    return words + [first + '_' + second for first, second in zip(words, words[1:])]


def candidate_pairs(rules, threshold):
    """Return (similarity, i, j) pairs above threshold, comparing only rules on the same map (or both without a map) whose named agents do not conflict."""
    documents = [collections.Counter(tokens(rule)) for rule in rules]
    frequency = collections.Counter(term for document in documents for term in document)
    count = len(rules)
    vectors = []
    for document in documents:
        weights = {term: (1 + math.log(times)) * math.log(count / frequency[term]) for term, times in document.items() if frequency[term] < count * 0.2}
        norm = math.sqrt(sum(value * value for value in weights.values())) or 1
        vectors.append({term: value / norm for term, value in weights.items()})
    index = collections.defaultdict(list)
    for position, vector in enumerate(vectors):
        for term in vector:
            index[term].append(position)
    pairs = []
    for position, vector in enumerate(vectors):
        scores = collections.Counter()
        for term, value in vector.items():
            if len(index[term]) > 400:
                continue
            for other in index[term]:
                if other > position:
                    scores[other] += value * vectors[other][term]
        for other, score in scores.items():
            if score < threshold:
                continue
            first, second = rules[position], rules[other]
            if first.get('map') != second.get('map'):
                continue
            if first['agents'] and second['agents'] and not set(first['agents']) & set(second['agents']):
                continue
            pairs.append((score, position, other))
    return pairs


def main():
    """Normalize all rules, find candidate pairs, union them into clusters of at most 12 rules and write the files."""
    threshold = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
    rules = load_all()
    Path('consensus').mkdir(exist_ok=True)
    with open('consensus/all_rules.jsonl', 'w', encoding='utf-8') as handle:
        for rule in rules:
            handle.write(json.dumps(rule, ensure_ascii=False) + '\n')
    pairs = sorted(candidate_pairs(rules, threshold), reverse=True)
    parent = list(range(len(rules)))
    size = [1] * len(rules)

    def find(item):
        """Return the cluster root of item with path halving."""
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    for score, first, second in pairs:
        root_first, root_second = find(first), find(second)
        if root_first != root_second and size[root_first] + size[root_second] <= 12:
            parent[root_second] = root_first
            size[root_first] += size[root_second]
    clusters = collections.defaultdict(list)
    for position in range(len(rules)):
        clusters[find(position)].append(rules[position]['id'])
    multi = [members for members in clusters.values() if len(members) > 1]
    with open('consensus/clusters.jsonl', 'w', encoding='utf-8') as handle:
        for number, members in enumerate(sorted(multi, key=lambda members: members[0])):
            handle.write(json.dumps({'cluster': number, 'members': members}) + '\n')
    print(len(rules), 'rules,', len(pairs), 'candidate pairs,', len(multi), 'clusters covering', sum(len(members) for members in multi), 'rules; sizes', collections.Counter(len(members) for members in multi).most_common(8))


if __name__ == '__main__':
    main()
