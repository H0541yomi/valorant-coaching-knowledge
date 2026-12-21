# Woohoojin • VALORANT coaching library

**Partial coaching review, 19 December 2026.** [Main channel](https://www.youtube.com/@Woohoojin/videos) · 662 uploads · 320 h 43 min. The separate VOD archive and other channels are outside this inventory. It includes uploads about other games and compilations, so video counts do not measure distinct lessons.

## Start here

- Browse [general play](general.md), [specific maps](map.md) or [209 examples of student assignments](assignments.md).
- For an agent, load [general.jsonl](general.jsonl), [map.jsonl](map.jsonl) and [agent_rules.jsonl](agent_rules.jsonl) (deduplicate by id). Role tags are in [role_rules.jsonl](role_rules.jsonl) with the [review instructions](agent.md). Use [assignments.jsonl](assignments.jsonl) for examples of scope and wording.
- Use [coverage.csv](coverage.csv) to look up a video by ID, its caption bounds, sample count, chapter markers, visual review and source-linked rules. Empty cells denote missing information. Zero rules does not mean the video lacks advice.

The 3420 rules include 2211 general lessons, 577 agent-specific lessons and 632 for Abyss, Ascent, Bind, Breeze, Fracture, Haven, Icebox, Lotus, Pearl, Split and Sunset. 872 rules name an agent and are listed in agent_rules.jsonl, including 295 that are also map rules. 1140 rules fit one or more roles (duelist, dive duelist, flash initiator, recon initiator, initiator, sentinel, smokes) and are listed in role_rules.jsonl. They use passages or screens from 549 uploads. Each source link lands near the relevant discussion. Caption timings and video seek times are approximate. These are paraphrases. Reasons sometimes explain the implication of the play in my own words. VOD checks, exceptions and follow-up tests are editorial guidance. This is historical coaching. No current-patch validation was performed.

## Offline search

From the extracted folder, run `python3 find.py --map Split --query "Ropes Heaven"` or `python3 find.py --topic Smokes --json`. The map filter retains general rules. Search reads only the reviewed rules and needs no network or extra packages.

## Evidence and limits

YouTube limited direct caption requests. The virtual browser recovered more transcripts through YouTube’s transcript panel. No upload was watched end to end for this collection.

| Stage | What was done |
|---|---|
| Inventory | Listed all 662 items returned by the channel’s Videos tab, with IDs, titles and runtimes. |
| Captions | Scanned all 196,915 saved caption segments from 662 uploads totaling 320 h 43 min of listed runtime. The scan groups all nonempty captions by time. It excludes six other-game uploads and two comedy uploads from the coaching candidate search. I read selected passages in context. Tracks may be sparse, omit speech or misidentify names, callouts and speakers. |
| Visual search | Screened 47,864 low-resolution YouTube storyboard samples from 230 uploads for dark student-tracker panels using pixel statistics. This process cannot interpret gameplay. It can miss slides or flag unrelated screens. |
| Visual reading | Inspected a 31-frame contact sheet, selected stills, a Haven Garage diagram, a sampled Lotus Brimstone clip and 55 more student note screens via the browser. Selected map diagrams and gameplay stills are linked via frame_url on 10 rules. Some notes were read using OCR alongside captions. A notes screen linked to a review may cover only some of the advice. |
| Gaps | Every upload transcript has now been read through for coaching content: 549 contributed rules and 113 had no coaching content. 0 are unreviewed. Footage was not watched end to end, and rules from the latest pass rest on captions alone. |


**Player rank.** Each rule has player_rank, rank_source and rank_confidence for the coached player. Ranks come from description chapter lines (high), then thumbnails, titles and caption intros read by model reviewers (medium or low). Low-confidence reads are stored as rank_candidate and player_rank stays unknown. About 32% of rules have a known rank, and coverage.csv marks 198 videos as rank_needed. A later pass read low-resolution storyboard stills (four per video, at 6, 30, 80 and 160 seconds) for on-screen rank overlays and score screens; those reads have source video_graphic. Reads that rest only on a small icon colour stay in rank_candidate.

**Provenance of rules W514 onward.** These 2,907 rules came from a full read of each remaining transcript by parallel model reviewers, using the same rules and format as the earlier ones. They rest on captions only, with no footage check. I re-read a random sample of 8 against the source: most were faithful, and a few were loosely worded or came from co-coached reviews where the speaker is not labeled. Treat them as reviewed leads of lower confidence than the rules checked against screens.

## Research files — keep outside the coaching index

- [notes_index.jsonl](notes_index.jsonl) contains 603 locations. The signals are 88 chapter labels, 445 speech cues, 11 possible tracker layouts and 59 observed note screens. Locations may overlap. A confirmed screen means notes were visible, not that every line was extracted.
- [review_queue.jsonl](review_queue.jsonl) contains 20,661 candidate windows. Thirty-second caption blocks were matched against topical, directive, causal and assignment phrases, with extra context on both sides. Word matches like “split” and “bind” are ambiguous. These windows include jokes, player speech, counterexamples and non-instructional material. They are links for verification, never advice.
- The rules have stable IDs for this release. `scope`, `map` and `topic` guide retrieval. `when`, `action`, `why`, `vod_check` and `exception` describe one conditional decision. `source` identifies the upload, start time and evidence type. `patch_check` flags especially version-sensitive records. A false value does not certify current validity.
- To expand, prioritize unseen note chapters, then the rest of the corresponding videos. Review the full discussion, identify who is speaking and check the frames before and after each play. Save a new rule only if its conditions or action differ. For a repeated rule, add a corroborating source. Preserve contradictions with their different contexts.

The bundle contains original summaries and links. It does not distribute the channel’s video or transcript files.
