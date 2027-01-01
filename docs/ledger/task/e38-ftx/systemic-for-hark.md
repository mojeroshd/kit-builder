# E38 Pass 1 systemic defects for Hark (not patched in episode)

Logged 2027-01-01 from youtube-documentary-qa Pass 1 (540p rebuild).
Episode fixes applied only to [FIXABLE IN CUT] P0 + top-3 P1 items.

- SlopeChart2/DualLineChart2: equal starting values overlap labels and
  endpoint series names can be unreadable/absent (00:25, 06:14 class).
- ShareDonut2: template sums unlike quantities into a centre total
  (valuation + cash raised = $32.4B, 00:57) and encourages redundant
  donut reuse for non-share data (01:10, 08:16 class). Needs a
  same-whole guard / sum validation in the template or validator.
- UnitGrid2: single waffle plate sits off-centre in 16:9 and cells
  read blank before reveal (waffle-centre P1 class).
- AnimatedLineChart: derived "years remaining" style points can drift
  from the spoken sentence value (08:33 affirmed-23 class); needs
  claim-bound point validation against narration.
- QuoteCard excerpt: bottom source credit can contradict the
  attribution date (tweet reproduced in a later filing, 04:10 class).
