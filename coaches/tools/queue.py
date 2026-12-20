"""List missing panel IDs, alternating channels and retaining the listing order."""
from pathlib import Path
import json
import itertools
import runpy
import sys

TOOLS = Path(__file__).resolve().parent
CHANNELS = runpy.run_path(str(TOOLS / "list_channels.py"))["CHANNELS"]
COACHES = {channel:coach for coach, channels in CHANNELS.items() for channel in channels}


def missing_videos(tab, include_unlisted=False):
    """Interleave each channel's outstanding caption files for one format."""
    groups = []
    for channel, coach in COACHES.items():
        folder = coach if tab == "videos" else coach + "/supplemental"
        listing = TOOLS / "listings" / (channel + "." + tab + ".jsonl")
        group = []
        for line in listing.read_text().splitlines():
            entry = json.loads(line)
            if entry["playlist_channel_id"] != channel:
                raise ValueError("Unexpected playlist channel")
            video_id = entry["id"]
            metadata = TOOLS / "cache" / (video_id + ".json")
            if not include_unlisted and metadata.exists() and json.loads(metadata.read_text()).get("english_captions") is False:
                continue
            if not (TOOLS.parent / folder / "captions" / (video_id + ".json")).exists():
                group.append((folder, video_id))
        groups.append(group)
    return [entry for entries in itertools.zip_longest(*groups) for entry in entries if entry]


if __name__ == "__main__":
    print(json.dumps(missing_videos(sys.argv[1] if len(sys.argv)>1 else "videos")))
