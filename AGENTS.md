# Instructions for agents continuing this project

## Project goal

Build a knowledge base of VALORANT coaching rules so an AI agent can ingest a player's VOD and coach them. Rules come from reputable coach YouTubers. Rules are separated into general, map, agent and role buckets, and carry the coached player's rank when known. Read `README.md` first.

## Current status

See `STATUS` below. Update it every time you finish a step.

Paused on 20 December 2026, by the user's request, after step 1 finished for bonkar and Dopai and about half of CHARLATAN.

| Item | State |
|---|---|
| Woohoojin (662 videos) | Done: 3,420 rules in `coaching/`. 209 videos still need a rank (step 5). |
| bonkar (26) | Step 1 done: 462 rules, 186 flagged `screen_needed`. |
| Dopai (264 with captions, 10 skipped) | Step 1 done: 2,067 rules (57 videos had no coaching speech), 979 flagged `screen_needed`. |
| CHARLATAN main channel (406 with captions, 14 skipped) | Step 1 **half done**: video indexes 290 to 445 reviewed (slices 15 to 26), 2,581 rules. **Slices 27 to 39 (video indexes 446 to 695, 250 videos) are not reviewed yet.** |
| Steps 3, 4, 5 | Not started. |

**Next action:** run slices 27 to 39 exactly like the finished ones (see "How the rule-extraction pipeline works"), put each result in `coaches/work/out/out_NN.txt`, validate it with `vcheck.py`, then `cat coaches/work/out/out_*.txt > coaches/work/rules` and `python3 coaches/work/build_new.py`. Then do steps 3, 4 and 5.

Checks done so far: every reviewer output passed `vcheck.py` (format, timestamps inside the video, every video covered by rules or a NONE line). Quality was spot-checked on about a dozen rules from three slices against their transcripts and looked faithful. A larger random sample has not been checked. Agent and role tags are **not yet** added to the new coaches' rules; reuse the tagging in `work/build.py` (`AGENT_NAMES`, `ROLE_AGENTS`, `ROLE_WORDS`) when merging.

## The steps (user's plan)

1. **Extract rules** from every new-coach transcript (bonkar, Dopai, CHARLATAN main channel). Pipeline below. The 24 uploads without captions are skipped on purpose.
2. Gaps: the 24 caption-less uploads stay skipped. Unknown ranks are handled in step 5.
3. **Merge near-duplicates** across all four coaches (Woohoojin plus the three). Keep one canonical rule per idea. Record which coaches and videos agree (`also_said_by`), and keep contradictions with their different contexts. Suggested method: group by category, shortlist pairs by text similarity, have reviewers confirm or reject each merge. Output to a new folder, e.g. `consensus/`. Do not delete the per-coach source files.
4. **Footage review** for rules with `screen_needed: true` (the coach points at something on screen). Take a frame at `source.seconds` (storyboard thumbnails or a short low-resolution download), look at it, and then tighten the rule's `vod_check` and `when`, or set `screen_needed` to false. Skip rules that stay unclear. Do not watch whole videos.
5. **Rank from on-screen graphics.** For videos with `player_rank: unknown`, check the first minute of the video and any chapter or results graphics for the coached player's rank. Record `rank_source: video_graphic`. Never guess. Woohoojin has 209 videos in `coaching/coverage.csv` with `rank_needed`.

## How the rule-extraction pipeline works (new coaches)

Everything is under `coaches/work/`. Run commands from the repository root.

- `videos.jsonl` – one line per video with captions. `n` is the zero-based line number and is the video index used everywhere.
- Captions are not in the repo. Fetch them again with the tools in `coaches/tools/` (see `coaches/README.md`) into `coaches/<coach>/captions/<video_id>.json` (a list of `{"start": seconds, "text": ...}`). `coaches/tools/list_channels.py` rebuilds the channel listings that `coaches/tools/check.py` compares against (they are git-ignored). YouTube returns HTTP 429 on direct subtitle requests after a while. The documented fallback is the transcript panel in a browser. Never extract cookies, never log in, never change any account, never schedule jobs.
- `read.py N` (or `N:start:end`, or `N:regex`) prints a transcript.
- `BRIEF.md` is the exact brief given to each reviewing agent. `slices/slice_NN.json` lists the video indexes of each slice (about 5 hours of video each, one coach per slice).
- Reviewer output goes to `out/out_NN.txt` in a pipe-separated format (9 fields per rule, plus `RANK|` and `NONE|` lines). `python3 coaches/work/vcheck.py out/out_NN.txt slices/slice_NN.json` must print nothing.
- `merge: cat out/out_*.txt > rules` (order does not matter), then `python3 coaches/work/build_new.py` writes `coaches/<coach>/rules.jsonl`. Before merging, rewrite any category like `Summit attack execution` into `Summit/attack execution` (the map prefix needs a slash; `build_new.py` also does this).
- Spawn one reviewer agent per slice, several in parallel. Each takes about 5 to 7 minutes and about 170,000 to 230,000 tokens. Use a mid-size model. Give it only: the brief path, the slice file and the output file. Rate limits can hit mid-wave; a reviewer can resume a partly written output file (the brief explains how).
- A reviewer that reads only gameplay clips with no coaching speech should write `NONE|n|reason` lines. That is correct, not a failure.

## Conventions

- Rules are paraphrases in plain English, never long quotes. Never invent advice that is not in the transcript. Keep who-said-it clear (coach versus student).
- Map names: Ascent Bind Breeze Fracture Haven Icebox Lotus Pearl Split Sunset Abyss Corrode Summit. A `/` in a category is allowed only right after a map name.
- Every function and class starts with a purpose statement (a short doc comment saying what it is for and what it does). No abbreviated variable names in committed code (write `context`, `index`, `error`, `options`, and so on). One-off scripts are exempt.
- Do not commit raw captions, downloaded video or frames, cookies, tokens or personal data. Keep the same file layout; add scripts next to the ones they extend.
- Be honest in status notes: say what was checked, what was sampled, and what was not verified.

## Known caveats

- Auto-captions garble agent, map and callout names ("Summit" may appear as "summit", "Brim stone", "Vander" for Vandal). Reviewers were told not to guess unclear callouts.
- Co-coached videos (for example Dopai with another coach) do not label the speaker. Treat those rules with lower confidence.
- Patch and tier-list videos are marked `Patch/meta dependent` in the exception field.
- Coach ranks (Radiant and similar) are self-reported. bonkar's NRG head-coach role is independently sourced.
