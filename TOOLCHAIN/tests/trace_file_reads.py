"""Summarize strace -f -yy read/open evidence as JSONL; paths include temporary and system files."""
import re,json,collections,sys
from pathlib import Path
trace,output=sys.argv[1:3]
records={}
for line in open(trace,errors='replace'):
 m=re.search(r'\b(?:read|pread64|readv)\(\d+<(/[^>]+)>.*\)\s+=\s+([1-9]\d*)',line)
 if m:
  row=records.setdefault(m[1],{'read_bytes':0,'read_calls':0,'readable_opens':0});row['read_bytes']+=int(m[2]);row['read_calls']+=1
 m=re.search(r'\bopen(?:at)?\(.*O_RDONLY.*\)\s+=\s+\d+<(/[^>]+)>',line)
 if m:records.setdefault(m[1],{'read_bytes':0,'read_calls':0,'readable_opens':0})['readable_opens']+=1
with open(output,'w') as f:
 for p,r in sorted(records.items()):f.write(json.dumps({'path':p,**r},separators=(',',':'))+'\n')
print('Recorded paths',len(records),'positive read paths',sum(r['read_calls']>0 for r in records.values()))
