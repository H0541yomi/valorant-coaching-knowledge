# VALORANT coaching knowledge base

Goal: give AI agents an understanding of correct VALORANT play, so an agent can watch a player's VOD (recorded match) and coach that player.

The knowledge comes from YouTube coaches. Each coach's videos are read and turned into **rules**. A rule says when it applies, what to do, why, what to look for in a VOD, and when it does not apply. Every rule links back to the source video and time.

## What is in the library

| Coach | Videos | Status |
|---|---:|---|
| [Woohoojin](coaching/README.md) | 662 | All transcripts reviewed. 3,420 rules. |
| [bonkar](coaches/bonkar/README.md) (NRG head coach) | 26 | Reviewed. Rules in `coaches/bonkar/rules.jsonl`. |
| [Dopai](coaches/dopai/README.md) | 264 with captions | Reviewed. Rules in `coaches/dopai/rules.jsonl`. |
| [CHARLATAN](coaches/charlatan/README.md) (main channel only) | 406 with captions | **Half reviewed** (156 of 406 videos). See `AGENTS.md` for the remaining slices. |

Rules are sorted into buckets: **general** play, **map**-specific, **agent**-specific, and **role** tags (duelist, dive duelist, flash initiator, recon initiator, initiator, sentinel, smokes). Each rule also records the rank of the coached player when it could be found (description, title, thumbnail or the coach's own words).

## Where to look

- `coaching/` – the finished Woohoojin library. Start at `coaching/README.md`. An agent that coaches VODs should read `coaching/agent.md`.
- `coaches/` – the three other coaches: inventories, rules, coverage ledgers, and the pipeline in `coaches/work/`.
- `work/` – the pipeline that produced the Woohoojin library.
- `AGENTS.md` – **how to continue the work**: what is done, what is next, how each step runs.

## Limits you should know

- Rules come from auto-generated captions plus reviewer judgment. Callouts and names are sometimes garbled. A rule flagged `screen_needed` depends on something shown on screen that the words do not capture.
- Rules are paraphrases written by model reviewers, not quotes. Reasons, VOD checks and exceptions are editorial guidance based on what each coach said.
- Ranks are unknown for many videos. Coach ranks (Radiant and similar) are self-reported.
- This is historical coaching. Nothing was checked against the current game patch.
- Raw transcripts are not in this repository (they belong to their creators). The scripts show how to fetch them again.
