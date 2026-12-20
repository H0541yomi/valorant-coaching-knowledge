# Additional VALORANT coach research

See the [ingest contract](INGEST_REPORT.md) for how evidence is handled in the original library. This research set covers 720 uploads on three YouTube Videos tabs. This folder started as ingest only (inventories and captions). Rule extraction has since run for bonkar, Dopai and about half of the CHARLATAN uploads: see each coach's rules.jsonl, the review_status column in coverage.csv, and ../AGENTS.md for status and how to continue. Coverage ledgers marked reviewed or reviewed_no_coaching were read in full; not_reviewed rows still wait.

| Coach | Channel | Videos | Coverage | Follow-up |
|---|---|---:|---|---|
| [bonkar](bonkar/README.md) | [Videos](https://www.youtube.com/channel/UCqMnR2hKOyWHp-YCiHD4fPA/videos) | 26 | [Ledger](bonkar/coverage.csv) | [Rank queue](bonkar/rank_needed.jsonl) |
| [Dopai](dopai/README.md) | [Videos](https://www.youtube.com/channel/UCBjL1GzlTwyaXoqa1Ka6wzQ/videos) | 274 | [Ledger](dopai/coverage.csv) | [Rank queue](dopai/rank_needed.jsonl) |
| [CHARLATAN](charlatan/README.md) | [Radiant Coach main Videos](https://www.youtube.com/channel/UC7BbRccnD432c3AADwFq1VQ/videos) | 420 | [Ledger](charlatan/coverage.csv) | [Rank queue](charlatan/rank_needed.jsonl) |

Each inventory and coverage file has one row per video. A listed English track can still be unavailable. Local caption files contain time and text pairs. Candidates are unverified links for later inspection. Keep the research folder local and outside any advice index. The original public metadata snapshots include description excerpts up to 450 characters. A separate supplemental directory in each folder preserves previously listed Shorts and streams from the same channel. Their metadata and caption coverage is incomplete and they are excluded from these totals.

## Rebuild and verify offline

Run from the project root. Python works in isolated mode from a different directory. The checker compares channel membership against saved yt-dlp snapshots, validates the exact set of unknown ranks, checks caption order and bounds, and recomputes every locator. Language and timing warnings are heuristics. They cannot establish completeness, speaker identity or accuracy.

```sh
project="$PWD"
cd /tmp
python3 -I "$project/coaches/tools/build.py"
python3 -I "$project/coaches/tools/check.py"
```

The collection tools use an allowlist of the three channel IDs. The listing script reuses existing snapshots. The metadata collector skips cached files. The direct subtitle collector skips saved tracks and uploads without a listed English track. It stops on access limits, backs off on transient failures and rebuilds the ledgers on exit. No commands run on a schedule.

## Resume missing captions

YouTube returned HTTP 429 to the first direct subtitle request. Only after that restriction clears, run this from the project root. This command rechecks every missing video, including earlier negative English track listings. Omit `--include-unlisted` to skip those negative listings. Add `--limit 1` to try a single missing track.

```sh
project="$PWD"; cd /tmp && python3 -I "$project/coaches/tools/resume.py" --tab videos --include-unlisted
```

For the authorized transcript-panel fallback in a T3 functions.exec session at the project root, run the following. It uses one temporary incognito tab, stops on an access challenge or three consecutive failures and closes its tab. Run the offline rebuild and verification afterward. Do not resume a blocked method until access returns.

```js
const source = await tools.exec_command({cmd:"cat coaches/tools/preview_batch.js"})
const collect = eval("(" + source.output + ")")
text(await collect(720, "videos"))
```

The scripts use neither sign-in nor extracted cookies. Missing metadata, inaccessible panels and absent English tracks remain explicit in the coverage ledgers. Unknown ranks are deferred for a later thumbnail or in-video graphic check. The rank queue includes non-coaching uploads so no records are lost.
