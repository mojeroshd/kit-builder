#!/usr/bin/env python3
"""Fetch a claim source and record its provenance (audit 2026-12-11).

X8 source evidence: a hand-placed snapshot file proved
nothing — a plausible invented URL plus a self-written
snapshot containing the pinpoint passed. The snapshot must
come from this tool: it fetches the URL, writes the response
bytes (or binds an existing excerpt snapshot derived from
that fetch) and writes a provenance record
{tool, url, final_url, http_status, response_sha256,
snapshot_sha256, fetched_at} that episode_state validates
against the bound snapshot. Re-fetching the URL and
comparing response_sha256 audits the record.
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = 'timeledger.source-provenance.v1'
TOOL = 'scripts/source_fetch.py'


def fetch(url, snapshot_out=None, excerpt=None):
    """Fetch url; return the provenance record.

    snapshot_out: write the exact response bytes there.
    excerpt: an existing excerpt snapshot file derived from
    this source; its sha256 is bound as snapshot_sha256
    (the response hash is recorded separately).
    """
    req = urllib.request.Request(
        url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
        status = resp.status
        final_url = resp.geturl()
    if snapshot_out is not None:
        Path(snapshot_out).write_bytes(raw)
        snapshot_sha = hashlib.sha256(raw).hexdigest()
    elif excerpt is not None:
        snapshot_sha = hashlib.sha256(
            Path(excerpt).read_bytes()).hexdigest()
    else:
        snapshot_sha = hashlib.sha256(raw).hexdigest()
    return {
        'schema': SCHEMA,
        'tool': TOOL,
        'url': url,
        'final_url': final_url,
        'http_status': status,
        'response_sha256': hashlib.sha256(raw).hexdigest(),
        'response_bytes': len(raw),
        'snapshot_sha256': snapshot_sha,
        'fetched_at': datetime.now(timezone.utc).isoformat(),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--url', required=True)
    ap.add_argument('--provenance-out', required=True)
    ap.add_argument('--snapshot-out')
    ap.add_argument('--excerpt',
                    help='existing excerpt snapshot derived '
                         'from this source; bind its sha256')
    a = ap.parse_args()
    try:
        record = fetch(a.url, a.snapshot_out, a.excerpt)
    except Exception as exc:
        print(f'FAILED: fetch {a.url}: {exc}', file=sys.stderr)
        return 1
    Path(a.provenance_out).write_text(
        json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
