"""Audit inventory membership, transcript bounds and candidate references offline."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import runpy

TOOLS = Path(__file__).resolve().parent
BUILD = runpy.run_path(str(TOOLS / "build.py"))


def check_examples():
    """Check rank extraction against explicit student labels and misleading references."""
    examples = [
        ("I coached a Plat 3 Jett", "", "Platinum 3", "title"),
        ("Diamond Valorant VOD Review", "", "Diamond", "title"),
        ("What went wrong?", "We review an Immortal 1 Omen.", "Immortal 1", "description"),
        ("This Radiant has great movement", "", "Radiant", "title"),
        ("Student reached Radiant playing two days a week", "", "Radiant", "title"),
        ("Student wants to reach Radiant", "", "unknown", "none"),
        ("I reviewed a Rank 3 player", "", "Rank 3 leaderboard", "title"),
        ("Radiant Coaching", "Live coaching Ascendant 3 Reyna", "Ascendant 3", "description"),
        ("He would be Immortal if he trained", "", "unknown", "none"),
        ("This player would be Radiant if he practiced", "", "unknown", "none"),
        ("Road to Immortal", "A former Diamond player wants to get back", "unknown", "none"),
        ("Radiant Coach", "I coached a player who used to be Immortal", "unknown", "none"),
        ("The Difference Between Gold and Immortal Players", "", "unknown", "none"),
        ("RANK 1 COACHING", "Join the Radiant coaching program", "unknown", "none"),
        ("Immortal VOD Review", "We're analyzing my gameplay", "unknown", "none"),
    ]
    for title, description, rank, source in examples:
        assert BUILD["PLAYER_RANK"](title, description) == (rank, source), title


def check_folder(coach, supplemental):
    """Compare one folder to its channel listings and recompute every cue window."""
    folder = TOOLS.parent / coach
    tabs = ["videos"]
    if supplemental:
        folder = folder / "supplemental"
        tabs = ["shorts","streams"]
    expected = set()
    for channel in BUILD["CHANNELS"][coach]:
        for tab in tabs:
            listing = TOOLS / "listings" / (channel + "." + tab + ".jsonl")
            entries = [json.loads(line) for line in listing.read_text().splitlines()]
            if entries:
                assert len(entries) == entries[0]["playlist_count"]
            expected.update(entry["id"] for entry in entries)
    inventory = [json.loads(line) for line in (folder / "inventory.jsonl").read_text().splitlines()]
    with (folder / "coverage.csv").open(newline="") as stream:
        coverage = list(csv.DictReader(stream))
    assert len(expected) == len(inventory) == len(coverage)
    assert expected == {record["video_id"] for record in inventory}
    reconstructed = list(BUILD["load_inventory"](BUILD["CHANNELS"][coach],tabs))
    for record in reconstructed:
        if (folder / "captions" / (record["video_id"] + ".json")).exists():
            record["english_captions"] = True
    assert inventory == reconstructed
    deferred = [json.loads(line) for line in (folder / "rank_needed.jsonl").read_text().splitlines()]
    assert deferred == [dict(record, next_check="thumbnail_or_on_screen_graphic")
                        for record in inventory if record["player_rank"] == "unknown"]
    assert {path.stem for path in (folder / "captions").glob("*.json")} <= expected
    counts = Counter()
    flags = []
    with (folder / "candidates.jsonl").open() as candidates:
        for record, row in zip(inventory,coverage,strict=True):
            video_id = record["video_id"]
            assert row["video_id"] == video_id and row["review_status"] == "not_reviewed"
            assert row["channel_id"] == record["channel_id"] and row["channel_id"] in BUILD["CHANNELS"][coach]
            assert row["player_rank"] == record["player_rank"] and row["rank_source"] == record["rank_source"]
            assert row["rank_source"] in ("title","description","none")
            assert (row["rank_source"] == "none") == (row["player_rank"] == "unknown")
            assert row["relevance"] == record["relevance"] and row["url"].endswith("watch?v="+video_id)
            assert record["english_captions"] in (True,False,None)
            assert not record["upload_date"] or re.fullmatch(r"\d{4}-\d{2}-\d{2}",record["upload_date"])
            segments = BUILD["read_segments"](folder / "captions" / (video_id + ".json"))
            assert len(segments) == int(row["caption_segments"])
            assert (row["caption_status"] == "collected") == bool(segments)
            counts[row["caption_status"]] += 1
            if segments:
                assert float(row["first_caption_s"]) == segments[0]["start"]
                assert float(row["last_caption_s"]) == segments[-1]["start"]
                assert all(set(segment) == {"start","text"} for segment in segments)
                speech = " ".join(segment["text"].lower() for segment in segments)
                common = re.findall(r"\b(?:and|you|to|i|is|the|it|on|in|how|a|be|for|this|that|your)\b",speech)
                if len(common) < len(speech.split()) * 0.06 or record["english_captions"] is not True:
                    flags.append((video_id,"check_language"))
                if record["duration_s"] and (segments[-1]["start"] < record["duration_s"] * 0.8 or segments[-1]["start"] > record["duration_s"]+3):
                    flags.append((video_id,"check_bounds"))
            else:
                assert not row["first_caption_s"] and not row["last_caption_s"]
            windows = list(BUILD["scan"](record,segments))
            assert len(windows) == int(row["candidate_windows"])
            for window in windows:
                stored = json.loads(next(candidates))
                assert stored == window and stored["status"] == "unverified_locator"
                assert stored["start_s"] < stored["end_s"]
                assert stored["url"] == record["url"] + "&t=" + str(stored["start_s"]) + "s"
                counts["locators"] += 1
        assert not candidates.readline()
    print(coach,tabs,len(expected),dict(counts),"ranks",len(inventory)-len(deferred),"unknown",len(deferred),"flags",flags[:20],len(flags))


if __name__ == "__main__":
    check_examples()
    for name in BUILD["CHANNELS"]:
        check_folder(name,False)
        check_folder(name,True)
