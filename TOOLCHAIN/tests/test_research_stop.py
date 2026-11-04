"""Offline research-stop routing and approval regression integration."""
import copy, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from SYSTEM.manager import render
U="TOOLS/Universal_System-v1.3.2/"
ROUTES=["START_PROMPT.md","Deep_Research.md","WORKFLOW.md",U+"README_WORKFLOW.md",U+"YouTube-Gap-Deep-Research-v1.1.3.md",U+"YouTube-Pilot-Fast-Track-v1.0.2.md",U+"YouTube-Delta-Episode-Research-Runner-v1.2.2.md"]
def validate(outputs):
 for role in ("AI1_Research_Agent","AI2_Pipeline_Agent"):
  policy=outputs[role+"/POLICIES.md"].decode()
  for token in ("## Decision economy and research stop","**One cumulative budget.**","WHOLE decision cycle","**Decision-change test.**","SELECT, REJECT, or DEFER","**No automatic reopening.**","Hard safety, transcript","Never infer remaining Notion credits."):
   if token not in policy:raise ValueError("Missing policy: "+token)
  routes=ROUTES if role.startswith("AI1") else ["START_PROMPT.md","WORKFLOW.md"]
  for rel in routes:
   text=outputs[role+"/"+rel].decode()
   pointer="../../POLICIES.md" if rel.startswith(U) else "POLICIES.md"
   if (("`"+pointer+"` → Decision economy and research stop") if rel!="Deep_Research.md" else "POLICIES.md") not in text:raise ValueError("Missing/misdirected research-stop routing: "+role+"/"+rel)
 if b"OUTLIER DEFINITION (use this exact rule" not in outputs["AI1_Research_Agent/Deep_Research.md"]:raise ValueError("Demand definition removed")
 if b"Do not use it to bypass missing evidence" not in outputs["AI1_Research_Agent/"+U+"YouTube-Pilot-Fast-Track-v1.0.2.md"]:raise ValueError("Pilot evidence bypass")
class ResearchStopTests(unittest.TestCase):
 def test_both_exports(self):validate(render(ROOT))
 def mutate(self,path,old,new):
  outputs=render(ROOT);self.assertIn(old,outputs[path]);outputs[path]=outputs[path].replace(old,new,1)
  with self.assertRaises(ValueError):validate(outputs)
 def test_missing_ai1_pointer(self):self.mutate("AI1_Research_Agent/START_PROMPT.md",b"`POLICIES.md`",b"removed")
 def test_misdirected_controller_pointer(self):self.mutate("AI1_Research_Agent/"+U+"YouTube-Gap-Deep-Research-v1.1.3.md",b"`../../POLICIES.md`",b"`../../MISSING.md`")
 def test_missing_ai2_pointer(self):self.mutate("AI2_Pipeline_Agent/WORKFLOW.md",b"`POLICIES.md`",b"removed")
 def test_budget_removal(self):self.mutate("AI1_Research_Agent/POLICIES.md",b"**One cumulative budget.**",b"removed")
 def test_demand_removal(self):self.mutate("AI1_Research_Agent/Deep_Research.md",b"OUTLIER DEFINITION (use this exact rule",b"removed")
 def test_pilot_bypass(self):self.mutate("AI1_Research_Agent/"+U+"YouTube-Pilot-Fast-Track-v1.0.2.md",b"Do not use it to bypass missing evidence",b"Allow bypass")
if __name__=="__main__":unittest.main(verbosity=2)
