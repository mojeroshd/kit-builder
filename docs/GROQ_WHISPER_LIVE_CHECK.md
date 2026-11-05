# EP2 Groq Whisper live check

Status: BLOCKED at the unchanged tolerant-anchor@1 timestamp validation; do not merge on this evidence.

The owner declared the Groq account Free tier and authorized at most two requests. The first returned HTTP 403, with the verbatim response body `error code: 1010` (newline terminated). The original journal is `audit/groq-whisper-live-check-attempt.json`. The owner reconciled the response as not processed, no cost, identified the urllib User-Agent issue, and explicitly authorized one retry. The shared transport was updated to send an honest kit release User-Agent. The second request returned HTTP 200 and the exact response is preserved in `audit/groq-whisper-live-check-response.json` (SHA-256 `410f80e5ddd1125641146397dbcbac346551e242118d0780003e11012f4e4f23`). The updated journal, including both attempts and explicit hash-bound reconciliation, is `audit/groq-whisper-live-check-final-journal.json`. No additional requests were made.

The Groq response contains 156 word entries, but `groq_acquisition.acquire` failed with the exact diagnostic `Invalid ASR word timestamps; no retry or estimated fallback`: the final word `itself.` starts at 59.66 s and ends at 60.04 s, 0.04 s beyond the 60-second excerpt. The permitted one-frame tolerance at 30 fps is about 0.0333 s. The reference word crosses the excerpt boundary too. The response was not cached as accepted words, and the journal remains `RECONCILIATION_REQUIRED`.

## Comparison of the raw response

- Reference entries with start < 60 s: 156; returned word entries: 156.
- Normalize both streams with `audioflow.tolerant.heard_tokens` and empty aliases; align using `difflib.SequenceMatcher(..., autojunk=False)`. Reference tokens: 168; matched tokens: 168; coverage: 100.00%.
- Start-time absolute difference for matched tokens: median 0.000 s; maximum 0.560 s. Each normalized token uses the start of its originating word.
- These figures compare the raw response; they do not override the failed timestamp gate or establish production acceptance.

## Input identity

- EP2 master SHA-256 `f082dc734c22652f0281efa22b2d43212c224c9a27148b7be6044c1962d90f6a` was checked unchanged before and after the second request.
- The 60-second scratch WAV was verified against the first 60 seconds of decoded master frames; SHA-256 `aedd4c3baaf39675ffb0f23d57014e215c64d88e1e4e75a8faa362e55c140126`.
- ASR derivative: 16 kHz mono FLAC, 1,006,545 bytes, SHA-256 `b1be5a99b59e061c5e697073a086d8d0a9f8173e6f96debba073b5ce621f0962`.
- Stored reference words SHA-256 `ec4f0b8d40227506c0dc4df6746d4369b6e4bbbb0371e23860e71ddac1c1feea`.
