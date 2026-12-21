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
| 4. Footage check | Done for every canonical rule flagged `screen_needed` (map and non-map). Map rules (1,003): pass 1 used one 320x180 storyboard still (299 clarified); pass 2 re-read the 704 unclear ones with 640x360 frames from the playing video (336 more clarified). Non-map rules (1,076 canonical): one 640x360 frame each, 416 clarified, 660 unclear. Pass 4 (second chance): the 1,028 rules still unclear got two new 640x360 frames from later in the passage (9 and 16 s after the start for general rules, 16 and 24 s for map rules); 359 more clarified, ids in `coaches/work/footage_late_ids.txt`; 63 rules had no capturable frame (video errors). `frame_basis` says which source each rule used; `screen_status: unclear_after_review` means the frame showed nothing relevant (often a face cam or menu). Non-canonical duplicates inside merged groups were not checked separately. |
| 5. Rank from on-screen graphics | Done for 613 videos (every new-coach video with rules and no known rank, plus 209 Woohoojin videos). 27 reads were medium or high confidence and were applied (`rank_source: video_graphic`); 96 low-confidence icon-colour reads are kept as `rank_candidate`; 350 videos have no coached player (`not_applicable`). Results: `work/ranks_video.json`. |

Checks done: every reviewer output passed the format validator. Quality was spot-checked on about a dozen rules per coach and on 6 random merged groups (mostly right; one group was loose). No larger random sample has been checked. Merge recall is unknown: pass 1 only compared rules sharing many words, pass 2 relied on reviewers scanning topic-sorted lists.

### Open follow-ups

- **Footage limits.** Direct video streams return HTTP 403 without a proof-of-origin token, so yt-dlp/ffmpeg cannot download video. Two sources work without signing in: YouTube's public storyboard stills (320x180, about 1 per 5 s) and frames captured from a real playing page in an automated incognito browser (640x360 canvas grabs, see `coaches/work/browser_frames/`). Do not extract cookies or log in.
- The Woohoojin library has no footage check. About 669 canonical rules are still `unclear_after_review` after the second-chance pass (63 of them never got a frame because the video would not play in the capture browser; retry those later when YouTube stops erroring). A third frame or a frame at the coach's "here" moment could rescue a few more, but returns are diminishing.
- Many CHARLATAN "gameplay with notes" videos show the notes only on screen, not in the captions. Those rules are missing and the notes could be read from stills.
- Rank reads from small overlay icons are low confidence. Dopai's inventory ranks (rank_subject `unverified`) are often leaderboard placements, not tiers.
- Per-bucket markdown views (general, each map, each agent, each role, with coach disagreements flagged) are generated into `consensus/views/` by `python3 consensus/views.py`; re-run it after `consensus/build.py`. The Woohoojin library keeps its own views in `coaching/`.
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

## Browser frame capture (step 4, pass 2)

`coaches/work/browser_frames/receiver.py JOBS.json OUTPUT_DIRECTORY` runs a local receiver on 127.0.0.1:8765 (`JOBS`: `[{"id": video_id, "times": [seconds, ...]}]`). `driver.js` runs inside a YouTube watch page in an automated incognito browser: it waits for playback, skips ads, pauses, seeks to each time, draws the frame to a 640x360 canvas and POSTs it to the receiver, then asks for the next video and navigates to it. Pages enforce Trusted Types, so create a pass-through `default` policy before `eval`ing the fetched driver: `trustedTypes.createPolicy('default',{createScript:s=>s})`. Each evaluate call of `driver.js` handles one video and may time out at 15 s; wait and call again. `loop_driver.js` (served at `/loop.js`) instead navigates inside the page with YouTube's own `yt-navigate` event, so one evaluate call starts a loop that captures every job without reloads (about 1 frame per second; after a few hundred loads YouTube may answer "Something went wrong", so cool off, restart the receiver on the missing videos and reload the tab). `coaches/work/second_frame_sheets.py` builds the 4-rules-per-sheet contact sheets (two frames per rule) used by the second-chance review. Frames land in OUTPUT_DIRECTORY as `VIDEOID_SECONDS.jpg`. Reviewers then read 2x3 contact sheets of them with the same `rule_id|status|what_frame_shows|improved_vod_check` format; ids clarified this way are listed in `coaches/work/footage_hd_ids.txt`.
