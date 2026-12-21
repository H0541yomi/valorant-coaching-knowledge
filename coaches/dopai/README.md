# Dopai · Videos tab

**Inventory, captions and extracted rules.** 274 unique uploads, 264 caption files, 10 missing, 27,745 saved segments and 1,671 unverified windows. Rule extraction done for every upload with captions (10 uploads without captions were skipped): see rules.jsonl. Statuses in coverage.csv are reviewed, reviewed_no_coaching or not_reviewed (no captions).

- [UCBjL1GzlTwyaXoqa1Ka6wzQ / videos](https://www.youtube.com/channel/UCBjL1GzlTwyaXoqa1Ka6wzQ/videos) · 274

Additional Shorts and archived streams are retained separately in [supplemental](supplemental/README.md).

## Coverage

- Caption status — collected 264, no_english_track_listed 10.
- Sources of saved text — transcript_panel 264.
- Missing metadata fields — duration_s 0, english_captions 0, upload_date 0, view_count 0.
- Tentative categories — likely_coaching 22, likely_instruction 94, likely_other 35, likely_vod_review 44, unclear_or_other 79.
- Player ranks — 17 identified (11 from titles and 6 from descriptions), 257 unknown.

Rank detection uses the listed title and the available description (the original cache covers the first 450 characters). Only a rank tied to the student or analyzed player qualifies. A specific division or leaderboard placement takes priority over a broad tier. Generic coaching labels, aspirations, self-reviews, past peaks and rank comparisons alone are insufficient. The parser is conservative and can miss evidence, particularly in truncated descriptions. Unknown cases use `rank_source` of `none` and appear in rank_needed.jsonl for a later thumbnail or on-screen check. Guides and other videos without a student stay in this queue too. No images were checked for rank.

The inventory uses public yt-dlp channel-tab listings from 20 December 2026. Public player metadata supplies dates, views, English track availability and description cues when available. Titles use the tab snapshot. Displayed titles and views can change. Null means unknown. A missing English track on a playable page is recorded separately from an untested upload.

The first direct yt-dlp subtitle request across the project returned HTTP 429. That method stopped. A separate public metadata pass completed the Videos tabs, then stopped on a sign-in or rate-limit response during supplemental stream collection. The fallback reads the visible transcript panel in an incognito preview tab. No account was used or cookies extracted. A no_panel status means the transcript control did not appear within the wait period. Pending means an English track was advertised but its text has not been saved. Other failures refer to the panel or access attempt, not the video's instructional value.

Each line of inventory.jsonl describes one ID. coverage.csv records caption bounds in seconds (last segment start, not end), status and the locator count.  Each captions/VIDEO_ID.json contains a list of start times and text. Keep these working files local. Captions may omit speech, confuse speakers or garble terminology. Timing and completeness are approximate.

The relevance guess uses title and available description phrases, filtering common promotions such as giveaway offers and recurring VOD raffle schedules. Reviews take priority over coaching and guides. Ambiguous and non-instructional uploads remain in the inventory. All saved tracks are scanned regardless of category. candidates.jsonl groups speech by 30-second start blocks and adds six seconds before and twelve after, limited by known runtime. Directive, focus or homework phrases qualify a block. Causal phrases add context. Each `unverified_locator` links to the window and contains no advice. Confirm speaker, context, exceptions and gameplay separately before any use in coaching.
