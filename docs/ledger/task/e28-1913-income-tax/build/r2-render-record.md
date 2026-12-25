# E28 r2 render record (2026-12-25)

- Fix (all 4 reviewers fix-first on r1, systemic): every diagram/chart
  asset inset to 82% x 76% at x=9%, y=2% (safe margins, bottom 22%
  reserved for Own-work badge + chapter card); every diagram shot
  centred zoom 1.00 -> 1.15, no pan (static fails motion floor);
  $28M chart label lifted clear of its bar; d41 "$500,000" -> "$500K"
  (zeros+% false-face on composited stills). Script:
  build/fix_r2_diagrams.py. Episode content only, no tool edits.
- Stutter check 03:56 (236s): Groq ASR on r1 film 230-246s reads
  clean, no repeated/stuttered word ("The first Form 1040 covered
  income from March to December of 1913").
- Head: 4e9bc503 (episode/e28-1913-income-tax), pushed. Preflight
  core PASS exit 0, record sha256
  6a70aa3ba9328121a8e009f14d888e23c7f83166e124b8679473aaf4ac950f9d;
  endcard advisory FAIL only (stale catalogue NOT_NEXT_IN_QUEUE).
- Inputs: e28-r2-inputs-4e9bc503, zip sha256
  928c202d9e10c63b5da53c9d4abf8c55371dadd7c8cf673cc1cbca00cc332d80.
- GitHub Actions run 51785354102: plan + 6 render batches success;
  join conclusion failure (advisory gates, same pattern as r1);
  cleanup success, inputs prerelease deleted (404 verified).
  Run artifacts deleted after film download, verified count 0.
- Film: runtime/e28/render/film-r2/final.mp4
  sha256 dba539532758d9cb3e67e036256bf6b7f8145084294183967ea79b4da89b677b
  duration 574.315s, 1920x1080, 30fps, 736,038,787 bytes.
  Loudness on final file: -14.89 LUFS, TP -1.43 dBTP.
- Music: EBB - Density & Time (same mix as r1, REL -13.71 dB);
  no banned track, no SFX, no horn.
- Frames viewed from final file: 5s ONLY 1%, 218s exemption chart
  ($3,000/$4,000/$600 labels above bars, Single/Married/Typical wage
  x labels clear of Own-work badge), 350s revenue chart ($28M label
  clear of bar, 1913/1918 clear), 230/328/420/565/572s extracted
  (runtime/e28/render/frames-r2/). No left-edge clipping, no badge
  overlap on diagram/chart scenes.
- Proxy halves 480p (854x480), split 287.157s, source film sha above:
  part1 global 0-287.157, 287.167s, sha256
  1722ff62162b43d57fa9591a166a07e2c4df451f5ad9ac87bcb4dfb33357db05;
  part2 offset +287.157, 287.158s, sha256
  29de5003a72640ff99ea5bc2cdd0211e0ec3941db0d5069b3566ab20c2ff39db.
  Paths runtime/e28/render/proxy-r2/proxy-part{1,2}.mp4.
- No upload done. Ready for post-render 4-reviewer cold review.
