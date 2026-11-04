# Maintenance-only derivation plan

This is not episode startup, an approval, or permission to install/render/publish. Read it only during an explicitly requested source maintenance. Existing `manager.render`, `kit.render_workflow` and `distribution.package` remain the producers; there is no parallel production engine. Never patch `.work` or generated role ZIPs.

## Inputs and reviewed scope
1. Preserve the supplied archive, record byte length/SHA-256, safely extract into a new source workspace, and retain its PACK_MANIFEST.json outside the candidate. Work on canonical sources only. Review a path-level before/after diff against the supplied manifest, including every added/removed file. No source or derivative is authorized merely because a hash can be recomputed. Preserve historical QUALITY reports, parent fixtures, accepted media and prior receipts. Do not execute START/END as maintenance authority simply because they exist.
2. Assign a new RELEASE.json identity and new QUALITY directory; select new report/preservation paths there. Root DISTRIBUTION.json, root/change/start labels, README and current-state display must agree. Do not overwrite an old report. Runtime schema and component revisions are distinct from the release ID. Historical observations require explicit scope; unknown dates stay unknown.
3. Confirm the approved source changes and package additions/removals before derivation. Preserve exact dependency pins, provider/cost/review guards and supported legacy behavior unless separately commissioned. A different source delta needs a fresh review, not a wider preservation exemption.

## Ordered producers (run from TOOLCHAIN)
These are **manual, explicit maintenance writes** after diff review, not normal episode commands. `python -B` avoids cache output. No install/network/model/render command is required.

A. Refresh the canonical committed workflow guide using the existing producer:
```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path('SYSTEM/scripts/python').resolve()))
import kit
Path('RULES/workflow.md').write_text(kit.render_workflow(kit.workflow()), encoding='utf-8')
```
Run as `python -B -` with the code supplied on stdin. This guide is fully generated; edit workflow.json or its producer, not the guide directly.

B. Refresh **reviewed** registry source hashes, then verify the source/export diff before committing the new locks:
```python
import hashlib, json
from pathlib import Path
p=Path('SYSTEM/modules.json'); m=json.loads(p.read_text())
for row in m['files']:
    row['release_sha256']=hashlib.sha256(Path(row['source']).read_bytes()).hexdigest()
p.write_text(json.dumps(m, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
from SYSTEM import manager
outputs=manager.render(Path.cwd())
assert set(outputs)==set(m['expected_targets']), 'Review registry target additions/removals explicitly'
locks={'files_excluding_this_manifest':{n:manager.sha(b) for n,b in sorted(outputs.items())}}
Path('tests/role-byte-locks.json').write_text(json.dumps(locks, indent=2)+'\n', encoding='utf-8')
```
Do not run this as an unexplained “make tests green” operation. Every changed byte-lock entry must correspond to a reviewed canonical change or a documented generated transitive change. Re-rendering unchanged sources must be identical.

C. Update `SYSTEM/source-inventory.json` only with explicitly reviewed package additions/removals. It is a **sorted list of delivery-root paths**, not an import list; it includes itself and current QA, excludes PACK_MANIFEST.json, `.work`, `.build`, caches, runtime installs and private/episode state. Do not replace it with an unrestricted filesystem glob. Existing `SYSTEM.distribution.inventory` will reject missing/extra allowed source files, private paths, registered-source omissions and the wrong reference distribution. Produce the new preservation report against the supplied archive, and keep immutable old-baseline reverse tests separate. Its own/new QA integrity is finally covered by the outer package manifest, not a recursive self-hash.

D. Run `python -B run.py build`, `python -B run.py check`; repeat build and require updated=0. Build generates `.work`, state and `.build/role-archives`; dirty/untracked exports must still stop, not be reset. Run `python -B run.py test`, inspect exit status and actual current report. Missing prerequisites are NOT_RUN; do not install them implicitly or promote a partial result to full success. Run focused tests/negative cases for changed contracts. Record failures as failures, not repaired historical evidence. Document all writes and the exact environment in new QA.

E. After validation update only new release QA/summary, final preservation after-hashes and reviewed inventory additions if needed. Recheck source/export consistency; QA changes outside role exports need no runtime lock change. Review a final path/byte delta. Package to a **new destination outside the source kit** using `python -B run.py package --out /absolute/new.zip`; never overwrite the original or a delivered artifact. Existing packager creates a fresh PACK_MANIFEST.json covering all other members. Verify from TOOLCHAIN with `python -B -c "from SYSTEM.distribution import verify; verify('/absolute/new.zip')"`, independently check CRC/safe unique regular paths and manifest coverage/lengths/hashes, and execute `VERIFY_PACKAGE.py` on a safely extracted copy. Check both generated role inventories separately. Do not bundle `.work`, generated ZIPs, private environment or active episode state.

F. Test the delivered extraction, not only the development workspace; keep that writable test extraction separate from the immutable archive. A second package from identical source bytes must be byte-identical. Record delivered SHA-256, test counts, failures/NOT_RUN and original unchanged status. Missing prerequisites or rights/AV limits must remain prominent. A source-only delivery is not an episode release or independent audiovisual acceptance.

## Rollback and compatibility
Rollback means use the preserved original archive under its original identity, not mutate historical evidence to the new version. No project/receipt is automatically migrated. Removing or relocating history/fixtures/reference assets requires known-consumer closure, manifest preservation and explicit supported-layout tests first. V30.1 performs none of those provisional reorganizations.
