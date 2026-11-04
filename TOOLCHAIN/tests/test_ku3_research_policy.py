"""Desired K-U3 behavior tested against actual K-U2 implementation; offline only."""
import unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'SYSTEM/scripts/python'),str(ROOT.parent/'test-deps')]
import yaml
from front_ku2 import median_comparison,QUERIES
class ResearchPolicy(unittest.TestCase):
 def target(self,views):return {'video_id':'target','channel_id':'c','duration_seconds':600,'views':views,'published_at':'2026-01-01T00:00:00Z'}
 def samples(self,views):return [{'video_id':f's{i}','channel_id':'c','duration_seconds':600,'views':views,'published_at':'2026-01-01T00:00:00Z'} for i in range(10)]
 def compare(self,views,median):return median_comparison(self.target(views),self.samples(median),'2026-06-01T00:00:00Z',False)['outlier']
 def test_under_10000_is_not_outlier(self):self.assertIs(self.compare(9999,1000),False)
 def test_median_under_1000_is_not_outlier(self):self.assertIs(self.compare(10000,999),False)
 def test_boundaries_accepted(self):self.assertIs(self.compare(10000,1000),True)
 def test_config_has_five_period_queries_and_no_captions(self):
  c=yaml.safe_load((ROOT/'SYSTEM/config/research/ku3_discovery.yaml').read_text());self.assertEqual(len(c['queries']),15);self.assertEqual(c['filters']['min_views'],10000);self.assertFalse(c['language']['enable_caption_language']);self.assertEqual(c['k_u3_policy']['minimum_channel_median_views'],1000)
 def test_live_ku2_queries_consume_config(self):
  c=yaml.safe_load((ROOT/'SYSTEM/config/research/ku3_discovery.yaml').read_text());self.assertEqual(list(QUERIES),c['queries'],'K-U2 code uses a fixed 10-query tuple, not the new config')
if __name__=='__main__':unittest.main(verbosity=2)
