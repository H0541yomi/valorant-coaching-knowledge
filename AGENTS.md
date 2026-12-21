# Instructions for agents continuing this project

## Project goal

Build a knowledge base of VALORANT coaching rules so an AI agent can ingest a player's VOD and coach them. Rules come from reputable coach YouTubers. Rules are separated into general, map, agent and role buckets, and carry the coached player's rank when known. Read `README.md` first.

## Current status (20 December 2026)

All five steps of the user's plan have been run once. Open follow-ups are listed at the end of this section.

| Step | Result |
|---|---|
| 1. Extract rules from bonkar, Dopai, CHARLATAN (main channel) | Done. 26 + 264 + 406 videos with captions read in full. 462 + 2,067 + 3,736 rules in `coaches/<coach>/rules.jsonl`. Videos with no coaching speech got a `NONE` line (e.g. raw gameplay clips). |
| 2. Gaps | The 24 uploads without captions are skipped on purpose (user decision). |
| 3. Merge near-duplicates across all four coaches | Done in two passes. 9,685 rules became 7,604 canonical records in `consensus/rules.jsonl`. 357 records are backed by 2 or more coaches. 266 conflict notes in `consensus/conflicts.jsonl`. |
| 4. Footage check | Partly done. Only the 1,003 map-specific rules flagged `screen_needed` were checked, each with one low-resolution still. 299 were clarified (`screen_status: clarified`, with `frame_shows`, `vod_check_visual`, `frame_url`). 704 stayed unclear. 1,387 non-map rules flagged `screen_needed` were not checked. |
| 5. Rank from on-screen graphics | Done for 613 videos (every new-coach video with rules and no known rank, plus 209 Woohoojin videos). 27 reads were medium or high confidence and were applied (`rank_source: video_graphic`); 96 low-confidence icon-colour reads are kept as `rank_candidate`; 350 videos have no coached player (`not_applicable`). Results: `work/ranks_video.json`. |

Checks done: every reviewer output passed the format validator. Quality was spot-checked on about a dozen rules per coach and on 6 random merged groups (mostly right; one group was loose). No larger random sample has been checked. Merge recall is unknown: pass 1 only compared rules sharing many words, pass 2 relied on reviewers scanning topic-sorted lists.

### Open follow-ups

- **Footage limits.** Direct video streams now return HTTP 403 without a proof-of-origin token, so the only footage reachable without signing in is YouTube's public storyboard stills (320x180, one about every 5 seconds). A fuller footage review needs another source. Do not extract cookies or log in.
- 1,387 non-map `screen_needed` rules and the Woohoojin library have no footage check. About 700 reviewed map rules stayed unclear.
- Many CHARLATAN "gameplay with notes" videos show the notes only on screen, not in the captions. Those rules are missing and the notes could be read from stills.
- Rank reads from small overlay icons are low confidence. Dopai's inventory ranks (rank_subject `unverified`) are often leaderboard placements, not tiers.
- Agent and role tags exist on `consensus/rules.jsonl` records (same word lists as `work/build.py`) but there are no per-bucket markdown views for the new coaches yet.
- A semantic (embedding) duplicate search would raise merge recall.
- Nothing was checked against the current game patch. Patch and tier-list rules carry `Patch/meta dependent` in the exception field.

## How the rule-extraction pipeline works (new coaches)

Everything is under `coaches/work/`. Run commands from the repository root.

