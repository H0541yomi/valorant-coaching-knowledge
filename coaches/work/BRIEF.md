# Brief: extract VALORANT coaching rules from other coaches' full transcripts

Run all commands from the repository root.
Goal: a knowledge base so AI agents can watch player VODs and coach them. You extract coaching rules from YouTube caption transcripts of three coaches: bonkar (NRG head coach, strategy/VOD reviews), Dopai (VOD reviews, guides, mindset), CHARLATAN (Radiant coach: VOD reviews, guides, patch/meta, rank-guessing clips). Your slice is a JSON list of video indexes `n` (zero-based line numbers of coaches/work/videos.jsonl). Every video in your slice is unreviewed. Review EVERY video in your slice fully.

## How to read
- `python3 coaches/work/read.py N` prints header (title, duration, listed rank, description excerpt) plus the transcript tail. Full read: `python3 coaches/work/read.py N:0:99999`; for long videos read in chunks (`N:0:900`, `N:900:1800`, ... about 15 min each). Output is "seconds text" blocks every 5 captions.
- `python3 coaches/work/read.py N:regex` greps with context.
- Read the WHOLE transcript of each video. Skip only repeated sponsor/outro/discord plugs.
- Auto-captions contain errors (names, agent/map names garbled, e.g. "Bonar" = bonkar, "Valerant", "Vander" = Vandal, "Brim stone"). Use judgment; when a callout is unclear, do not guess a position.

## What counts as a rule
Only advice the COACH gives (not the student's/guest speech, not jokes, not a mistake shown on purpose, not clips of pros he does not comment on). Include:
- explicit instructions, the REASON given (or the clear implied one), exceptions stated
- takeaways/homework/focus points read out at the end of a review
- teaching mid-video (pauses a clip and explains why a play was right/wrong)
- map-specific positions/utility/rotations with map name; agent-specific utility advice
- mindset, practice routine, aim/crosshair, economy, comms, VOD-review method advice (VALORANT-relevant)
Be thorough: every distinct coaching idea, typically 4-12 rules per VOD review, often more for dense guide videos. No filler. No duplicates inside a video (cite the best timestamp once).
Do NOT write rules for: pure entertainment, gameplay with no coaching, skin showcases, giveaways, other games, announcements; patch-note or tier-list videos: extract only durable play advice, and put "Patch/meta dependent (video date)" in the Exception field for anything tied to a current patch. If a video has no coaching content, write a NONE line (never fabricate).
Rank-guessing / "guess the rank" videos: extract the coach's tells about what separates ranks (decision-making, utility, crosshair etc.) as rules; the rank tells go in the Situation.

## Output format (append to your output file after each video so work is saved)
One rule per line, 9 pipe-separated fields, NO other pipe characters or newlines inside fields:
`n|seconds|Category|Situation|Action|Reason|VOD check|Exception|Screen`
- n: video index. seconds: integer start of the passage (must be < duration; from transcript timestamps, interpolate inside a block).
- Category: a topic ("Gunfight technique", "Smokes", "Economy and weapons", "Post-plant", "Communication", "Trading", "Crosshair placement", "Utility", "Rotations", "Mini-map", "Practice", "Mindset", "Agent usage", "Aim training", "Lurking", "Attack execution", "Defense setup", ...) = general rule; OR `MapName/Topic` with MapName exactly one of Ascent Bind Breeze Fracture Haven Icebox Lotus Pearl Split Sunset Abyss Corrode Summit (Summit is a new 2026 map; auto-captions may write "summit", "Samet"; e.g. `Bind/Defense`). '/' is ONLY allowed right after a map name. Never "Economy/Weapons". Whenever the rule is about a named map (site, callout, rotation, setup on that map) use the `MapName/Topic` form, even for agent utility on that map.
- Situation: when the advice applies (condition observable in a VOD). Action: what to do, imperative, own words (paraphrase, no long quotes). Reason: why, per the coach. VOD check: what a reviewing agent should look for in footage. Exception: when it does not apply, per the coach; else `None noted.`
- Screen: `no` if the rule is fully understandable from the words; else `yes - <what the coach is pointing at on screen / what footage would clarify>` (use it when the coach says "here", "this angle", "right there", "see his crosshair", callout is unclear, or exact position/line-up depends on visuals).
- Plain clear English, full words, no emojis.
Rank lines (optional, only when stated): if the coach/narration or on-screen text read in transcript states the coached player's rank, add `RANK|n|seconds|rank|who` (e.g. `RANK|12|45|Diamond 2|coached player`). Use `who`=`coached player`, `viewer`, or `target audience` (target audience = the rank the guide says it is for). Do not guess.
No-content video: `NONE|n|short reason`

## Checking
Validate before finishing: `python3 coaches/work/vcheck.py OUTFILE SLICEFILE` (paths given in your task, run from project root). Fix all printed problems (it also reports any video with neither rules nor NONE). Then reply with ONLY: counts (videos reviewed, rules, rank lines, NONE) and any video you could not review fully with reason. No rule text in the reply.
Accuracy over speed. Never invent advice not in the transcript. Do not edit any file except your own output file. Do not use the network or browser.

## Resuming
If your output file already has lines, those videos are DONE: do not redo or duplicate them. Continue with the first video in your slice that has no rule lines and no NONE line, and append only. Validate at the end as usual (the validator checks the whole file).
