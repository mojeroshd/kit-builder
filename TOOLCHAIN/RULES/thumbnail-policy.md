> **Superseded/missing — publication commands only.** The documented `publishing.py`, `thumbnail_contract.py` and EP2 publication example are absent from the current checkout and private release catalog; the old pack/check commands cannot be treated as available. See [publication draft and next-step backlog](../../docs/ledger/task/silver-publication-package.md). Image and editorial requirements below remain requirements, not a working implementation.

# Mandatory thumbnail contract — THUMBNAILS-3-JPG-1920-v1.0

## Authority and scope
Explicit owner instruction in this session. Mandatory for every future video from now on, irrespective of episode/topic; no 1/2-thumbnail default. This integrated current-source contract takes precedence over older thumbnail-count,1280x720,PNG/multi-format and mixed-folder instructions. Prior handoffs are not bundled or automatically rebuilt. Does not authorize public upload, spending, audio/video edits or any other production gate waiver.

## Final deliverable — exact contract
- Exactly THREE final thumbnails per video.
- Each is a genuine decodable JPEG with filename extension .jpg and native delivered dimensions exactly1920x1080 pixels (16:9). Render at this resolution; do not deliver upscaled1280 substitutes.
- Final lowercase `thumbnails/` directory contains exactly these THREE image files, nothing else: no PNG/WebP, no extra resolutions, no fourth alternative, no README/manifest/brief/source/preview/hidden file/subdirectory/symlink.
- Suggested names:01_A.jpg,02_B.jpg,03_C.jpg. Names are recommendations, not an additional owner constraint.
- Editing sources and internal preview/QA evidence stay OUTSIDE this folder. They are not extra public thumbnail versions; do not ship additional image formats/resolutions by default. Keep technical manifests in quality/ or package root.

## Editorial contract — all three required
1. Lock/read the actual episode title and source-supported content before thumbnail work. Read the paired title+thumbnail together.
2. Plan THREE genuinely different angles from THAT SAME episode: e.g. who paid, who bore risk, the surprising mechanism/outcome. These examples are not mandatory labels and not permission to invent a hook.
3. Each design must be relevant to the title and complementary, not simply repeat/paraphrase its promise or paste the whole title. Limited shared anchor words such as Enron are allowed when useful; complementarity is semantic, not a ban on every shared word.
4. Create a clear, honest curiosity hook: a supported question, contrast, tension or consequence that the episode actually explains. No irrelevant clickbait, fake documents/logos, invented amounts, unsupported fraud/theft/final-judgment claims or deceptive cash/risk paths. Preserve all existing source/graphics/legal qualifiers.
5. Different angle means a different editorial reason to click AND a meaningfully different visual concept; changing only color, crop, font or a word is not three concepts. Do not split one weak design into cosmetic duplicates to reach three.
6. Pair each with the actual locked title in a short external review note: angle, episode evidence/section, complementary information, hook/payoff, final image SHA256, and actual visual-review scope. Notes are not inside thumbnails/.

## Workflow integration
AI1 research/title stage: propose three supported angles tied to the current title and episode evidence. AI2 production/publication stage: make three final JPEGs, not briefs alone; inspect ACTUAL final native-resolution JPEGs and internal320x180/160x90 mobile previews for legibility, clipping, overlap, hierarchy and honest promise. Internal preview files remain outside thumbnails/. If tools fail or an angle has no evidence, stop the thumbnail handoff and report the specific blocker, not a fake PASS.

Run technical validation AFTER all packaging/copying as well as before packaging:
`python run.py publish check /path/to/PUBLICATION --report /path/to/quality/THUMBNAIL_TECHNICAL_CHECK.json`
Exit0 = technical folder/image checks only. Exit3 = do not label this thumbnail output contract complete; fix the listed defects. Technical PASS never proves title complementarity, three different content angles, a strong hook, actual visual review or CTR. Those require the external editorial/visual review note. Existing formal publication/source/independent-review gates remain separate and unchanged.

No automatic memory promise: load current PROJECT_MEMORY and this current policy in future sessions. No older instruction supersedes this current contract. No external-host installation is claimed.

## Actual integrated final publication pack command
`python run.py publish pack /path/to/PUBLICATION --out /path/outside/PUBLICATION.zip` validates all3 real JPEGs and a title/image-bound editorial review, reruns the existing publishing-script gate, then creates a ZIP atomically from explicit safe allowlisted members. No skip flag. `check.py pack` is the planning-text/spec gate only, NOT a final image package builder. Missing data blocks final packing. Both role exports include the policy and thumbnail validator; AI2 also includes publishing.py and uses it directly via `python publishing.py pack ...`. No sidecar overlay installation required.


## Three title alternatives (owner update)
Always provide exactly THREE distinct, source-supported video title alternatives plus one recommendation. Pair the recommended title with each thumbnail as an honest, compelling complementary promise; avoid duplicate wording, unsupported clickbait and guaranteed CTR claims. Three title alternatives and three thumbnail images are separate requirements; the actual upload still selects ONE title and ONE thumbnail. The current publishing-text gate enforces title count/duplicates, not click appeal or semantic complementarity.
