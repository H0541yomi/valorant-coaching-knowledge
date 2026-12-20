"""Collect public channel tabs with yt-dlp and preserve successful snapshots."""
import json
from pathlib import Path
import re
import subprocess
import time

CHANNELS = {"bonkar": ["UCqMnR2hKOyWHp-YCiHD4fPA"],
            "dopai": ["UCBjL1GzlTwyaXoqa1Ka6wzQ"],
            "charlatan": ["UC7BbRccnD432c3AADwFq1VQ"]}
DIRECTORY = Path(__file__).resolve().parent / "listings"
BLOCK = re.compile(r"sign in|429|too many requests|rate.limit|confirm you.re not a bot|HTTP Error 403", re.I)


def collect_listings():
    """List each channel's public tabs once and stop on access limits."""
    DIRECTORY.mkdir(exist_ok=True)
    for tab in ("videos", "shorts", "streams"):
        for channels in CHANNELS.values():
            for channel in channels:
                path = DIRECTORY / (channel + "." + tab + ".jsonl")
                if path.exists():
                    continue
                endpoint = "https://www.youtube.com/channel/" + channel + "/" + tab
                result = subprocess.run(["yt-dlp", "--ignore-config", "--no-cache-dir", "--no-update", "--flat-playlist",
                    "--sleep-requests", "0.8", "--extractor-retries", "0", "--retries", "0",
                    "--dump-json", endpoint], text=True, capture_output=True)
                print(tab, channel, len(result.stdout.splitlines()), result.stderr[:600], flush=True)
                if BLOCK.search(result.stderr):
                    raise SystemExit("Access limited")
                if "does not have a" in result.stderr or "does not have an" in result.stderr:
                    path.touch()
                    continue
                if result.returncode or not result.stdout.strip():
                    raise SystemExit("Listing stopped. Inspect the access or playlist error before resuming.")
                for line in result.stdout.splitlines():
                    json.loads(line)
                path.write_text(result.stdout)
                time.sleep(1.5)


if __name__ == "__main__":
    collect_listings()
