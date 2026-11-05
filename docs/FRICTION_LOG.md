# Friction log

Record each stop, owner question, error, or workaround during the rehearsal. A checkpoint is not proof that a gate passed.

| # | Type | Step and what happened | Root cause | Owner needed? | Smallest fix |
|---|---|---|---|---|---|
| 1 | Prior stop | EP2 ND-01: the original project checkpoint and research archive were unavailable. | Active project state was not durably stored in a recoverable private release. | Yes; the owner decided to freeze EP2. | Store each active project checkpoint and research archive as private pre-release assets and verify hashes. |
| 2 | Error | Research setup inspection: a guessed config filename glob matched nothing. | The research configuration template is stored elsewhere. | No. | Discover the actual template path before reading it. |
| 3 | Workaround | GitHub repository privacy preflight read the protected token directly in Python instead of importing it through the command environment. No token was printed. | The preflight did not follow the per-command environment rule. | No. | Read the token into a one-command environment prefix for every later GitHub operation. |
| 4 | Error | Documentation commit failed before creation because Git author identity was not configured. | This checkout has no local author identity. | No. | Set an explicit agent identity for the commit command, without changing global configuration. |
