"""Throwaway reader for new-coach transcripts: prints a header plus 'seconds text' blocks for video index N (or N:start:end, N:regex)."""
import json, re, sys
from pathlib import Path
v = [json.loads(line) for line in open('coaches/work/videos.jsonl')]

def read(n):
    path = Path('coaches/%s/captions/%s.json' % (v[n]['coach'], v[n]['id']))
    return [(round(x['start']), x['text'].replace('\n', ' ')) for x in json.loads(path.read_text())] if path.exists() else []

def intro(n):
    path = Path('coaches/tools/cache/%s.json' % v[n]['id'])
    return json.loads(path.read_text()).get('description_intro', '')[:450].replace('\n', ' ') if path.exists() else ''

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        a = arg.split(':'); n = int(a[0]); t = read(n)
        print('VIDEO', n, v[n]['coach'], '|', v[n]['title'], '| duration', v[n]['duration'], '| captions', len(t), '| listed rank:', v[n]['player_rank'])
        print('DESCRIPTION:', intro(n))
        if not t: continue
        if len(a) == 2 and not a[1].isdigit():
            for j, (s, b) in enumerate(t):
                if re.search(a[1], b, re.I): print(s, ' '.join(z for _, z in t[max(j-2, 0):j+4]))
        else:
            lo = int(a[1]) if len(a) > 1 else 0; hi = int(a[2]) if len(a) > 2 else 99999
            print(' '.join((str(s) + ' ' if j % 5 == 0 else '') + b for j, (s, b) in enumerate(t) if lo <= s <= hi))
