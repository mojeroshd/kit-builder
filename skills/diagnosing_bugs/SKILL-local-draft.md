# Diagnosing bugs with a deterministic repro

## Reproduce the exact symptom first

- Write the symptom in one sentence using the exact time, place, and visible or audible behavior the user reported.

- Reproduce that exact symptom on the final delivered file before you form a hypothesis.

- Record the reproduction as a failing check that fails on the broken file and passes on the fixed file.

- Stop if you cannot reproduce the symptom and say what you tried instead of guessing a cause.

## Separate the symptom from the metric

- Check the property the user actually experienced rather than a related number that happens to pass.

- Measure the final file rather than stems, parts, or intermediate outputs when the claim concerns the final file.

- Treat a metric that passes while the symptom remains as evidence that the metric is the wrong check.

- Read text printed on an image or document itself before you trust a filename, a search result, or a label about it.

## Fix the root cause and recheck the whole artifact

- Find the single cause that explains the symptom and remove it rather than patching one visible instance.

- Check the whole artifact again after the fix because a fix in one place can break another place.

- Do not dismiss a defect you can see or hear as intentional without written evidence that it was designed that way.

- Run a cold review of the whole artifact from start to finish before you deliver it and list every odd thing you notice.

## Verify before claiming completion

- Claim a fix complete only after fresh evidence from the fixed final file shows the symptom is gone.

- Cite the reproduction, the fix, and the fresh verification together when you report the result.

- Limit a fix and recheck loop to three cycles and then escalate with the evidence gathered so far.

- Record the root cause, the failing check, and the verified fix in the durable record for that work so the next run can reuse them.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask a reviewer who did not build the artifact to watch or read it cold when you have checked it too many times to see it fresh.

- Use a second independent read for images and documents that carry legible text.

- Keep a short checklist of the obvious things that have failed before and run it on every delivery.
