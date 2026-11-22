> **Implementation status (updated 2026-11-22, audit item P).** The contract checker is restored: `TOOLCHAIN/SYSTEM/scripts/python/thumbnail_contract.py` validates a `thumbnails/` directory against the measurable contract below (exactly three distinct decodable JPG/PNG files and nothing else, 16:9 within 1%, at least 1280×720, at most 2,000,000 bytes each; tests in `scripts/test_thumbnail_contract.py`). The documented `publishing.py` and EP2 publication example remain absent from the current checkout and private release catalog, and the old pack/check commands still cannot be treated as available. See [publication draft and next-step backlog](../../docs/ledger/task/silver-publication-package.md). The editorial requirements below remain requirements; the checker proves the measurable contract only — never provenance, complementarity or angle distinctness.

# Mandatory thumbnail contract — three owner-made thumbnails

## Authority and scope
The [2026-11-10 owner decision](../../docs/DECISIONS.md) applies to every future video, irrespective of topic; no 1/2-thumbnail default. It supersedes the previous 1920×1080 JPEG-only and agent-made-image requirements. [YouTube thumbnail guidance](https://support.google.com/youtube/answer/72431) is referenced for context; the owner’s minimum and size cap are the contract. Prior handoffs are not bundled or automatically rebuilt. This does not authorize public upload, spending, audio/video edits or any other production gate waiver.

## Final deliverable — exact contract
- Exactly THREE final thumbnails per video.
- Each is a genuine decodable JPG or PNG, 16:9 (at most 1% aspect-ratio tolerance), at least 1280×720 pixels, and at most 2,000,000 bytes. Artificial enlargement is prohibited. Dimensions alone cannot prove an image was not upscaled; record provenance and reject detectable enlargement.
- Final lowercase `thumbnails/` directory contains exactly these THREE JPG or PNG image files, nothing else: no extra resolutions, fourth alternative, README/manifest/brief/source/preview/hidden file/subdirectory/symlink.
- Suggested names: `01_A.jpg`, `02_B.png`, `03_C.jpg`; names and per-image format choice are not additional owner constraints.
- Editing sources and internal preview/QA evidence stay OUTSIDE this folder. They are not extra public thumbnail versions; do not ship additional image formats/resolutions by default. Keep technical manifests in quality/ or package root.

## Editorial contract — all three required
1. Lock/read the actual episode title and source-supported content before thumbnail work. Read the paired title+thumbnail together.
2. Plan THREE genuinely different angles from THAT SAME episode: e.g. who paid, who bore risk, the surprising mechanism/outcome. These examples are not mandatory labels and not permission to invent a hook.
3. Each design must be relevant to the title and complementary, not simply repeat/paraphrase its promise or paste the whole title. Limited shared anchor words such as Enron are allowed when useful; complementarity is semantic, not a ban on every shared word.
4. Create a clear, honest curiosity hook: a supported question, contrast, tension or consequence that the episode actually explains. No irrelevant clickbait, fake documents/logos, invented amounts, unsupported fraud/theft/final-judgment claims or deceptive cash/risk paths. Preserve all existing source/graphics/legal qualifiers.
5. Different angle means a different editorial reason to click AND a meaningfully different visual concept; changing only color, crop, font or a word is not three concepts. Do not split one weak design into cosmetic duplicates to reach three.
6. Pair each with the actual locked title in a short external review note: angle, episode evidence/section, complementary information, hook/payoff, final image SHA256, and actual visual-review scope. Notes are not inside thumbnails/.

## Workflow integration
AI1 research/title stage: propose three supported angles and paired titles tied to episode evidence. Since the owner decision of 2026-11-19 (docs/DECISIONS.md), the agent makes the images itself — programmatic compositing over the episode's real period imagery with code-rendered text; the earlier owner-made (Nano Banana) arrangement is superseded. Inspect the ACTUAL files and internal 320×180/160×90 mobile previews for legibility, clipping, overlap, hierarchy and honest promise. Internal previews remain outside thumbnails/. If tools fail, provenance is unclear, or an angle has no evidence, report the specific limitation, not a fake PASS.

Run available technical validation on supplied images after copying and before any later authorized packaging. The historic `python run.py publish check` command is absent and must not be presented as a working route. A technical pass never proves native provenance, title complementarity, three different content angles, actual visual review or CTR. Those require separate evidence and editorial/visual review. Existing publication, source and independent-review gates remain separate and unchanged.

No automatic memory promise: load current PROJECT_MEMORY and this current policy in future sessions. No older instruction supersedes this current contract. No external-host installation is claimed.

## Actual integrated final publication pack command
The historic `python run.py publish pack` route and its former JPEG validator are absent, as noted above. Do not claim that command currently works or that it enforces this revised contract. A private offline draft step can validate supplied images, but cannot establish their provenance or grant publication approval. Existing publication and source gates remain unchanged.


## Three title alternatives (owner update)
Always provide exactly THREE distinct, source-supported video title alternatives plus one recommendation. Pair each title with its corresponding thumbnail as an honest, compelling complementary promise; when one upload title is selected, review it with each candidate thumbnail as well. Avoid duplicate wording, unsupported clickbait and guaranteed CTR claims. Three title alternatives and three thumbnail images are separate requirements; the actual upload still selects ONE title and ONE thumbnail. The current publishing-text gate enforces title count/duplicates, not click appeal or semantic complementarity.
