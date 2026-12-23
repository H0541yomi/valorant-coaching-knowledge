# VALORANT coaching knowledge base

Goal: give AI agents an understanding of correct VALORANT play, so an agent can watch a player's VOD (recorded match) and coach that player.

The knowledge comes from YouTube coaches. Each coach's videos are read and turned into **rules**. A rule says when it applies, what to do, why, what to look for in a VOD, and when it does not apply. Every rule links back to the source video and time.

## What is in the library

| Coach | Videos | Status |
|---|---:|---|
| [Woohoojin](coaching/README.md) | 662 | All transcripts reviewed. 3,420 rules. |
| [bonkar](coaches/bonkar/README.md) (NRG head coach) | 26 | Reviewed: 462 rules in `coaches/bonkar/rules.jsonl`. |
| [Dopai](coaches/dopai/README.md) | 264 with captions | Reviewed: 2,067 rules in `coaches/dopai/rules.jsonl`. |
| [CHARLATAN](coaches/charlatan/README.md) (main channel only) | 406 with captions | Reviewed: 3,736 rules in `coaches/charlatan/rules.jsonl`. |

Rules are sorted into buckets: **general** play, **map**-specific, **agent**-specific, and **role** tags (duelist, dive duelist, flash initiator, recon initiator, initiator, sentinel, smokes). Each rule also records the rank of the coached player when it could be found (description, title, thumbnail or the coach's own words).

`consensus/rules.jsonl` merges near-duplicate rules across all four coaches (9,685 rules became 7,604 records, with which coaches agree and where they conflict). Start there if you want one list.

## Where to look

- `coaching/` – the finished Woohoojin library. Start at `coaching/README.md`. An agent that coaches VODs should read `coaching/agent.md`.
- `coaches/` – the three other coaches: inventories, rules, coverage ledgers, and the pipeline in `coaches/work/`.
- `work/` – the pipeline that produced the Woohoojin library.
- `consensus/` – the merged library across coaches and the merge pipeline.
- `AGENTS.md` – **how to continue the work**: what is done, what is open, how each step runs.

## Limits you should know

- Rules come from auto-generated captions plus reviewer judgment. Callouts and names are sometimes garbled. A rule flagged `screen_needed` depends on something shown on screen that the words do not capture.
- Rules are paraphrases written by model reviewers, not quotes. Reasons, VOD checks and exceptions are editorial guidance based on what each coach said.
- Ranks are unknown for many videos. Coach ranks (Radiant and similar) are self-reported.
- This is historical coaching. Nothing was checked against the current game patch.
- Raw transcripts are included for reference: `work/subs/` (Woohoojin) and `coaches/<coach>/captions/` (the other three). They are auto-generated YouTube captions and belong to their creators. `woohoojin-coaching.zip` is a packaged copy of the Woohoojin library.

**Quick start for a coaching agent:** open [consensus/views/README.md](consensus/views/README.md) and load the file for the VOD's map, the player's agent and role, plus `general.md`. Each rule gives when, action, why, a VOD check and a source link; rules marked ⚠ have coaches who disagree.
