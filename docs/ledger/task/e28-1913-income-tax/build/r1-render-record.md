# E28 r1 render record (2026-12-25)

- Title: The 1% Tax That Was Never Meant for You; thumbnail ONLY 1%
  (interim 1280x720, viewed, sha256 f51a6027918bc69ac507464b6bcd398b80df534bbcdaf64a814908206441b463);
  EndCard NEXT / BONUS ARMY.
- Head: 1f124cb6 (episode/e28-1913-income-tax). Preflight core PASS
  exit 0, record sha256 3fba5900dcafebd6f3a548c7dd4c4232652928a55228be4419025a1607f3c832.
  Layers PASS except endcard advisory FAIL (stale catalogue
  NOT_NEXT_IN_QUEUE) and motion_checklist advisory.
- Inputs: e28-r1-inputs-1f124cb6, zip sha256
  46c9b1f7b064769ca712a3507ba1d43229699bcf0a7d6a7c65c43327770e9904.
- GitHub Actions run 51768518197: plan + 6 render batches success;
  join conclusion failure on advisory centre_content gates (dark
  diagram cards) only; determinism 85/85 matched; film artifact
  produced. Run artifacts deleted, verified count 0. Inputs
  prerelease deleted by workflow cleanup, verified absent.
- Film: runtime/e28/render/film-r1/final.mp4
  sha256 1a950e5b96f411699009faa65614e64e4a0e9d32b02e80d67dda256af0d74f34
  duration 574.315s, 1920x1080, 30fps, 736,749,619 bytes.
  Loudness on final file: -14.89 LUFS, TP -1.43 dBTP.
- Music: EBB - Density & Time (allowed; no banned track, no SFX,
  no horn). Mix REL -13.71 dB, -14.88 LUFS, TP -1.58 on mix WAV
  sha256 173ec036083ca082f316f01fb14e60bf6d359290f0a071503a968543925f1ef8.
- Narration master 569.29s, mp3 sha256
  2a8ecd60daf7ed248de693914702bc9e276e70ca43c050031501a0022f760543;
  one TTS attempt succeeded, ASR zero prompt-leak.
- Frames viewed from final file: 5s ONLY 1% hook, 180s portrait,
  420s workers WHO PAID, 572s EndCard NEXT/BONUS ARMY
  (runtime/e28/render/frames-r1/f-{5,60,180,260,309,420,520,565,572}.jpg).
- Proxy halves 480p (854x480), split 287.157s, source film sha above:
  part1 global 0-287.157, 287.167s, sha256
  60cc0c5daa3c8057b984eea5880671c3553c1709e993c9f723848245522cf9c7;
  part2 offset +287.157, 287.158s, sha256
  081513626a7f069cb1202b11671fe2c38771adc88585ed9b7edf86f8b20cb60c.
  Paths runtime/e28/render/proxy-r1/proxy-part{1,2}.mp4.
- Open defects/advisories: centre_content dark-card advisories in
  join; endcard catalogue advisory; motion_checklist advisory
  (no chapter map, same-template run, no animated shots); ASR
  residual recognitions Houle/Mary/Pollack/Brasheber/Rummel
  (spoken wording verified correct for fell/full/Hull/written);
  several period photos loosely illustrative; diagram card text
  near left edge under camera zoom. No upload done.
