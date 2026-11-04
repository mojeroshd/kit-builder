#!/usr/bin/env python3
"""Local word-row diagnostics, not alignment, audio review or final acceptance."""
import argparse,json,math
from pathlib import Path

def triage(words,duration,use="phrase"):
 if not isinstance(words,list) or not words:raise ValueError("words must be a non-empty array")
 if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not math.isfinite(duration) or duration<=0:raise ValueError("positive finite audio duration required")
 if use not in {"phrase","scene","word"}:raise ValueError("unsupported use")
 rows=[];prior_start=None;prior_end=None
 for i,w in enumerate(words):
  flags=[]
  if not isinstance(w,dict) or not isinstance(w.get("word"),str) or not w.get("word","").strip():
   flags.append("INVALID_WORD")
  a=w.get("start") if isinstance(w,dict) else None;b=w.get("end") if isinstance(w,dict) else None
  numeric=all(not isinstance(x,bool) and isinstance(x,(int,float)) and math.isfinite(x) for x in (a,b))
  if not numeric:flags.append("INVALID_TIMESTAMP")
  else:
   if a<0 or b<a or b>duration:flags.append("OUT_OF_BOUNDS_OR_REVERSED")
   if a==b:flags.append("ZERO_DURATION")
   if prior_start is not None and a<prior_start:flags.append("NON_MONOTONIC")
   if prior_end is not None and a<prior_end:flags.append("OVERLAP_REVIEW")
   prior_start=a;prior_end=b
  rows.append({"index":i,"flags":flags,"disposition":"LOCAL_REVIEW_REQUIRED" if flags else "STRUCTURALLY_USABLE_NOT_AUDIO_VERIFIED"})
 return {"schema":"ledger.timing-triage.v1","use":use,"rows":rows,"total":len(rows),"flagged":sum(bool(r["flags"]) for r in rows),"structurally_usable":sum(not r["flags"] for r in rows),"alignment_performed":False,"audio_listened":False,"runtime_timing_written":False,"publish_ready":False,"limits":"Preserve raw input; do not interpolate, discard all rows or treat clean rows as acoustically verified. Review containing phrases or exact scene/word anchors according to the selected use."}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("words");p.add_argument("--duration",type=float,required=True);p.add_argument("--use",choices=["phrase","scene","word"],default="phrase");a=p.parse_args()
 try:
  source=Path(a.words)
  if source.stat().st_size>20*1024*1024:raise ValueError("word input exceeds 20 MiB")
  def bad(x):raise ValueError("non-finite JSON constant: "+x)
  words=json.loads(source.read_text(),parse_constant=bad);result=triage(words,a.duration,a.use)
 except (OSError,ValueError,TypeError) as e:p.exit(2,"Invalid input: "+str(e)+"\n")
 print(json.dumps(result,indent=2,allow_nan=False))
 return 0 if not result["flagged"] else 3
if __name__=="__main__":raise SystemExit(main())
