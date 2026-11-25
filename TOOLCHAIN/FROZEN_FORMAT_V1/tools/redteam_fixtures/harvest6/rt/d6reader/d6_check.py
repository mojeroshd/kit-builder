import sys, json, hashlib
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/hatch/workspace/studio-work/kit-builder/kit-wt-h6verify/TOOLCHAIN/SYSTEM/scripts/python")
import episode_state as es
base = "/home/hatch/workspace/studio-work/runtime/red-team/harvest6-verify/fixtures/rt/d6reader"
for pf in sys.argv[1:]:
    sha = hashlib.sha256(open(f"{base}/{pf}","rb").read()).hexdigest()
    entry = {"date": "2026-11-25", "first_sealed": "2026-11-25T10:00:00Z",
             "preflight": {"artifact": pf, "sha256": sha}}
    print(pf, "governed:", es._is_governed(entry), "D6 errors:", es._d6_machine_errors(entry, base))
