#!/usr/bin/env python3
"""Record only function identities invoked by the existing offline EP2 rebuild."""
import contextlib
import io
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
TC = ROOT / 'TOOLCHAIN'
sys.path[:0] = [str(TC), str(TC/'tests'), str(TC/'SYSTEM/scripts/python')]
import acceptance_rebuild
seen = set()
def profile(frame, event, arg):
    if event == 'call':
        if frame.f_code.co_filename.startswith('<'): return
        try: path = Path(frame.f_code.co_filename).resolve().relative_to(ROOT)
        except (ValueError, OSError): return
        seen.add((path.as_posix(), frame.f_code.co_name))

def main():
    oldargs = sys.argv
    try:
        sys.argv = ['acceptance_rebuild.py']
        out = io.StringIO()
        sys.setprofile(profile)
        with contextlib.redirect_stdout(out): acceptance_rebuild.main()
    finally:
        sys.setprofile(None)
        sys.argv = oldargs
    result = json.loads(out.getvalue())
    if result.get('status') != 'PASS': raise ValueError('Frozen EP2 rebuild did not pass')
    p = ROOT/'scripts/fixtures/test-inventory-02/frozen-ep2-trace.json'
    p.write_bytes((json.dumps({'scope':'Functions actually observed in one existing offline EP2 acceptance rebuild; absence is not proof of non-use', 'rebuild_status':result['status'], 'calls':[{'path':a,'function':b} for a,b in sorted(seen)]},indent=2)+'\n').encode("utf-8"))
    print('Offline EP2 rebuild PASS; unique repository function identities:',len(seen))
if __name__ == '__main__': main()
