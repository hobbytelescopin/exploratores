# Gallery: 20 galaxies near Fornax A

Working scripts for the first gallery (2026-12-30). Run from the repo root, in number order. First run `analysis/fornax_a/05_first_galaxy_selection.py`, which fetches the catalogs.

| Script | Does |
|---|---|
| `01_shortlist.py` | Joins catalog pieces whose outlines touch, sums their light |
| `01b_star_check.py` | Tests `looks_like_bright_star` against labels made by eye |
| `02_cutouts.py` | Cutouts of the 20 picks in F062, F158 and F213 (54 mosaics) |
| `03_gallery.py` | Colour pictures and a table of slopes, edges, seams and bad pixels |
| `05_false_alarms.py` | Star spikes, starlike centres and afterglow. Needs `stars.py` and `persistence.py` from the false-alarms branch, not merged here yet. |
| `06_galaxy_13.py` | Wider look at favourite 13, and a test of its faint bridge |
| `04_page.py` | The gallery page, from `page_template.html` |

Results and limits: `docs/gallery-rollup.md`.
