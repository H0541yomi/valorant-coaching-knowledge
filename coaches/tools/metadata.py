"""Read public watch-page metadata without downloading media, cookies or subtitles."""
import json
from pathlib import Path
import re
import runpy
import time
import urllib.error
import urllib.request

TOOLS = Path(__file__).resolve().parent
CACHE = TOOLS / "cache"
CHANNELS = runpy.run_path(str(TOOLS / "list_channels.py"))["CHANNELS"]
BLOCKED = re.compile("sign in|confirm you.re not a bot|too many requests|unusual traffic|rate limit|LOGIN_REQUIRED", re.I)


def watch_details(video_id):
    """Check a public player response for metadata and native English tracks."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid ID")
    with urllib.request.urlopen("https://www.youtube.com/watch?v=" + video_id, timeout=18) as response:
        page = response.read().decode("utf-8")
    marker = "var ytInitialPlayerResponse = "
    if marker not in page:
        if BLOCKED.search(page[:3000]):
            raise PermissionError("Blocked page")
        raise ValueError("No public player metadata")
    player = json.JSONDecoder().raw_decode(page.split(marker, 1)[1])[0]
    playback = player.get("playabilityStatus", {})
    if BLOCKED.search(str(playback.get("status")) + " " + str(playback.get("reason"))):
        raise PermissionError("Sign-in or request limit")
    details = player.get("videoDetails", {})
    if details.get("videoId") != video_id:
        raise ValueError("Missing or mismatched player")
    metadata = player.get("microformat", {}).get("playerMicroformatRenderer", {})
    tracks = player.get("captions", {}).get("playerCaptionsTracklistRenderer", {}).get("captionTracks", [])
    english = [track for track in tracks if track["languageCode"].split("-")[0] == "en"]
    return {"upload_date": (metadata.get("uploadDate") or metadata.get("publishDate") or "")[:10] or None,
            "view_count": int(details["viewCount"]) if details.get("viewCount") else None,
            "duration_s": int(details["lengthSeconds"]) if details.get("lengthSeconds") else None,
            "english_captions": bool(english) if playback.get("status") == "OK" or english else None,
            "description_intro": details.get("shortDescription", ""),
            "channel_id": details.get("channelId"), "title": details["title"]}


def collect_metadata():
    """Fill missing watch metadata serially with pauses and stop on access restrictions."""
    CACHE.mkdir(exist_ok=True)
    completed = 0
    for tab in ("videos", "streams", "shorts"):
        for channel in (channels[0] for channels in CHANNELS.values()):
            listing = TOOLS / "listings" / (channel + "." + tab + ".jsonl")
            for line in listing.read_text().splitlines():
                video_id = json.loads(line)["id"]
                path = CACHE / (video_id + ".json")
                if path.exists():
                    continue
                time.sleep(0.55)
                try:
                    details = watch_details(video_id)
                    path.with_suffix(".part").write_text(json.dumps(details, ensure_ascii=False))
                    path.with_suffix(".part").replace(path)
                    completed += 1
                    if completed % 25 == 0:
                        print(completed, tab, video_id, flush=True)
                except (urllib.error.HTTPError, PermissionError) as failure:
                    print(video_id, str(failure), flush=True)
                    if isinstance(failure, PermissionError) or failure.code in (403, 429, 401):
                        return
                    time.sleep(8)
                except (OSError, ValueError, KeyError) as failure:
                    print(video_id, str(failure)[:100], flush=True)
                    time.sleep(5)


if __name__ == "__main__":
    collect_metadata()
