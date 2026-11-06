> Historical record: this report describes a past EP2 live check.

# EP2 Groq Whisper live check

Status: the corrected complete-sentence live check passed the unchanged timestamp validator. The original 60-second hard-cut attempt remained blocked; see both records below. Results remain unverified for production or owner listening.

The owner declared the Groq account Free tier and authorized at most two requests. The first returned HTTP 403, with the verbatim response body `error code: 1010` (newline terminated). The original journal is `audit/groq-whisper-live-check-attempt.json`. The owner reconciled the response as not processed, no cost, identified the urllib User-Agent issue, and explicitly authorized one retry. The shared transport was updated to send an honest kit release User-Agent. The second request returned HTTP 200 and the exact response is preserved in `audit/groq-whisper-live-check-response.json` (SHA-256 `410f80e5ddd1125641146397dbcbac346551e242118d0780003e11012f4e4f23`). The updated journal, including both attempts and explicit hash-bound reconciliation, is `audit/groq-whisper-live-check-final-journal.json`. No additional request was made under that authorization.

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

## Corrected complete-sentence check

The owner authorized one further request. The corrected excerpt is 0–61.06 s: the stored sentence-ending word `itself.` ends at 60.60 s and the next stored word begins at 61.06 s. No stored word interval straddles the cut. The excerpt journal `audit/groq-whisper-corrected-excerpt-journal.json` records the exact boundaries, source and hashes, plan, result, and request-journal binding; the pre-dispatch version was committed before the request. The original master stayed byte-identical.

One additional request returned a successful response and the unchanged acquisition validator passed. The transport did not record the HTTP status code. Exact provider response: `audit/groq-whisper-corrected-response.json`; request journal: `audit/groq-whisper-corrected-request-journal.json`. Total requests for both excerpts: three. The result is still `UNVERIFIED`, not owner-listening or production approval.

The corrected response has 156 word entries versus 156 reference entries. Normalize with `audioflow.tolerant.heard_tokens`, empty aliases; align with `difflib.SequenceMatcher(..., autojunk=False)`: 168/168 reference tokens matched (100.00% coverage). Matched-token start times use their original word's start; median absolute difference 0.000 s, maximum 0.560 s.

### Full-length boundary check

The splitter picks the midpoint of detected low-level silences for interior cuts; the physical audio cannot have an actual word after its end, although an ASR estimate can overrun it. The unchanged validator accepts only its configured frame tolerance and rejects larger overruns. Silence-only detection has no linguistic word-boundary knowledge. In an offline forced-split of the full EP2 master with a 1,500,000-byte test limit, four detected-silence cuts were at 86.413375, 166.644125, 245.326375 and 328.211375 s; three fall inside stored reference word-time intervals. Those timestamps are estimates and do not prove actual audible word cuts, but they demonstrate that the existing method cannot guarantee no overlap with stored word intervals. The synthetic positive test checks cuts against known annotated words; a separate counterexample test demonstrates the inference limitation. No full-length provider request was made.
