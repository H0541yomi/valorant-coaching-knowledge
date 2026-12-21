# CHARLATAN · Videos tab

**Inventory, captions and extracted rules.** 420 unique uploads, 406 caption files, 14 missing, 48,161 saved segments and 4,742 unverified windows. Rule extraction is done for every upload with captions (14 uploads without captions were skipped): see rules.jsonl. Statuses in coverage.csv are reviewed, reviewed_no_coaching or not_reviewed (no captions).jsonl. Rows still marked not_reviewed in coverage.csv wait for review or have no captions.

- [UC7BbRccnD432c3AADwFq1VQ / videos](https://www.youtube.com/channel/UC7BbRccnD432c3AADwFq1VQ/videos) · 420

Additional Shorts and archived streams are retained separately in [supplemental](supplemental/README.md).

## Coverage

- Caption status — collected 406, no_english_track_listed 12, no_panel 2.
- Sources of saved text — transcript_panel 406.
- Missing metadata fields — duration_s 0, english_captions 2, upload_date 0, view_count 2.
- Tentative categories — likely_coaching 17, likely_instruction 246, likely_other 120, likely_vod_review 12, unclear_or_other 25.
- Player ranks — 15 identified (8 from titles and 7 from descriptions), 405 unknown.

Transcript controls did not appear for [MpJFcmS6LQU](https://www.youtube.com/watch?v=MpJFcmS6LQU) and [u8cFl2SfsxQ](https://www.youtube.com/watch?v=u8cFl2SfsxQ). English availability remains unknown. [7uZnE34g218](https://www.youtube.com/watch?v=7uZnE34g218) has 7 segments with a last start at 91s of 114s. An early last start may indicate sparse speech or missing captions. The saved track is retained without assuming full coverage.

Rank detection uses the listed title and the available description (the original cache covers the first 450 characters). Only a rank tied to the student or analyzed player qualifies. A specific division or leaderboard placement takes priority over a broad tier. Generic coaching labels, aspirations, self-reviews, past peaks and rank comparisons alone are insufficient. The parser is conservative and can miss evidence, particularly in truncated descriptions. Unknown cases use `rank_source` of `none` and appear in rank_needed.jsonl for a later thumbnail or on-screen check. Guides and other videos without a student stay in this queue too. No images were checked for rank.

The inventory uses public yt-dlp channel-tab listings from 20 December 2026. Public player metadata supplies dates, views, English track availability and description cues when available. Titles use the tab snapshot. Displayed titles and views can change. Null means unknown. A missing English track on a playable page is recorded separately from an untested upload.

The first direct yt-dlp subtitle request across the project returned HTTP 429. That method stopped. A separate public metadata pass completed the Videos tabs, then stopped on a sign-in or rate-limit response during supplemental stream collection. The fallback reads the visible transcript panel in an incognito preview tab. No account was used or cookies extracted. A no_panel status means the transcript control did not appear within the wait period. Pending means an English track was advertised but its text has not been saved. Other failures refer to the panel or access attempt, not the video's instructional value.

Each line of inventory.jsonl describes one ID. coverage.csv records caption bounds in seconds (last segment start, not end), status and the locator count.  Each captions/VIDEO_ID.json contains a list of start times and text. Keep these working files local. Captions may omit speech, confuse speakers or garble terminology. Timing and completeness are approximate.

The relevance guess uses title and available description phrases, filtering common promotions such as giveaway offers and recurring VOD raffle schedules. Reviews take priority over coaching and guides. Ambiguous and non-instructional uploads remain in the inventory. All saved tracks are scanned regardless of category. candidates.jsonl groups speech by 30-second start blocks and adds six seconds before and twelve after, limited by known runtime. Directive, focus or homework phrases qualify a block. Causal phrases add context. Each `unverified_locator` links to the window and contains no advice. Confirm speaker, context, exceptions and gameplay separately before any use in coaching.
