# Brief: find duplicate VALORANT coaching rules in a sorted list

Context: a knowledge base of coaching rules (for AI agents that coach VODs) has about 9,100 rules from four coaches. Ids start with W (woohoojin), B (bonkar), D (dopai), C (charlatan). An automatic text match already merged rules that share many words. Your job is the semantic pass: find rules in your list that give the SAME advice in different words, especially from different coaches. Do not use the network. Do not edit any file except your output file.

Your input file has one rule per line: `id|coach|map|topic|agents|action`. The list is sorted by map, then agent, then topic, then a keyword, so similar rules usually sit near each other, but check the whole file (scan neighbours and rules with the same agent or keyword).

## Merge only if
- same map (or both general) and compatible agents,
- the same action for the same kind of situation (wording and detail may differ),
- not a general principle versus a narrow special case, not different numbers or opposite advice.
When unsure, do not merge. Aim for precision: a wrong merge hurts more than a missed one. Prefer groups that involve two or more different coaches, but same-coach duplicates are fine.

## Output (append as you go; plain text; no other pipe characters inside fields)
`GROUP|CHUNK|canonical_id|other_ids|note`
- CHUNK is the chunk label given in your task (for example S03). canonical_id: the member with the clearest, most complete wording. other_ids: comma-separated remaining ids. note: one short sentence on what the others add or how they differ, or `identical advice`.
`CONFLICT|CHUNK|ids|note` for rules with contradictory advice in similar situations (comma-separated ids).
A rule may appear in only one GROUP. Use only ids from your file. Groups of 2 to 8 rules.

## Finish
Reply with ONLY: lines read, GROUP lines written, CONFLICT lines written.
