# Publication-Ready LaTeX Manuscript — Gaia DR4 Frontiers Program (2026-12-07)

## Contents
- `gaia_dr4_frontiers_20261207.tex` — Complete two-column journal manuscript synthesizing all 6 cryptographically locked, dual-audited phases.
- `references.bib` — Complete BibTeX bibliography (Gaia DR3/DR4 astrometry, Lindegren+2021, El-Badry+2021, Flesch 2023 Milliquas, Riess+2021/2022, Groenewegen 2021, Stassun & Torres 2016, Halbwachs+2023, Holl+2023, Chiavassa+2011/2018, Banik+2024, Chae 2023).
- Referenced figures live in `../figures/`:
  - `fig_p6_1_v3_7th_holdout_and_followup.png`
  - `fig_p6_2_blue_bridge_zp_resolution.png`

## Build Instructions (Local TeX Live / MiKTeX or Overleaf)
```bash
cd manuscript
pdflatex gaia_dr4_frontiers_20261207.tex
bibtex gaia_dr4_frontiers_20261207
pdflatex gaia_dr4_frontiers_20261207.tex
pdflatex gaia_dr4_frontiers_20261207.tex
```
*(No local `pdflatex`/`xelatex`/`tectonic` binary is installed on this Windows host; upload `gaia_dr4_frontiers_20261207.tex`, `references.bib`, and `../figures/fig_p6_*.png` to Overleaf or compile on any machine with TeX Live/MiKTeX.)*
