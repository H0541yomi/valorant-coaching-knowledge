"""Rebuild the local research inventory and scan cached captions without reviewing advice."""
import collections
import csv
import io
import json
import math
from pathlib import Path
import re
import runpy

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CHANNELS = runpy.run_path(str(TOOLS / "list_channels.py"))["CHANNELS"]
PLAYER_RANK = runpy.run_path(str(TOOLS / "ranks.py"))["player_rank"]
NAMES = {"bonkar":"bonkar", "dopai":"Dopai", "charlatan":"CHARLATAN"}
CUES = {
    "directive": r"\b(?:you (?:really |always |never )?(?:should(?:n't)?|need to|have to|want to|don't want to)|make sure|instead of|stop (?:doing|taking|playing|peeking|swinging)|don't (?:peek|fight|swing|push|hold|use|rotate|play)|try (?:to|not to))\b",
    "causal": r"\b(?:because|so that|the reason|that's why|which means|otherwise|in order to|as a result)\b",
    "focus_point": r"\b(?:focus (?:on|point|points)|main (?:issue|problem|takeaway)|biggest (?:mistake|issue|problem)|work on|key takeaway|priority|number one (?:thing|issue))\b",
    "homework": r"\b(?:homework|assignment|practice (?:this|that|these|in)|next (?:few |five |ten |[0-9]+ )?(?:games|matches|sessions)|your goal|training routine|drill|write (?:this|that|it) down)\b"
}
PATTERNS = {name: re.compile(pattern, re.I) for name, pattern in CUES.items()}
COLUMNS = ["video_id", "title", "channel_id", "tab", "url", "upload_date", "duration_s",
           "view_count", "english_captions", "caption_status", "caption_source", "caption_segments",
           "first_caption_s", "last_caption_s", "candidate_windows", "relevance", "player_rank",
           "rank_source", "review_status"]


def save_text(path, content):
    """Replace one generated file only after its new contents are ready."""
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def encode_row(record):
    """Serialize a single JSONL object without escaping non-English titles."""
    return json.dumps(record, ensure_ascii=False) + "\n"


def relevance(title, description):
    """Guess the content type while excluding common promotion and hashtag lines."""
    useful = " ".join(re.sub(r"https?://\S+|#\w+","",line) for line in description.splitlines()
                      if not re.search(r"discord|join the dojo|book (?:a|your)|coaching (?:available|link)|apply (?:if|for)|use code|sponsor|raffle|giveaway|random viewers|personalized coaching system|free vod review|schedule a|review.s (?:mon|wed|fri)|coaching resources|coaching website|↳|full vod review\s*[:➜]|radiant coaching programs|if you.re looking to get some coaching|your vod reviewed|win a free|review submissions", line, re.I))
    context = title + " " + useful
    if re.search(r"how (?:many valorant vod reviews|to do vod reviews)|logic behind vod reviews",context,re.I):
        return "likely_instruction"
    if re.search(r"\b(?:5vs5 viewers game|gaming (?:mouse|keyboard)|patch (?:notes|\d)|guess(?:es)? (?:your|the) (?:valorant )?ranks?|funny moments|stream moments|gameplay highlights|highlight clips|montage|unboxing|giveaway)\b",context,re.I):
        return "likely_other"
    if re.search(r"\b(?:review(?:ed|ing)? .{0,45}(?:gameplay|vod|pov)|i watch .{0,70}on |this radiant (?:has|does)|we review |break down (?:the )?gameplay|review .{0,30}player|analy[sz]ing .{0,40}pov|what makes .{1,25} so good|i break down .{0,65}what makes|reviewing \d+ games|vod from )",context,re.I):
        return "likely_vod_review"
    if re.search(r"\b(?:vod ?reviews?|reviewing|i (?:review|reviewed)|review(?:ed)? (?:a|an|my|this|the|some|[0-9]+)|review of|gameplay (?:review|analysis)|vod analysis|pro valorant analysis|backseating|break(?:ing)? down .{0,50}(?:gameplay|vod|games?\b)(?! can be))\b", context, re.I):
        return "likely_vod_review"
    if re.search(r"\b(?:coach(?:ed|ing)? (?:a|an|the|this|him|her|my|session|students?|[1-9])|i coach|my student|one.on.one|live coaching|valorant coaching|radiant coaching|rank 1 coaching|student reached|this immortal player|reverse coaching|hired a (?:valorant )?coach)\b", context, re.I):
        return "likely_coaching"
    if re.search(r"\b(?:montage|highlights?|funny moments|vlog|giveaway|best clips|unboxing|podcast|watch ?party|reacts? to|match mvp|room tour|an interview|premier gameplay|solo to radiant|unranked to radiant|controller to radiant|ranked placement matches|aimbot|my story|year in review|soloQ experience)\b", title, re.I):
        return "likely_other"
    if re.search(r"\b(?:how (?:to|i|you)|tips?|tricks?|guides?|learn|improve|master|mistakes?|tutorial|secrets?|rank up|training|breakdown|explained|analysis|why you|what makes|you need to|types of|stop|win more|play like|routine|i break down|i go over|teach|explain|tier list|things to train|do this (?:instead|to)|try (?:peeking|rotating|this flash)|why your aim|don't fight|holding you back|here's why|play these agents|consistent aim)\b", context, re.I):
        return "likely_instruction"
    return "unclear_or_other"


