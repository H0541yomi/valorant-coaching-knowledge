"""Grabs still frames from YouTube videos and tiles them into labeled contact sheets for visual review.

Purpose: steps 4 and 5 need to look at footage (what a coach points at on screen, and the coached player's rank graphic) without downloading whole videos.
It reads YouTube's public storyboard sprite sheets through yt-dlp (no sign-in, no cookies), crops single frames, and stops when YouTube starts refusing.
Usage: python3 coaches/work/frames.py grab JOBS.json FRAME_DIRECTORY   (JOBS: [{"id": video_id, "times": [seconds, ...]}])
       python3 coaches/work/frames.py sheet SHEETS.json FRAME_DIRECTORY OUTPUT_DIRECTORY   (SHEETS: [{"name": "s001", "tiles": [{"id": video_id, "time": seconds, "label": "text"}]}])
"""
import concurrent.futures
import io
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw

STOP_AFTER_FAILURES = 6
failures = 0


def grab_video(job, frame_directory):
    """Cut every requested frame for one video out of YouTube's public storyboard sprite sheets (320x180, one frame about every 5 seconds); returns the number of new frames.

    Direct video streams now answer 403 without a proof-of-origin token, so the sprite sheets are the only footage reachable without signing in.
    """
    global failures
    if failures >= STOP_AFTER_FAILURES:
        return 0
    missing = [seconds for seconds in job['times'] if not (frame_directory / ('%s_%d.jpg' % (job['id'], seconds))).exists()]
    if not missing:
        return 0
    try:
        info = json.loads(subprocess.check_output(['yt-dlp', '--no-warnings', '-J', '--skip-download', 'https://www.youtube.com/watch?v=' + job['id']], timeout=90, stderr=subprocess.DEVNULL))
        board = next(item for item in info['formats'] if item['format_id'] == 'sb0')
    except Exception:
        failures += 1
        return 0
    per_sheet = board['rows'] * board['columns']
    sheets = {}
    made = 0
    for seconds in missing:
        number = min(int(seconds / board['fragments'][0]['duration']), len(board['fragments']) - 1)
        fragment = board['fragments'][number]
        try:
            if number not in sheets:
                sheets[number] = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(fragment['url'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())).convert('RGB')
        except Exception:
            failures += 1
            continue
        slot = min(int((seconds - number * fragment['duration']) / (fragment['duration'] / per_sheet)), per_sheet - 1)
        left, top = slot % board['columns'] * board['width'], slot // board['columns'] * board['height']
        sheets[number].crop((left, top, left + board['width'], top + board['height'])).save(frame_directory / ('%s_%d.jpg' % (job['id'], seconds)), quality=92)
        made += 1
    failures = 0 if made else failures
    return made


def tile_sheet(sheet, frame_directory, output_directory):
    """Paste a sheet's frames in a grid of up to 3 columns, each with its label drawn on top, and save it as a JPEG."""
    tiles = sheet['tiles']
    columns = 2 if len(tiles) == 4 else min(3, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    image = Image.new('RGB', (columns * 480, rows * 290), 'black')
    for position, tile in enumerate(tiles):
        path = frame_directory / ('%s_%d.jpg' % (tile['id'], tile['time']))
        if path.exists():
            frame = Image.open(path).convert('RGB').resize((480, 270))
            image.paste(frame, (position % columns * 480, position // columns * 290 + 20))
        ImageDraw.Draw(image).text((position % columns * 480 + 4, position // columns * 290 + 4), tile['label'], fill='yellow')
    image.save(output_directory / (sheet['name'] + '.jpg'), quality=88)


def main():
    """Dispatch the grab or sheet command."""
    command = sys.argv[1]
    jobs = json.load(open(sys.argv[2]))
    frame_directory = Path(sys.argv[3])
    frame_directory.mkdir(parents=True, exist_ok=True)
    if command == 'grab':
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            total = sum(pool.map(lambda job: grab_video(job, frame_directory), jobs))
        print('frames made', total, 'consecutive-failure stop' if failures >= STOP_AFTER_FAILURES else 'ok')
    else:
        output_directory = Path(sys.argv[4])
        output_directory.mkdir(parents=True, exist_ok=True)
        for sheet in jobs:
            tile_sheet(sheet, frame_directory, output_directory)
        print('sheets', len(jobs))


if __name__ == '__main__':
    main()
