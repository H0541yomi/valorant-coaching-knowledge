# Brief: judge candidate duplicate VALORANT coaching rules

Context: a knowledge base of coaching rules (for AI agents that coach VODs) has about 9,700 rules from four coaches (woohoojin, bonkar, dopai, charlatan). Rule ids start with W (woohoojin), B (bonkar), D (dopai), C (charlatan). A text search found candidate groups ("clusters") of rules that might say the same thing. You judge each cluster. Do not use the network, and do not edit any file except your own output file.

Your input file lists clusters (generate it from consensus/clusters.jsonl and consensus/all_rules.jsonl). Each rule shows: id | coach | map | topic | agents | rank, then WHEN (situation), ACTION, WHY, EXCEPTION.

## Task
For each cluster, split its rules into groups of TRUE near-duplicates and list every group of 2 or more rules. Rules are near-duplicates only if they give the same advice for the same situation (wording and detail may differ; one may add a reason the other lacks). Do NOT merge rules that:
- are about different maps, agents, or situations, even if the topic words match;
- give different actions, different thresholds or numbers, or opposite advice (record those as CONFLICT instead);
- are a general principle versus a specific application of it.
A rule with no duplicate is left out of your output. When unsure, do not merge. A cluster may give zero, one or several groups.

## Output (one line per group, append as you go, plain text, no other pipe characters inside fields)
`GROUP|cluster|canonical_id|other_ids|note`
- canonical_id: the member with the clearest, most complete wording (keeps its text as is). other_ids: comma-separated remaining member ids of the group.
- note: one short sentence on what the other rules add or how they differ (a different reason, a rank limit, a number), or `identical advice`.
`CONFLICT|cluster|ids|note` when rules give contradictory advice for similar situations (ids comma-separated, note says how they differ and under what condition each might hold).
Use only ids from the cluster. A rule may appear in only one GROUP.

## Finish
Reply with ONLY: clusters read, GROUP lines written, CONFLICT lines written. No rule text.
