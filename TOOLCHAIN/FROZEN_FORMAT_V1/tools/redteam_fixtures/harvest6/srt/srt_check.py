import sys
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/hatch/workspace/studio-work/kit-builder/kit-wt-h6verify/scripts")
from publication_step import validate_srt
data = open(sys.argv[1], "rb").read()
narr = open(sys.argv[2], encoding="utf-8").read()
notes = []
try:
    n = validate_srt(data, narr, notes)
    print(f"PASS: {n} cues"); [print("  note:", x) for x in notes]
except ValueError as e:
    print(f"FAIL: {e}")
