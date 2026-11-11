"""Synthetic two-turn active-front checkpoint recovery; no provider or owner action."""
import sys
from unittest.mock import patch,Mock
from pathlib import Path
root_repo=Path(__file__).resolve().parents[3];sys.path[:0]=[str(root_repo/'TOOLCHAIN'),str(root_repo/'TOOLCHAIN/tests'),str(root_repo/'TOOLCHAIN/SYSTEM/scripts/python')]
import test_front_milestone2 as F
from audioflow import core as C,workflow as W,providers as P
from phase1_audio_helpers import wav,fixture_tts_audio
guards=[patch(name,side_effect=AssertionError('NO NETWORK IN SYNTHETIC PROBE')) for name in ('socket.socket.connect','socket.socket.connect_ex','socket.create_connection','socket.getaddrinfo')]
for guard in guards:guard.start()
f=F.FrontM2('test_init_only_identity_empty_project');f.setUp()
try:
 root=f.root;work=root/'FRONT/auto-work';rows=[{'shot_id':'first','narration':'Synthetic first sentence.'},{'shot_id':'second','narration':'Synthetic second sentence.'}]
 cfg={'tts':{'provider':'gemini_interactions_tts','model':'SYNTHETIC','voice':'SYNTHETIC','style':'SYNTHETIC','api_key_env':'TEST_KEY','max_characters_per_request':1000,'turn_groups':[['first'],['second']]},'alignment':{'provider':'openai_whisper'},'stitch':{'gap_ms':0}}
 pr={'root':root,'workspace':work,'config':cfg,'spans':rows,'source_sha256':C.fingerprint(rows)};send=Mock(side_effect=[b'SYNTHETIC',TimeoutError('SYNTHETIC AMBIGUOUS')]);W.assert_unlocked(pr)
 with patch.object(P,'gemini_tts',side_effect=fixture_tts_audio([wav(1),wav(1)])):
  try:W.synthesize(pr,{'TEST_KEY':'SYNTHETIC'},send)
  except TimeoutError as e:assert str(e)=='SYNTHETIC AMBIGUOUS'
  else:raise AssertionError('synthetic timeout did not block')
 assert send.call_count==2;first=next((work/'tts-cache').glob('*/000000.wav'));first_before=first.read_bytes()
 snapshot=F.S.create(root,'audio');restored=f.base/'mixed-restored';F.S.restore(snapshot['zip'],restored);rwork=restored/'FRONT/auto-work';marker=rwork/'resume-required.json';assert marker.exists();rp={**pr,'root':restored,'workspace':rwork};W.restore_clearance(rp,C.file_sha(marker),'TEST ONLY local quiescence');blocked=Mock()
 try:W.synthesize(rp,{'TEST_KEY':'SYNTHETIC'},blocked)
 except C.Blocked as e:assert 'RECONCILIATION_REQUIRED' in str(e)
 else:raise AssertionError('ambiguous send was not blocked')
 assert next((rwork/'tts-cache').glob('*/000000.wav')).read_bytes()==first_before;blocked.assert_not_called()
 print('PASS synthetic two-turn first cache survives; ambiguous second refuses send after active front restore')
finally:
 f.doCleanups()
 for guard in reversed(guards):guard.stop()
