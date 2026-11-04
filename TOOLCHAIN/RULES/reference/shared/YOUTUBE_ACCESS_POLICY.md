# YouTube access and release policy — C11.4

Before changing YouTube access, client, caption acquisition, dependency or retry policy, read this document. Read EVIDENCE_TOOLS.md before offline research handoff/report preparation. New software is not permission to reopen a closed episode or research decision.

The collector candidate pins youtubei.js 18.2.0; this is a tested local dependency upgrade, not a claimed upstream collector release. Original collector package identity 1.3.1 remains; C11.4 identifies our local patch. Release notes: https://github.com/LuanRT/YouTube.js/releases/tag/v18.2.0 . Parser/date/duration improvements do NOT establish a fix for bot checks, 403s or caption availability.

No automatic PO-token service, proxy/client cascade, cookie import or account sign-in. If a consequential unresolved caption failure later justifies a separate experiment: at most three previously failed public IDs, explicit request/cost/auth scope, exact sanitized failure/client/version receipts, validate actual caption cues rather than HTTP success, compare to current route and stop on no incremental benefit. Existing owner-supplied tracks remain supported. Session/player/GVS/subtitle token contexts are not interchangeable; do not persist a token as a universal cure. Cookies can expose an account to restrictions; never default to the primary channel account, log values, include them in packs or ask for them in chat. Never expose a token-provider server without authentication. No live experiment occurred for this release.

Retain original raw snapshots, collector flags, completeness uncertainty, quota ledgers and retention deadlines. Official videos.list metadata remains labelled YouTubeDataAPI.v3.videos.list with original observation/hash provenance; it is not an Innertube observation or proof of full collection. Native COMPLETE, needs_review and collection partial are independent dimensions. Caption receipt helper does not resume native imports or certify AV identity.

Moli remains deferred: not a Remotion renderer/visual reviewer, caption guarantee, human-verification remedy or established credit-saving measure. No ASR/model/analytics job, automatic monitoring, second database, tracker migration or auto-publication is introduced. See BACKLOG_STATUS.json (current role root; canonical source: SYSTEM/config/shared/BACKLOG_STATUS.json) for per-item scope.


## YouTube.js v18.3.0 assessment — no dependency change

Upstream release reviewed: https://github.com/LuanRT/YouTube.js/releases/tag/v18.3.0
Announced additions are watch-history controls, course LockupView content_type, playlist
creation privacy_status/description, and ThumbnailOverlayTimeStatus icon_type. These do
not supply an announced transcript-acquisition, public-metadata or bot/rate-limit fix for
our current read-only evidence route. Keep the tested exact 18.2.0 pin and lock unchanged.
Do not enable account history, playlist writes or sign-in to make use of an unrelated
release. This is a release-note / consumer-usage decision, NOT an audit of all upstream
changes, a security certification, or live compatibility verification. Reassess if an
actual used-route defect or relevant security advisory justifies a bounded upgrade pilot.
