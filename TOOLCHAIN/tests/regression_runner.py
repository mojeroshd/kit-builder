"""Reproducible local discovery runner; no installation or publishing."""
import argparse,json,socket,sys,unittest
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('root');p.add_argument('--out',required=True);a=p.parse_args();r=Path(a.root).resolve()
def deny(*args,**kwargs):raise RuntimeError('Release tests: network disabled')
socket.socket.connect=deny;socket.socket.connect_ex=deny;socket.create_connection=deny
class AutomaticSpokenQAHandoffTest(unittest.TestCase):
    """Cross-role listening/handoff wiring belongs to the joint harness, not AI1-only tests."""
    def test_ai2_real_listening_and_compatibility(self):
        s=(r/'AI2_Pipeline_Agent'/'INSTRUCTION.md').read_text()
        self.assertIn('Text inspection or simulated reading by an LLM does not count',s)
        self.assertIn('Listen-pass done: <n> fixes',s)
        self.assertIn('Keep the lock PENDING',s)
        review=(r/'AI1_Research_Agent'/'AUTOMATIC_SPOKEN_QA.md').read_text()
        self.assertIn('AI1 must not rewrite production files',review)
        self.assertIn('Text review does not prove actual listening',review)

parts=[];inventory={}
for name in ['AI1_Research_Agent','AI2_Pipeline_Agent','AI1_Research_Agent/TOOLS/Universal_System-v1.3.2']:
 d=r/name
 if not d.is_dir():continue
 sys.path.insert(0,str(d));suite=unittest.TestLoader().discover(str(d),pattern='test_*.py',top_level_dir=str(d));inventory[name]=suite.countTestCases();parts.append(suite)
handoff=unittest.TestLoader().loadTestsFromTestCase(AutomaticSpokenQAHandoffTest)
inventory['joint/automatic_spoken_qa_handoff']=handoff.countTestCases();parts.append(handoff)
expected={'AI1_Research_Agent':5,'AI2_Pipeline_Agent':644,'AI1_Research_Agent/TOOLS/Universal_System-v1.3.2':13,'joint/automatic_spoken_qa_handoff':1}
expected_count=sum(expected.values())
suite=unittest.TestSuite(parts);suite_count=suite.countTestCases()
if inventory!=expected or suite_count!=expected_count:
 Path(a.out).write_text(json.dumps({'inventory':inventory,'expected_inventory':expected,'expected_run':expected_count,'suite_count':suite_count,'run':0,'successful':False,'error':'Test discovery inventory changed or assembled suite count differs; refusing a misleading reduced-suite pass'},indent=2)+'\n')
 raise SystemExit(1)
result=unittest.TextTestRunner(verbosity=1).run(suite)
count_matches=result.testsRun==expected_count
successful=result.wasSuccessful() and count_matches
report={'inventory':inventory,'expected_run':expected_count,'suite_count':suite_count,'run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'successful':successful,'network':'disabled in parent Python process'}
if not count_matches:report['error']='Actually executed test count differs from required count; refusing a misleading reduced-suite pass'
Path(a.out).write_text(json.dumps(report,indent=2)+'\n')
sys.exit(not successful)
