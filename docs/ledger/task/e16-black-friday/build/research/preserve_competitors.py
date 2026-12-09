"""Preserve the five Gate 1 competitors' public descriptions
verbatim under transcripts/, typed per the (j) convention —
the E15 packet's pattern. Source: the YouTube Data API v3
videos.list response preserved at competitors/raw/videos.json
(retrieved 2026-12-08, production start, BEFORE the comparison
record was written — competitors.md's own preservation note
requires exactly this)."""
import json
from pathlib import Path

PACKET = Path(__file__).resolve().parents[2]
raw = json.loads((PACKET / 'competitors/raw/videos.json')
                 .read_text(encoding='utf-8'))

ORDER = [
    ('c1', 't-kQtlDM7-c', 'c1-archivum-description.txt'),
    ('c2', '5pm6ckUG85Y', 'c2-wax-and-ink-description.txt'),
    ('c3', 'tRXSHKaXYyA', 'c3-ducats-and-dynasties-description.txt'),
    ('c4', 'Vwv4r7G6w6s', 'c4-ripplomics-description.txt'),
    ('c5', 'YH6eqYEwEck', 'c5-daily-dose-description.txt'),
]
by_id = {it['id']: it for it in raw['items']}
for _tag, vid, fname in ORDER:
    it = by_id[vid]
    s = it['snippet']
    header = (
        'TYPE: description\n'
        f"Origin: https://www.youtube.com/watch?v={vid}\n"
        f"Channel: {s['channelTitle']}\n"
        f"Title: {s['title']}\n"
        f"Published: {s['publishedAt'][:10]}\n"
        f"Views at retrieval: {it['statistics']['viewCount']}\n"
        f"Duration: {it['contentDetails']['duration']}\n"
        'Retrieved: 2026-12-08 via YouTube Data API v3 '
        '(videos.list), verbatim public description\n'
        '---\n')
    (PACKET / 'transcripts' / fname).write_text(
        header + s['description'] + '\n', encoding='utf-8')
    print(fname, 'written,', len(s['description']), 'desc chars')
