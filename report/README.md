# Report

Final report uses the CVPR LaTeX template (4–8 pages): https://github.com/cvpr-org/author-kit

Drop the template here; cite from `../docs/references.bib`.

## Skeleton (2026-12-12)

- `main.tex` + `sec/*.tex`: section headings with `% TODO` notes and red `\TODO{}` markers (no prose).
- `tables/results_main.tex`, `sfm_stats.tex`, `shift_corrected.tex`: generated from `results/*.csv`; regenerate rather than hand-edit.
- `tables/scenes.tex`, `frontends.tex`, `meza_comparison.tex`: hand-filled; verify Meza numbers against the PDF.
- `figures/`: render strips and scene thumbnails cut from `outputs/*/splat/renders`, plus the camera plot.
- Overleaf: upload `report_overleaf.zip` via New Project → Upload Project. Compiler: pdfLaTeX.
