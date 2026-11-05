# EP2 Groq Whisper live check

Status: BLOCKED. On 2026-11-05 the owner declared the Groq account Free tier and authorized at most two requests. One request was sent; it returned HTTP 403 with the following verbatim response body:

```text
error code: 1010
```

No automatic retry was made. The request journal is `docs/audit/groq-whisper-live-check-attempt.json`; it records `NOT_PROCESSED_NO_COST` under the owner's rule for pre-processing 401/403 rejections and retains `RECONCILIATION_REQUIRED`. This classification is not independent provider billing verification. The cause of the 403 has not been established.

- EP2 original master SHA-256: `f082dc734c22652f0281efa22b2d43212c224c9a27148b7be6044c1962d90f6a`; verified unchanged after the request.
- The 60-second scratch excerpt was verified to contain the first 60 seconds of the master's decoded frames; excerpt SHA-256: `aedd4c3baaf39675ffb0f23d57014e215c64d88e1e4e75a8faa362e55c140126`.
- Uploaded derivative: 16 kHz mono FLAC, 1,006,545 bytes, SHA-256 `b1be5a99b59e061c5e697073a086d8d0a9f8173e6f96debba073b5ce621f0962`; one planned request.
- Stored reference words SHA-256: `ec4f0b8d40227506c0dc4df6746d4369b6e4bbbb0371e23860e71ddac1c1feea`; 156 entries have start times before 60 seconds, including one that crosses the excerpt boundary.

No transcription was returned. Word count, matched coverage, and timing differences cannot be computed; the live-check definition of done remains unmet. Do not merge to main on the basis of this failed check.
