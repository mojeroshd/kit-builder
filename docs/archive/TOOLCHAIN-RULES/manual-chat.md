> **LEGACY — historical Studio/production workflow.** Do not use its old commands as the active Phase 1 path; see the repository README.md. Preserved for reference.

## Current standing owner workflow
Read `SINGLE_CHAT_OPERATOR.md` first. Owner-supplied missing transcripts, Google free-only/USD0, one initial narration plan covering up to two normal synthesis calls (not retries), and at most one opening sample <=60s followed by a gated complete native1080 render supersede conflicting routine steps below. No final, independent-review, source, state or process gate is waived.

# Manual start and chat-confirmation mode

## Operator-facing behavior

The human starts a chat when desired, states the episode goal and numeric spending/call limits, and approves necessary decisions in that chat. The assistant handles the files and commands below. **No human key, signer, cron, VPS or fixed delivery time is required in this mode.** No real production session is created by installing this update.

This is an explicit change of trust model: a cooperative but fallible assistant, not a malicious assistant. The tool cannot read/verify chat identity itself. It records the supplied source URL, message reference and verbatim human message; an agent could fabricate those fields. Therefore reports use `MANUAL_CHAT_RECORDED_UNAUTHENTICATED`, never `OWNER_SIGNATURE_VERIFIED`. Do not claim cryptographic owner authentication or containment of an intentionally dishonest agent.

Signed mode remains the default and retains its protected-key/current-head requirements. Manual records never silently fall back into signed mode. Only `manual run --session ...` (or the equivalent exact environment) explicitly selects manual mode.

## Small workflow — the assistant does this, not the human

1. Use the existing `project init`, existing exact runtime profile and reconciled external state. Do not reset historical counters, infer a missing episode selection, or run legacy 108-call migration as a neutral startup.
2. Prepare one session request (`manual draft`) with project/run, goal, numeric API-call and cost caps, the existing state baseline and exact production-module identities. Show a short human-readable goal/budget/toolchain summary and request fingerprint to the human. Do not ask them to inspect/hash dozens of files or manage JSON.
3. After an actual human reply approving that displayed request, record its real chat/message reference and verbatim wording. `manual start` checks the request fingerprint, writes a new active session, and does not render or call providers. A draft or a generic role/user label is not an active session.
4. Commands run once through `manual run`. Explicit `checkpoint` maintains the external hash-chain head; `record-startup-modules` records only the exact module set already included in the approved startup request. Neither is text/audio/media acceptance, final-render permission, recovery or publication consent.
5. For an actual preview/final media decision, final render, transcript waiver or recovery, prepare the existing artifact-bound request and obtain a **separate specific human message**. Use `manual approve`, then the unchanged consumer commands. Source/media changes invalidate the approval. Startup permission cannot be reused for those scopes.

```bash
python run.py manual draft --project /work/episode --state /saved/OWNER_STATE.jsonl --head /saved/MANUAL_HEAD.json --manifest .work/AI2_Pipeline_Agent/TOOLCHAIN_MODULES.json --goal 'Displayed episode goal' --max-api-calls 5 --max-cost-minor 300 --currency USD --out /saved/DRAFT_SESSION.json
# Numbers above are EXAMPLES ONLY, not permission or a real budget.
python run.py manual start --draft /saved/DRAFT_SESSION.json --confirmation /saved/ACTUAL_HUMAN_REPLY.json --out /saved/ACTIVE_SESSION.json
python run.py manual run --session /saved/ACTIVE_SESSION.json -- python run.py manual checkpoint
python run.py manual run --session /saved/ACTIVE_SESSION.json -- python run.py manual record-startup-modules
python run.py manual run --session /saved/ACTIVE_SESSION.json -- python run.py project status /work/episode
```

Human-reference JSON has exactly: `decision: APPROVE`, `purpose`, `request_sha256`, `chat_url`, `message_reference`, `verbatim_user_message`. For startup the fingerprint hashes the session body excluding `human_confirmation`; for a specific artifact it hashes the existing request's `payload`. The assistant records a real human reply—never manufactures one, copies a maintenance instruction as production consent, or treats the startup request as approval of future unseen media. The code checks binding/structure, **not whether the asserted speaker is truly human**.

Existing `owner request-review` and `owner request-module` are unsigned request producers, not signer requirements. `manual approve --request ... --confirmation ... --out ...` produces a clearly labelled manual record. User-scope review records still sit beside the original review as `<review>.owner.json`; the extension is retained for compatibility, not a signature claim. Recovery requests must retain the original exact launch and journal identity; only the existing explicit `recover-lock` command can unlock, after all original quiescence/reconciliation checks.

The collector's existing owner-operated interactive transcript-waiver step is not automated by this mode. A separately supplied waiver must still satisfy its native coverage checks and exact bridge authorization; a chat record alone is not a transcript or a collector waiver.

