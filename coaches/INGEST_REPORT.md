# Ingest contract for VALORANT coaching

Based on the [Woohoojin library](../coaching/README.md), [agent instructions](../coaching/agent.md), [coverage](../coaching/coverage.csv) and the JSONL records in this workspace. Each JSONL line is one object. Count unique rule IDs across views. Keep discovery data out of a VOD coach's retrieval set.

## What a coaching agent can load

| File under coaching/ | Rows | Selection and overlap |
|---|---:|---|
| general.jsonl | 2,211 | Cross-map decisions with scope `general`. |
| map.jsonl | 632 | Decisions with scope `map` tied to a named map. Match the exact map. |
| agent_rules.jsonl | 872 | All 577 `agent` decisions and 295 copies from the map file. Require the named agent in the relevant player or opponent role. |
| role_rules.jsonl | 1,140 | A filtered view of 226 general, 337 map and 577 agent records. Match the subject's role and preserve the original conditions. |

The first three files contain 3,420 distinct rules. Role is a tag, never a fourth scope. The role vocabulary is `duelist`, `dive_duelist`, `flash_initiator`, `recon_initiator`, `initiator`, `sentinel` and `smokes`. The Markdown versions are reading copies.

### Common rule schema

- `id` is stable within this release. `scope` is general, map or agent. `map` is the specific map or null. `topic` is a retrieval category. `agents` and `roles` are arrays, sometimes empty.
- `when` specifies the trigger. `action` describes one response. `why` explains its mechanism. `vod_check` says what to observe. `exception` records a condition that changes the recommendation.
- `source` holds `video_id`, `title`, approximate `seconds`, timestamped `url` and `evidence`. Optional `frame_url` and `frame_context` identify a particular visual. Optional `notes_screen_url` and `notes_screen_scope` can refer to the same review without confirming that tip.
- `status` is `reviewed_paraphrase`. `patch_check` flags sensitive advice. False gives no guarantee of current validity.
- `player_rank` can be unknown. `rank_source` records title, description, thumbnail, caption_intro or none. `rank_confidence` is high, medium, low or null. `rank_candidate` preserves a tentative label. These fields describe the student, not rule quality.

### Evidence attached to a rule

| source.evidence | What was used |
|---|---|
| caption_passage | Spoken discussion reconstructed from captions. No visual confirmation implied. |
| caption_and_diagram | Caption context paired with a map diagram. |
| student_tracker_frame | A still showing written student notes. |
| student_tracker_clip | A sampled clip showing the student tracker. |
| reused_student_notes_frame | Notes visible in reused footage. Check the original context before treating this as independent support. |

These labels describe the source material. None certifies the whole upload, the speaker or the current patch.

## Other files and review boundaries

- **assignments.jsonl** has 209 individualized examples. `context`, ordered `changes`, `related_rule_ids` and editorial `proposed_follow_up` describe the student's plan. `video_id`, `seconds`, `source_url` and nullable `notes_screen_url` locate it. `evidence` means speech for `captions`, visible notes for `screen`, or both for `captions_and_screen`. Adapt the format to the player. Do not generalize their assignment.
- **coverage.csv** has one row per upload, with `video_id`, `title`, `url`, `duration_s`, `upload_date`, `caption_segments`, `first_caption_s`, `last_caption_s`, `storyboard_samples`, `notes_chapters_s`, `candidate_windows`, `reviewed_rules` (IDs), `review_status`, `visual_inspection`, `relevance`, `player_rank` and a boolean `rank_needed` for follow-up. Empty cells indicate missing data. Zero rules alone establishes nothing about the content.
- **notes_index.jsonl** contains 603 potentially overlapping locations with `video_id`, `seconds`, `url`, `signal` and `confirmed`. A `chapter` is a chapter label, `spoken_cue` a phrase match, `tracker_layout_only` a possible screen layout and `notes_seen` a confirmed screen. Confirmation establishes visibility only.
- **review_queue.jsonl** contains 20,661 unverified windows. `video_id`, `start_s`, `end_s` and `url` locate a passage. `topic_hints` and `map_word_hits` are arrays. `focus_cue`, `directive_cue` and `reason_cue` are boolean matches. `status` is `unverified_locator`. Ignore this file and the notes index when judging play. The new coaches' candidates serve the same research-only purpose.

## Student rank and confidence

The student’s rank at the time of the discussion sets context. Do not substitute the instructor’s credentials, opponents, a target rank or the outcome of a hypothetical. The legacy sources are as follows.

| rank_source | Evidence |
|---|---|
| `description` | A video description, in particular a chapter naming the student’s tier and sometimes division. The README treats explicit chapter ranks as high confidence. |
| `title` | A student rank in the upload title. |
| `thumbnail` | Visible rank text or a rank icon read from the cover image. |
| `caption_intro` | Student rank mentioned in the opening transcript. Check speaker and transcription. |
| `none` | No cited rank source, including some videos with no individual student. |

Use the recorded confidence for each record. High indicates a clear reading, medium a plausible accepted reading, low a tentative interpretation and null no confidence assessment. Some title, thumbnail and intro records also carry high confidence. A low-confidence rank belongs in `rank_candidate` with `player_rank` set to `unknown`. The legacy values `multiple` and `not_applicable` designate multiple subjects and no coached player respectively. Among 3,420 distinct rules, 985 have an identified rank (about 29%), 1,229 are unknown, 449 are multiple and 757 are not applicable. The ledger flags 209 videos for rank follow-up. In-video rank graphics have yet to be checked. The new inventories defer every unresolved case, including guides, as `unknown`.

## Quality and limits

Paraphrase one decision in original words and link to the precise discussion. Verify the coach, trigger and stated reason in context. Keep editorial implications distinct from what the coach actually said. The legacy library sometimes paraphrases an implied reason. Explain a real exception and an observable test, identifying editorial guidance as such. Avoid converting student speech, jokes, counterexamples or ambiguous words such as “split” into advice. Keep unverified leads in the review queue.

At review time, freeze before the player's choice, separate player information from observer knowledge and check utility, numbers, timing, geometry and patch. Grade the decision independently of the result. Report player timestamps separately from coaching links. Count only eligible opportunities and abstain when evidence is missing.

The original inventory covers 662 main-channel Videos uploads. The README reports transcript review across all uploads, with rules from 549 and none from 113. No upload was watched end to end. Only selected earlier visuals were inspected. W514 onward comprises 2,907 caption-only rules from model reviewers with no footage check. The README describes a random spot check of eight, with some loose wording and uncertain attribution. A guest may be speaking in a co-coached review. Garbled or sparse captions can lose callouts, names, timing and speakers. Treat this group with lower confidence. No current-patch validation was done.

## Checklist for adding a coach

- [ ] Confirm the exact channel and tab, preserve channel and video IDs, inventory all uploads and log missing metadata.
- [ ] Record the coached player’s rank with its source and confidence. Queue unknowns for a thumbnail or on-screen check.
- [ ] Save caption segments with times and provenance privately. Record bounds, failures and review status separately.
- [ ] Scan for leads, mark them unverified and exclude them from coaching retrieval.
- [ ] Before promotion, check the surrounding speech, speaker and relevant frames. Preserve uncertainties and patch dependencies.
- [ ] Write an original conditional paraphrase with a coach-supported reason, exception, VOD test and timestamped evidence. Use a unique coach-specific ID.
- [ ] Merge repeat sources, retain contextual disagreements, rebuild overlapping indexes by ID and audit counts and sampled links.
