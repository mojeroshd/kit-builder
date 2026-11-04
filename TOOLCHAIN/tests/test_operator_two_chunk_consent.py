"""Two normal turns use one exact plan; errors are never a free automatic retry."""
import importlib.util,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('af_base',R/'tests/test_audioflow.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
class TwoChunkPlan(unittest.TestCase):
 def setUp(self):
  self.fixture=base.AudioFlow('test_generic_nonfinance');self.fixture.setUp();self.addCleanup(self.fixture.doCleanups)
  a=self.fixture;a.rows.append({'shot_id':'second','narration':'Water.'});a.words.append({'word':'Water.','start':4,'end':4.5});a.cfg['tts']['turn_groups']=[['seed'],['second']]
 def test_one_plan_confirm_executes_two_normal_turns_and_reuses_cache(self):
  a=self.fixture;pr,env,calls,send,plan,_=a.cloud(True)
  synthesis=[r for r in plan['external_requests'] if r['operation']=='synthesis'];self.assertEqual(synthesis[0]['maximum_requests'],2)
  with base.patch.object(base.p,'gemini_tts',side_effect=base.fixture_tts_audio(base.wav(10))):
   result=base.w.run(pr,env_file=env,confirm=plan['consent_sha256'],send=send)
   self.assertEqual(len(calls),2);self.assertEqual(result['status'],'REVIEW_PROPOSAL_ONLY')
   base.w.run(pr,env_file=env,confirm=plan['consent_sha256'],send=send);self.assertEqual(len(calls),2)
 def test_failed_second_turn_does_not_authorize_third_request(self):
  a=self.fixture;pr,env,calls,send,plan,_=a.cloud(True)
  def fail_second(*args):
   calls.append('synthetic attempt')
   if len(calls)==2:raise base.c.Blocked('Synthetic ambiguous provider failure')
   return b'SYNTHETIC'
  with base.patch.object(base.p,'gemini_tts',side_effect=base.fixture_tts_audio(base.wav(10))):
   with self.assertRaises(base.c.Blocked):base.w.run(pr,env_file=env,confirm=plan['consent_sha256'],send=fail_second)
   self.assertEqual(len(calls),2)
   with self.assertRaises(base.c.Blocked):base.w.run(pr,env_file=env,confirm=plan['consent_sha256'],send=fail_second)
   self.assertEqual(len(calls),2)
 def test_three_groups_block_before_planning_or_direct_transport(self):
  a=self.fixture;a.rows.append({'shot_id':'third','narration':'Third.'});a.cfg['tts']['turn_groups']=[['seed'],['second'],['third']]
  a.cfg['alignment']={'provider':'faster_whisper_local','model_path':'models/synthetic'}
  model=a.root/'models/synthetic';model.mkdir(parents=True);(model/'fixture.bin').write_bytes(b'SYNTHETIC')
  pr=a.project();send=base.Mock()
  with self.assertRaisesRegex(base.c.Blocked,'At most two'):base.w.make_plan(pr)
  with self.assertRaisesRegex(base.c.Blocked,'At most two'):base.w.run(pr,confirm='not a valid grant',send=send)
  with self.assertRaisesRegex(base.c.Blocked,'At most two'):base.w.synthesize(pr,{},send)
  send.assert_not_called()
if __name__=='__main__':unittest.main(verbosity=2)
