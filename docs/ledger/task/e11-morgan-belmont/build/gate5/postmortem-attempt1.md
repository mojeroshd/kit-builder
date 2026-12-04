# Gate 5 box render — attempt 1 post-mortem (2026-11-29)
What happened: driver launched 01:56 UTC; render_chunks exited rc=1
at the render-plan step, before any chunk rendered (run-record
phases = [bundle], gate_outcomes empty). Error: "deliverable spec
/home/boxes/e11run/src/deliverable-spec.json cannot be loaded: No
such file or directory — failing closed".
Evidence: box logs/driver.log lines 10-13; out/run-record.json.
Root cause: deliverable_spec.DEFAULT_SPEC_PATH is tool-relative —
tools/../src/deliverable-spec.json. The toolchain package I built
(toolchain.tgz) contained only the tools/ directory, not its src/
sibling, so the default spec home did not exist on the box. My
packaging error, not a library defect: the tool failed closed,
exactly as designed.
Fix: place the spec at the default location on the box, copied
from the packaged pilot copy inputs/project/src/frozen/
deliverable-spec.json — verified byte-identical to the in-force
toolchain spec (sha256 19d1b3cef23cba0597ec86dc843d540c84014d3f
889216df4b4d5dfa0f134a83, both files). Standing correction: the
toolchain bundle must ship src/ beside tools/.