def scan(record, segments):
    """Mark 30-second blocks with instructional cues and brief surrounding context."""
    blocks = collections.defaultdict(list)
    for segment in segments:
        blocks[int(segment["start"] // 30)].append(segment["text"])
    for block, phrases in blocks.items():
        speech = " ".join(phrases).lower().replace("’", "'")
        cues = [name for name, pattern in PATTERNS.items() if pattern.search(speech)]
        if not cues or cues == ["causal"]:
            continue
        start = max(0, block * 30 - 6)
        end = (block + 1) * 30 + 12
        if record["duration_s"]:
            end = min(record["duration_s"], end)
        if end <= start:
            continue
        yield {"video_id": record["video_id"], "start_s": start, "end_s": end,
               "url": record["url"] + "&t=" + str(start) + "s",
               "cue_types": cues, "status": "unverified_locator"}


def read_segments(path):
    """Check a saved transcript for usable text and increasing time before scanning."""
    if not path.exists():
        return []
    rows = json.loads(path.read_text())
    if not isinstance(rows, list) or not rows:
        raise ValueError(path)
    previous = 0
    for row in rows:
        if not math.isfinite(row["start"]) or row["start"] < previous or not row["text"].strip():
            raise ValueError(path)
        previous = row["start"]
    return rows


def load_inventory(channels, tabs):
    """Join tab snapshots to public player metadata while retaining all video IDs."""
    seen = set()
    for channel in channels:
        for tab in tabs:
            listing = TOOLS / "listings" / (channel + "." + tab + ".jsonl")
            for line in listing.read_text().splitlines():
                entry = json.loads(line)
                video_id = entry["id"]
                assert re.fullmatch(r"[\w-]{11}", video_id) and entry["playlist_channel_id"] == channel
                if video_id in seen:
                    continue
                seen.add(video_id)
                metadata = TOOLS / "cache" / (video_id + ".json")
                details = json.loads(metadata.read_text()) if metadata.exists() else {}
                assert details.get("channel_id") in (None,channel)
                title = entry["title"]
                description = details.get("description_intro", "")
                rank, rank_source = PLAYER_RANK(title,description)
                yield {"video_id":video_id, "title":title, "upload_date":details.get("upload_date"),
                       "duration_s":details.get("duration_s") or (int(entry["duration"]) if entry.get("duration") else None),
                       "view_count":details.get("view_count", entry.get("view_count")),
                       "url":"https://www.youtube.com/watch?v=" + video_id, "channel_id":channel,
                       "tab":tab, "english_captions":details.get("english_captions"),
                       "player_rank":rank, "rank_source":rank_source,
                       "relevance":relevance(title + " " + details.get("title", ""), description)}


def summary_counts(counts):
    """Format only observed categories with deterministic ordering."""
    return ", ".join(f"{name} {count:,}" for name, count in sorted(counts.items())) or "none"


def build_group(coach, supplemental=False):
    """Generate inventory, coverage, research locators and method notes for a coach."""
    folder = ROOT / coach
    tabs = ["videos"]
    if supplemental:
        folder = folder / "supplemental"
        tabs = ["shorts", "streams"]
    (folder / "captions").mkdir(parents=True, exist_ok=True)
    failures = {}
    log = TOOLS / "panel.log"
    if log.exists():
        for line in log.read_text().splitlines():
            family, video_id, state = line.split()
            failures[video_id] = state
    inventory = []
    coverage = io.StringIO()
    writer = csv.DictWriter(coverage, fieldnames=COLUMNS)
    writer.writeheader()
    statuses = collections.Counter()
    sources = collections.Counter()
    labels = collections.Counter()
    channels = collections.Counter()
    timing_warnings = []
    absent_panels = []
    total_segments = total_candidates = 0
    temporary = folder / "candidates.jsonl.part"
    with temporary.open("w", encoding="utf-8") as candidates:
        for record in load_inventory(CHANNELS[coach], tabs):
            video_id = record["video_id"]
            segments = read_segments(folder / "captions" / (video_id + ".json"))
            source = ""
            if segments:
                source = "yt-dlp" if (TOOLS / "cache" / (video_id + ".direct")).exists() else "transcript_panel"
                status = "collected"
                sources[source] += 1
                record["english_captions"] = True
                if record["duration_s"] and segments[-1]["start"] < record["duration_s"] * 0.8:
                    timing_warnings.append(f"[{video_id}]({record['url']}) has {len(segments)} segments with a last start at {segments[-1]['start']}s of {record['duration_s']}s.")
            elif record["english_captions"] is False:
                status = "no_english_track_listed"
            else:
                status = failures.get(video_id, "pending" if record["english_captions"] else "availability_unknown")
                if status == "no_panel":
                    absent_panels.append(f"[{video_id}]({record['url']})")
            count = 0
            for candidate in scan(record,segments):
                candidates.write(encode_row(candidate))
                count += 1
            inventory.append(record)
            total_candidates += count
            total_segments += len(segments)
            statuses[status] += 1
            labels[record["relevance"]] += 1
            channels[(record["channel_id"],record["tab"])] += 1
            writer.writerow(dict(record, caption_status=status, caption_source=source, caption_segments=len(segments),
                                 first_caption_s=segments[0]["start"] if segments else None,
                                 last_caption_s=segments[-1]["start"] if segments else None,
                                 candidate_windows=count, review_status="not_reviewed"))
    temporary.replace(folder / "candidates.jsonl")
    save_text(folder / "inventory.jsonl", "".join(encode_row(record) for record in inventory))
    ranks = collections.Counter(record["rank_source"] for record in inventory)
    outstanding = [record for record in inventory if record["player_rank"]=="unknown"]
    save_text(folder / "rank_needed.jsonl", "".join(encode_row(dict(record,
        next_check="thumbnail_or_on_screen_graphic")) for record in outstanding))
    save_text(folder / "coverage.csv", coverage.getvalue())
    links = "\n".join(f"- [{channel} / {tab}](https://www.youtube.com/channel/{channel}/{tab}) · {count:,}"
                      for (channel,tab),count in channels.items())
    missing = {key:sum(record[key] is None for record in inventory)
               for key in ("upload_date","duration_s","view_count","english_captions")}
    scope = "supplemental Shorts and streams" if supplemental else "Videos tab"
    caveats = []
    if absent_panels:
        caveats.append("Transcript controls did not appear for " + " and ".join(absent_panels) + ". English availability remains unknown.")
    if timing_warnings:
        caveats.extend(timing_warnings)
        caveats.append("An early last start may indicate sparse speech or missing captions. The saved track is retained without assuming full coverage.")
    annotations = " ".join(caveats)
    reference = "The primary Videos inventory is one folder up." if supplemental else "Additional Shorts and archived streams are retained separately in [supplemental](supplemental/README.md)."
    description = f"""# {NAMES[coach]} · {scope}

**Research only.** {len(inventory):,} unique uploads, {statuses['collected']:,} caption files, {len(inventory)-statuses['collected']:,} missing, {total_segments:,} saved segments and {total_candidates:,} unverified windows. No videos reviewed and no rules extracted.

{links}

{reference}

## Coverage

- Caption status — {summary_counts(statuses)}.
- Sources of saved text — {summary_counts(sources)}.
- Missing metadata fields — {summary_counts(missing)}.
- Tentative categories — {summary_counts(labels)}.
- Player ranks — {len(inventory)-len(outstanding):,} identified ({ranks['title']:,} from titles and {ranks['description']:,} from descriptions), {len(outstanding):,} unknown.

{annotations}

Rank detection uses the listed title and the available description (the original cache covers the first 450 characters). Only a rank tied to the student or analyzed player qualifies. A specific division or leaderboard placement takes priority over a broad tier. Generic coaching labels, aspirations, self-reviews, past peaks and rank comparisons alone are insufficient. The parser is conservative and can miss evidence, particularly in truncated descriptions. Unknown cases use `rank_source` of `none` and appear in rank_needed.jsonl for a later thumbnail or on-screen check. Guides and other videos without a student stay in this queue too. No images were checked for rank.

The inventory uses public yt-dlp channel-tab listings from 20 December 2026. Public player metadata supplies dates, views, English track availability and description cues when available. Titles use the tab snapshot. Displayed titles and views can change. Null means unknown. A missing English track on a playable page is recorded separately from an untested upload.

The first direct yt-dlp subtitle request across the project returned HTTP 429. That method stopped. A separate public metadata pass completed the Videos tabs, then stopped on a sign-in or rate-limit response during supplemental stream collection. The fallback reads the visible transcript panel in an incognito preview tab. No account was used or cookies extracted. A no_panel status means the transcript control did not appear within the wait period. Pending means an English track was advertised but its text has not been saved. Other failures refer to the panel or access attempt, not the video's instructional value.

Each line of inventory.jsonl describes one ID. coverage.csv records caption bounds in seconds (last segment start, not end), status and the locator count. All review statuses remain `not_reviewed`. Each captions/VIDEO_ID.json contains a list of start times and text. Keep these working files local. Captions may omit speech, confuse speakers or garble terminology. Timing and completeness are approximate.

The relevance guess uses title and available description phrases, filtering common promotions such as giveaway offers and recurring VOD raffle schedules. Reviews take priority over coaching and guides. Ambiguous and non-instructional uploads remain in the inventory. All saved tracks are scanned regardless of category. candidates.jsonl groups speech by 30-second start blocks and adds six seconds before and twelve after, limited by known runtime. Directive, focus or homework phrases qualify a block. Causal phrases add context. Each `unverified_locator` links to the window and contains no advice. Confirm speaker, context, exceptions and gameplay separately before any use in coaching.
"""
    save_text(folder / "README.md",re.sub(r"\n{3,}", "\n\n", description))
    print(coach,scope,len(inventory),dict(statuses),total_segments,total_candidates,missing,flush=True)


if __name__ == "__main__":
    for name in CHANNELS:
        build_group(name)
        build_group(name, True)