## Budget limits — no exaggerated guarantees

The session requires explicit integer maximum API calls and cost in minor currency units. The external chain must extend the approved baseline; later recorded usage must fit both caps, have nonnegative integer cost and the same currency. New recorded API calls with unknown cost block continuation; unknown is never zero. Checkpoint/authorization and the launcher check these recorded totals; the launcher checks again after the one-shot command.

Before execution, authorization, module recording or a checkpoint update, the ledger must also extend the latest retained saved head: its exact event count, cumulative calls and hash-chain prefix must match. Equal event counts alone are insufficient; a same-count branch with lower calls or altered costs is rejected, and the saved head is left intact. A valid extension remains allowed. A previous session head is consumption history, not transferable media/render permission.

Retain the latest ledger **and** checkpoint when moving between sessions. With no newer retained reference, an entirely old matching pair cannot be distinguished from the latest pair; this patch does not claim otherwise or add a trusted server/key to solve that separate limitation.

These checks **do not intercept every possible SDK/network request**, independently measure invoices, or reserve a provider's balance. Existing per-provider call limits, exact plan-consent hashes and ambiguity locks remain mandatory and unchanged. Before a paid step the cooperative assistant must use its existing cost/call estimate and plan limits against the remaining session budget; if price or outcome is unknown it stops and asks, rather than inventing a zero charge or retrying. This update does not claim a universal transaction-level spending firewall. No budget or real provider access has been supplied merely by updating the toolchain.

## Quality, ambiguity and continuation

Independent text review → Text Lock → specific narration-plan consent → actual listening/evidence → Listen Lock → visual/preview checks → specific final-render consent → actual final/media review remain in place. Manual approval is not evidence that listening or independent review happened. Exact audio duration, short-runtime consent and all profile/factual/quality checks remain mandatory. No automatic retry, cancellation, recovery, publication or scheduler is added.

Use the existing project packet and additionally retain the external session, human-reference records, state chain/head and its `manual-modules/<session-hash>` folder. They contain no private key. The project packet is **not** an automatic backup of external session/state. Missing external files fail closed; do not reconstruct approvals from memory. At a new project path/session, create a fresh explicit session against the retained latest baseline, recalculate the exact environment hash and renew any manual approvals that no longer match—never reset spending or silently transfer consent. Existing independent evidence stays reusable only under its original artifact checks.

A reproducible dependency environment is still not an OS sandbox. Avoid exposing unrelated secrets and projects to arbitrary dependencies. Manual mode removes the *signed-mode protected-root prerequisite for owner authorization*, not ordinary dependency/security hygiene, nor proof of media quality. `AUDIT_REQUIRED` remains unchanged; successful tests are not actual owner/media/render/publication consent.

## Authoritative boundaries

| Concern | Code |
|---|---|
| Explicit opt-in, startup/message binding, baseline/caps | `manual_chat.py` |
| Strict Ed25519 verifier unchanged; explicit dispatch only | `artifact_security.verify_owner` / `authorize_owner` |
| State hash-chain + exact current head | `owner_state.validate` |
| Module identities and actual runtime file hashes | `module_acceptance.report` |
| Review document/media/source hashes and truthful labels | `project_workflow.record/review_records` |
| Final consent, process lock, promotion/terminal/recovery | `production_guard.py` |

These manual-mode rules qualify the owner-signing instructions only when explicitly selected. In signed mode the previous key/trust requirements remain authoritative. There is no silent gate deletion or automatic acceptance of absent fields.


## Zero-external-request research registration (v2)

The existing draft-observation/start/head/registry/pack route also accepts the explicit
ledger.research-registration-scope.v1 spec. It binds action register-research-only,
actual project root/Run Key and immutable input hashes, UNKNOWN history, zero new
requests and preserved historical references. It has NO provider, key, model, quota,
TTS plan or acquisition fields. Do not fill these with placeholders.

Record only an actual current local-registration instruction. The existing cooperative
message label is not cryptographic identity. No old grant is inherited. The exact
session/head and canonical registry/pack checks still apply. The active original local
index must be explicitly archived byte-for-byte before creating PROJECT; status's
conflict rejection is unchanged. Actual Pilot pack identity is minted at packaging
per EPISODE_PACK_CONTRACT, never just to satisfy a draft. Source review/selection is
real controller work, not a fictional pass or independent text audit.

This scope rejects ALL supported transport dispatch (including absent context),
Audioflow context/acquisition/completion, module acceptance and media/retry/render/
publication authorization. It cannot become a TTS session by setting a cap or adding
provider fields. Existing signed and bounded one/two-request TTS specs are unchanged.
Research packet OPEN eligibility never replaces independent Checkpoint B or execution
authority. Missing actual research eligibility remains DEFER; never fabricate it.
