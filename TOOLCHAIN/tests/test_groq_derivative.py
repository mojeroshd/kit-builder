"""Offline synthetic tests for master-bound ASR derivatives."""
import random, sys, tempfile, unittest, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'SYSTEM/scripts/python'))
from audioflow.asr_audio import prepare
from audioflow.core import Blocked, file_sha

class Derivative(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
 def audio(self, seconds=4, silence=True):
  p=self.root/'master.wav'; rng=random.Random(2)
  with wave.open(str(p),'wb') as w:
   w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
   samples=[]
   for i in range(seconds*16000):
    val=0 if silence and i%16000<6000 else rng.randint(-20000,20000)
    samples.append(val.to_bytes(2,'little',signed=True))
   w.writeframes(b''.join(samples))
  return p
 def test_derivative_is_lossless_encoded_and_master_unchanged(self):
  p=self.audio(); before=file_sha(p); rec=prepare(p,self.root/'work')
  self.assertEqual(file_sha(p),before); self.assertEqual(rec['master_sha256'],before)
  self.assertEqual((rec['sample_rate'],rec['channels'],rec['codec']),(16000,1,'flac'))
  self.assertNotEqual(rec['derivative_sha256'],before)
  self.assertEqual(len(rec['chunks']),1); self.assertEqual(rec['chunks'][0]['offset_seconds'],0)
  self.assertEqual(file_sha(rec['chunks'][0]['path']),rec['derivative_sha256'])
 def test_splits_oversized_at_silence_and_records_offsets(self):
  p=self.audio(seconds=8); before=file_sha(p); rec=prepare(p,self.root/'work',limit=37000)
  self.assertGreater(len(rec['chunks']),1); self.assertEqual(file_sha(p),before)
  self.assertEqual(rec['chunks'][0]['start_sample'],0)
  for i,c in enumerate(rec['chunks']):
   self.assertLess(c['bytes'],37000); self.assertEqual(c['offset_seconds'],c['start_sample']/16000)
   if i:self.assertEqual(c['start_sample'],rec['chunks'][i-1]['end_sample'])
  self.assertEqual(rec['chunks'][-1]['end_sample'],rec['samples'])
 def test_split_boundaries_do_not_cut_annotated_synthetic_words(self):
  # Synthetic words occupy each noisy interval; zero-valued gaps are silence.
  p=self.audio(seconds=8);rec=prepare(p,self.root/'work',limit=37000)
  word_spans=[(second*16000+6000,(second+1)*16000) for second in range(8)]
  cuts=[c['end_sample'] for c in rec['chunks'][:-1]]
  self.assertTrue(cuts)
  for cut in cuts:
   self.assertTrue(all(not start<cut<end for start,end in word_spans))
   self.assertLess(cut%16000,6000)  # each cut is in the annotated silent gap
 def test_acoustic_silence_does_not_prove_semantic_word_boundary(self):
  p=self.root/'master.wav';rng=random.Random(4)
  with wave.open(str(p),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
   w.writeframes(b''.join((0 if 19200<=i<28800 or 35200<=i<44800 else rng.randint(-20000,20000)).to_bytes(2,'little',signed=True) for i in range(64000)))
  rec=prepare(p,self.root/'work',limit=50000)
  # A linguistic annotation can span a genuine low-level pause inside a word.
  # The silence-only splitter has no such annotation and cannot guarantee safety.
  self.assertTrue(any(16000<c['end_sample']<32000 for c in rec['chunks'][:-1]))
 def test_no_silence_fails_without_sending(self):
  p=self.audio(seconds=4,silence=False)
  with self.assertRaisesRegex(Blocked,'No silence'):prepare(p,self.root/'work',limit=12000)

if __name__=='__main__':unittest.main()
