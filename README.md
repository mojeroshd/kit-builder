> Scope: setup and commands. Active rules: docs/RULES.md.

# Kit Builder

Kit Builder carries an episode from topic to publication: research, a sourced claim ledger, locked narration, voice, the Frozen Format render and the two-act upload (docs/RUNBOOK.md, "Current route"). The Phase 1 front pipeline — research to a checked handoff — is one part of that route.
After the ordered [advisor entry](docs/ADVISOR_START.md), read the [episode runbook](docs/RUNBOOK.md) first for operations.
Active rules: `docs/RULES.md`; lessons: `TOOLCHAIN/RULES/experience-journal.jsonl`.
Current status: `docs/ADVISOR_HANDOFF.md`. The interface is `HANDOFF_SPEC.md`; setup is here, operations are in `docs/RUNBOOK.md`, and historical state and decisions are in [the consolidated history](docs/archive/ROOT_HISTORY.md), with originals in [the archive](docs/archive/README.md).

## Clone and acceptance

Authenticate to the private repository when prompted:

```sh
git clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```

Prerequisites: Linux x86_64, Python 3.13 with pip, Node 22+, npm and
ffmpeg/ffprobe and OpenSSL; installation and cloning require network access. Run the
bootstrap from the initial kit-builder clone:

```sh
python3 -B scripts/bootstrap_sandbox.py --token-file /path/to/owner-supplied-token-file
```

Omit `--token-file` when `/data/.kit-builder-secrets/setup-token` already
exists. `--workspace /absolute/existing/path` selects another sandbox root;
the command prints its resolved canonical paths. The complete clone and the
external locked dependencies are under `kit-sandbox` there. It safely reuses an
existing owner-only token, never stores credentials in Git configuration, and
uses the local `Notion AI` identity by default (`--git-name` and `--git-email`
identify a different agent). When remote branch heads change, a rerun fetches the new tracking refs; with
unchanged inputs it leaves the workspace unchanged. Existing mismatched or partial
installations stop without deletion. The token belongs to the owner and is never deleted here.

The bootstrap cannot modify its parent shell: source the printed `activate.sh`
in each shell that uses the external Python and Node packages. To run Git with
command-scoped credentials, use the printed helper, for example:

```sh
python3 -B /data/kit-sandbox/kit-builder/scripts/bootstrap_sandbox.py git --repo kit-builder -- fetch origin
```

Use `--workspace` for a nondefault sandbox.
The helper accepts only fetch, pull, push and ls-remote and only supplies the
credential to HTTPS github.com. Run acceptance from the prepared kit checkout:

```sh
source /data/kit-sandbox/activate.sh
cd /data/kit-sandbox/kit-builder
python3 -B TOOLCHAIN/run.py test
```

Provider credentials still require their own documented
verification and approvals; bootstrap does not authorize rendering or release.

The optional no-cost credential check uses the same honest provider transport and
sends one models-list request, with no retries or audio. Supply the respective key
in the process environment, never as a command argument:

```sh
python3 -B scripts/provider_models_check.py gemini --model gemini-3.8-flash-tts
python3 -B scripts/provider_models_check.py groq --model whisper-large-v3
```

A models-list success does not establish the account tier or remaining quota.

Default acceptance is `python3 -B TOOLCHAIN/run.py test`: it selects the explicitly registered tests (every active registry test carries a `default_acceptance` or `extended_active` profile and reason) plus the research pytest tests, and performs an offline EP2 rebuild in a temporary copy. Extended-only tests are retained, not quarantined. The extended command `python3 -B TOOLCHAIN/run.py test --extended` (legacy alias: `--legacy`) selects the full active registry plus the research tests; historical quarantined IDs are excluded from both. Selected counts are not proof that all tests ran or passed: inspect each actual report. The legacy manager `run.py check` is isolated and unsupported in this cleaned Phase 1 checkout because historical pinned runtime inputs are absent; `run.py legacy check` reports that status without regenerating assets. Default acceptance
verifies the new handoff and compares its SHA-256 and size to the pinned
document-only baseline in `docs/BASELINES.md`. The original owner-supplied K25
sample is retained in `tests/fixtures/handoffs/EP2_HANDOFF_K25.zip`;
`tests/fixtures/handoffs/EP2_HANDOFF_PRE_K25.zip` is the earlier pre-K25 sample.
Acceptance also compares all handoff entries to historical K25, independently checks
the fingerprint, and allows only the README/manifest differences documented in
`docs/BASELINES.md`. See `tests/fixtures/README.md` and `docs/CLEANUP.md`. No paid API is called
by the check. For the extended active selection, use `python3 -B TOOLCHAIN/run.py test --extended`; historical `--legacy` remains an alias and does not run quarantined tests. See the [audit ledger](docs/ledger/task/external-static-audit.md) for the same-main failing baseline and exact scope.

## Handoff releases

Studio accepts handoffs through the current pinned Consumer verification in
[`HANDOFF_SPEC.md`](HANDOFF_SPEC.md). The frozen
[EP2 handoff v2](https://github.com/mojeroshd/kit-builder/releases/tag/ep2-handoff-v2)
is a historical release; do not replace it. Release assets, not automatic source
ZIPs, carry the verified packages. Export is not factual, artwork, render or
publication approval.

Maintainers rebuild offline from saved inputs, without provider calls:

```sh
# OUT must not already exist; setup dependencies as above first.
python3 -B TOOLCHAIN/SYSTEM/scripts/python/acceptance_rebuild.py --out OUT
```

This verifies the current ZIP, its unchanged pinned size/hash, every entry
against historical K25, and the independently recomputed fingerprint before
writing the release asset, checksum and comparison. Fixtures retain one
canonical WAV per project; duplicate historical paths exist only in temporary
copies. Old packages remain historical references, not live projects.

## New topic: Phase 1, start to handoff

After the required reading in [Advisor entry](docs/ADVISOR_START.md), use the
[episode runbook](docs/RUNBOOK.md) as the first operational read and follow its
state-specific commands, owner stops and checkpoint instructions. Select the top competitor videos for the target query (no three-video cap, owner order 2026-12-10);
the agent fetches their transcripts directly (origin `agent_fetched`, K25 as
amended 2026-11-19); only when agent retrieval fails does the owner supply
them (origin `owner_supplied`). The
documented automatic per-run ceiling is 10 Groq ASR requests (also the code default;
the code accepts other positive explicit values); the synthesis cap is in [K06](docs/RULES.md).
Both are subject to the exact approved plan and provider free-tier daily limit. The
comment route permits at most 50 requests per video, subject to the actual approved
plan, total manifest limit and available free-tier quota; this is a route limit, not
a verified provider account limit.
