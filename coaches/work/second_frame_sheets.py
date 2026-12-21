"""Second-chance footage review: builds contact sheets that show, for each rule still unclear after the first frame, two NEW frames from later in the coach's passage.

Usage: python3 coaches/work/second_frame_sheets.py PLAN.json FRAME_DIRECTORY SHEET_DIRECTORY
PLAN.json maps rule id -> [video id, [time1, time2]]. Writes SHEET_DIRECTORY/sheets/sNNN.jpg (4 rules per sheet, one row each: frame A left, frame B right) and sheet_rules.txt (the rule text per sheet).
"""
import json, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RULES_PER_SHEET = 4
TILE_WIDTH, TILE_HEIGHT = 480, 270


def rule_text_by_id(rules_path):
    """Return {rule id: one-line text the reviewer reads next to the frames}."""
    texts = {}
    for line in open(rules_path):
        rule = json.loads(line)
        texts[rule['id']] = '%s [%s] %s | when: %s | action: %s | vod_check: %s | video: %s' % (
            rule['id'], rule.get('map') or 'general', rule['topic'], rule['when'], rule['action'], rule['vod_check'], rule['source'].get('title', ''))
    return texts


def build_sheets(plan_path, frame_directory, sheet_directory, rules_path='consensus/rules.jsonl'):
    """Tile the planned frames into labelled sheets and write the matching rule-text file; returns the sheet count."""
    plan = json.load(open(plan_path))
    texts = rule_text_by_id(rules_path)
    frame_directory, sheet_directory = Path(frame_directory), Path(sheet_directory)
    (sheet_directory / 'sheets').mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(size=26)
    reviewable = []
    for rule_id, (video_id, times) in sorted(plan.items(), key=lambda item: (item[1][0], item[0])):
        paths = [frame_directory / ('%s_%d.jpg' % (video_id, time)) for time in times]
        if any(path.exists() for path in paths):
            reviewable.append((rule_id, paths))
    listing = []
    for sheet_number, start in enumerate(range(0, len(reviewable), RULES_PER_SHEET)):
        group = reviewable[start:start + RULES_PER_SHEET]
        sheet = Image.new('RGB', (2 * TILE_WIDTH, RULES_PER_SHEET * TILE_HEIGHT), 'black')
        draw = ImageDraw.Draw(sheet)
        name = 's%03d' % sheet_number
        listing.append('== ' + name)
        for row, (rule_id, paths) in enumerate(group):
            for column, path in enumerate(paths):
                if path.exists():
                    sheet.paste(Image.open(path).convert('RGB').resize((TILE_WIDTH, TILE_HEIGHT)), (column * TILE_WIDTH, row * TILE_HEIGHT))
                draw.rectangle([column * TILE_WIDTH, row * TILE_HEIGHT, column * TILE_WIDTH + 150, row * TILE_HEIGHT + 34], fill='black')
                draw.text((column * TILE_WIDTH + 6, row * TILE_HEIGHT + 2), '%s %s' % (rule_id, 'AB'[column]), fill='white', font=font)
            listing.append(texts[rule_id])
        sheet.save(sheet_directory / 'sheets' / (name + '.jpg'), quality=88)
    (sheet_directory / 'sheet_rules.txt').write_text('\n'.join(listing) + '\n')
    return sheet_number + 1 if reviewable else 0


if __name__ == '__main__':
    print(build_sheets(*sys.argv[1:4]), 'sheets')
