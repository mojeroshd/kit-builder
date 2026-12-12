"""Standing tests: simplification program 2026-12-11.

One strong demand signal + proven-audience floor, single
title/thumbnail (owner 2026-12-11), comment fallback,
competitor cap, distribution advisory station.
"""
import hashlib, json, struct, sys, tempfile, unittest, zlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'))
import episode_state as E

def png(width=1920, height=1080):
    def chunk(k, d):
        return (struct.pack('>I', len(d)) + k + d
                + struct.pack('>I', zlib.crc32(k + d) & 0xffffffff))
    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    raw = b''.join(b'\x00' + b'\x10\x20\x30' * width
                   for _ in range(height))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(raw))
            + chunk(b'IEND', b''))

class Simplify(unittest.TestCase):
    def test_single_thumbnail_1920_decodable_passes(self):
        errs = E._producer_problems(
            'thumbnail', [('t.png', png())], {}, None, 19, {})
        self.assertEqual(errs, [])
    def test_three_thumbnails_refuse(self):
        errs = E._producer_problems(
            'thumbnail', [('a.png', png()), ('b.png', png()),
                          ('c.png', png())], {}, None, 19, {})
        self.assertTrue(any('not 1' in e for e in errs), errs)
    def test_malformed_thumbnail_refuses(self):
        raw = (b'\x89PNG\r\n\x1a\n' + (13).to_bytes(4, 'big')
               + b'IHDR' + (1280).to_bytes(4, 'big')
               + (720).to_bytes(4, 'big') + b'\x08\x02\x00\x00\x00')
        errs = E._producer_problems(
            'thumbnail', [('t.png', raw)], {}, None, 19, {})
        self.assertTrue(any('decodable' in e for e in errs), errs)
    def test_single_title_passes_three_refuse(self):
        one = b'1. "What Were Greenbacks?"\n'
        self.assertEqual(E._producer_problems(
            'title', [('t.md', one)], {}, None, 19, {}), [])
        three = one + b'2. "B"\n3. "C"\n'
        errs = E._producer_problems(
            'title', [('t.md', three)], {}, None, 19, {})
        self.assertTrue(any('not exactly 1' in e for e in errs), errs)
    def test_competitor_cap(self):
        rows = [{'video_id': 'v%010d' % i} for i in range(8)]
        errs = E._comparison_floor_problems(
            {'comparison_evidence': {'competitors': rows}})
        self.assertTrue(any('cap of 5' in e for e in errs), errs)
    def test_distribution_advisory(self):
        self.assertIn('distribution_loop',
                      E.LINE_ADVISORY_ITEMS['final_package'])
        self.assertNotIn('distribution_loop',
                         E.LINE_CHECKLIST_ITEMS['final_package'])

if __name__ == '__main__':
    unittest.main()