- `videos.jsonl` – one line per video with captions. `n` is the zero-based line number and is the video index used everywhere.
- Captions are not in the repo. Fetch them again with the tools in `coaches/tools/` (see `coaches/README.md`) into `coaches/<coach>/captions/<video_id>.json` (a list of `{"start": seconds, "text": ...}`). `coaches/tools/list_channels.py` rebuilds the channel listings that `coaches/tools/check.py` compares against (they are git-ignored). YouTube returns HTTP 429 on direct subtitle requests after a while. The documented fallback is the transcript panel in a browser. Never extract cookies, never log in, never change any account, never schedule jobs.
- `read.py N` (or `N:start:end`, or `N:regex`) prints a transcript.
- `BRIEF.md` is the exact brief given to each reviewing agent. `slices/slice_NN.json` lists the video indexes of each slice (about 5 hours of video each, one coach per slice). All 40 slices are done.
- Reviewer output is in `out/out_NN.txt` (pipe-separated, 9 fields per rule, plus `RANK|` and `NONE|` lines). `python3 coaches/work/vcheck.py out/out_NN.txt slices/slice_NN.json` must print nothing.
- Merge: `cat coaches/work/out/out_*.txt > coaches/work/rules`, then `python3 coaches/work/build_new.py`. It writes `coaches/<coach>/rules.jsonl`, adds rank fields (from `work/ranks_video.json`, RANK lines and the inventory), adds footage results (`coaches/work/footage.txt`) and updates each `coverage.csv`.
- Spawn one reviewer agent per slice, several in parallel. Each takes about 5 to 7 minutes and 100,000 to 230,000 tokens. Use a mid-size model. Give it only the brief path, the slice file and the output file. Rate limits can hit mid-wave; a reviewer can resume a partly written output file (the brief explains how).

## Merging across coaches (step 3)

Everything is under `consensus/`. Order matters:
1. `python3 consensus/prepare.py 0.15` – normalizes all rules, tags agents and roles, finds candidate clusters by TF-IDF text similarity. Writes `all_rules.jsonl` and `clusters.jsonl`. Reviewers judge the clusters with `BRIEF.md` and write `judged/judged_NN.txt` (GROUP and CONFLICT lines).
2. `python3 consensus/build.py --pass1-only` – applies pass 1.
3. `python3 consensus/sweep.py DIRECTORY` – writes topic-sorted chunks of the canonical rules for a second, semantic pass. Reviewers use `BRIEF_sweep.md` and write `judged/sweep_NN.txt`.
4. `python3 consensus/build.py` – applies both passes, writes `rules.jsonl` (one canonical record with `merged_ids`, `also_said_by`, `coaches`, `agreement`) and `conflicts.jsonl`. Per-coach source files stay untouched.
The verdict files for the current run are in `consensus/judged/`. Re-run steps 1 to 4 whenever the per-coach rules change; cluster numbers and chunk labels depend on the rule list.

## Footage and rank frames (steps 4 and 5)

`coaches/work/frames.py` grabs stills from the public storyboard sprites and tiles them into labeled contact sheets that a reviewer reads with an image viewer. Usage is in its docstring. Briefs used: rank sheets (4 stills per video at 6, 30, 80 and 160 seconds, one `video_id|rank|confidence|where|note` line per video) and footage sheets (6 rules per sheet, one `rule_id|status|what_frame_shows|improved_vod_check` line each; `unclear` is a normal answer).

## Conventions

- Rules are paraphrases in plain English, never long quotes. Never invent advice that is not in the transcript. Keep who-said-it clear (coach versus student).
- Map names: Ascent Bind Breeze Fracture Haven Icebox Lotus Pearl Split Sunset Abyss Corrode Summit. A `/` in a category is allowed only right after a map name.
- Every function and class starts with a purpose statement (a short doc comment saying what it is for and what it does). No abbreviated variable names in committed code (write `context`, `index`, `error`, `options`, and so on). One-off scripts are exempt.
- Do not commit raw captions, downloaded video or frames, cookies, tokens or personal data. Keep the same file layout; add scripts next to the ones they extend.
- Be honest in status notes: say what was checked, what was sampled, and what was not verified.

## Known caveats

- Auto-captions garble agent, map and callout names ("Summit" may appear as "summit", "Brim stone", "Vander" for Vandal). Reviewers were told not to guess unclear callouts.
- Co-coached videos (for example Dopai with another coach) do not label the speaker. Treat those rules with lower confidence.
- Coach ranks (Radiant and similar) are self-reported. bonkar's NRG head-coach role is independently sourced.
