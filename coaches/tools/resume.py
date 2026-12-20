"""Resume missing English subtitles with serial yt-dlp requests after limits clear."""
import argparse
import json
from pathlib import Path
import re
import runpy
import subprocess
import time

TOOLS = Path(__file__).resolve().parent
QUEUE = runpy.run_path(str(TOOLS / "queue.py"))["missing_videos"]
BUILD = runpy.run_path(str(TOOLS / "build.py"))
BLOCK = re.compile(r"HTTP Error (?:429|403|401)|too many requests|rate.limit|sign.in|not a bot|unusual traffic|login required", re.I)


def normalize(track):
    """Convert JSON3 caption events into plain timed text without formatting events."""
    rows = []
    for event in json.loads(track.read_text())["events"]:
        speech = "".join(part.get("utf8", "") for part in event.get("segs", []))
        speech = " ".join(speech.split())
        if speech and "tStartMs" in event:
            rows.append({"start":event["tStartMs"] / 1000, "text":speech})
    if not rows:
        raise ValueError("No usable subtitle text")
    return rows


def download_one(folder, video_id):
    """Request one English track, stop on limits and atomically save valid segments."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}",video_id):
        raise ValueError("Invalid video ID")
    cache = TOOLS / "cache"
    cache.mkdir(exist_ok=True)
    destination = TOOLS.parent / folder / "captions" / (video_id + ".json")
    destination.parent.mkdir(parents=True,exist_ok=True)
    command = ["yt-dlp","--ignore-config","--no-update","--no-cache-dir","--no-playlist",
               "--sleep-requests","1","--sleep-subtitles","4","--skip-download",
               "--write-auto-subs","--write-subs","--sub-langs","en","--sub-format","json3",
               "--retries","0","--extractor-retries","0","--file-access-retries","0",
               "-o",str(cache / "%(id)s.%(ext)s"),"https://www.youtube.com/watch?v="+video_id]
    result = subprocess.run(command,capture_output=True,text=True,timeout=100)
    if BLOCK.search(result.stderr + result.stdout):
        return "access_limit"
    track = cache / (video_id + ".en.json3")
    if not result.returncode and not track.exists() and re.search(
            r"no subtitles|no requested subtitles|there are no subtitles",result.stderr + result.stdout,re.I):
        return "no_matching_track"
    if result.returncode or not track.exists():
        return "direct_unavailable"
    rows = normalize(track)
    temporary = destination.with_suffix(".part")
    temporary.write_text(json.dumps(rows,ensure_ascii=False))
    BUILD["read_segments"](temporary)
    temporary.replace(destination)
    (cache / (video_id + ".direct")).touch()
    track.unlink()
    return "collected"


def run():
    """Process only absent files, back off on failures and refresh all derived files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tab",choices=["videos","shorts","streams"],default="videos")
    parser.add_argument("--limit",type=int)
    parser.add_argument("--include-unlisted",action="store_true",
                        help="Also recheck videos whose earlier metadata listed no English track.")
    arguments = parser.parse_args()
    failed = 0
    try:
        for folder, video_id in QUEUE(arguments.tab,arguments.include_unlisted)[:arguments.limit]:
            try:
                status = download_one(folder,video_id)
            except (ValueError,OSError,subprocess.TimeoutExpired,KeyError) as failure:
                status = "direct_" + type(failure).__name__
            print(folder,video_id,status,flush=True)
            with (TOOLS / "direct.log").open("a") as log:
                print(folder,video_id,status,file=log)
            if status == "access_limit":
                print("Stopped on a request limit or sign-in prompt.",flush=True)
                break
            failed = failed + 1 if status not in ("collected","no_matching_track") else 0
            if failed >= 3:
                break
            time.sleep(15 * failed if failed else 2)
    finally:
        for coach in BUILD["CHANNELS"]:
            BUILD["build_group"](coach,arguments.tab!="videos")


if __name__ == "__main__":
    run()
