# fixtures_cap — programme item (i) specimens

`morgenthau-portrait-5000.jpg` — a real archival portrait
scan from Episode 13's sourcing set (the Morgenthau
portrait candidate, preserved in the episode working layer
under `scenes/sourcing/rejected/`), downscaled ONCE from
its original 8156x10254 to 3977x5000 (long edge 5000) so
the fixture's uncapped reference enumeration fits CI
memory while the image still exceeds the 4000 px
ingestion cap. The portrait's dominant face is the
agreement specimen for
`face_ingestion_cap_negative_tests.py`: capped-vs-native
box agreement was measured on this image's 5000 px and
6000 px forms and on the original 10008x7752 E13 Supreme
Court scan (whose uncapped enumeration is OOM-killed on
the production VM — the F19 defect the cap closes).
