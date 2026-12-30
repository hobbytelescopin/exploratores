# Forty clear galaxies

Working scripts behind the [second page](https://claude.ai/artifact/1YrnGvrLn3jUqFPZMcFacR) (2026-12-30): 40 galaxies in any category, chosen for clarity, with extra face-on rings. Not tested pipeline code.

Run from `outputs/standouts/`, with the helpers on the path, for example `PYTHONPATH=../../analysis/standouts:../../analysis/clear40:../../analysis/taste uv run python ../../analysis/clear40/cats.py 0`. First run `inventory.py` and `footprints.py` in `analysis/standouts/`.

| Step | Script | What it does |
|---|---|---|
| 1 | `cats.py 0` to `cats.py 3` | Read the F158 catalogs of nine programs, keep sources over 12 square arcsec |
| 2 | `sel.py`, `tri.py`, `cut.py 1500 1020,1084,...` | Drop repeats and starlike sources, then cut out about 4,200 galaxies |
| 3 | `score.py`, `rank.py` | Rank by structure (light a smooth oval can't explain) and by rings (light that rises again outwards) |
| 4 | `short.py`, `short2.py`, `col.py` | The finalists, picked by eye, in colour. `short2.py` writes `col2_*.pkl` |
| 5 | `nedq2.py`, `zoom.py` | Published names and distances; the same object in each filter |
| 6 | `fam.py`, `skyfix.py`, `fampic.py` | M51, the Antennae, NGC 1433: join tiles, level the sky, make pictures |
| 7 | `final2.py`, `page2.py` | Final pictures, crispness, and the page |

## What we learned

- **Start from the catalogs.** They list size and position for every source, so there is no need to look through whole maps.
- **The ranking works.** Spirals, bars, rings and mergers rise to the top. Star spikes do too, so a person still has to look.
- **The preview images are too saturated** to judge shapes.
- **The public bucket lags behind MAST.** M51 and the Antennae were listed as public but missing from the bucket. MAST's own download address streams them (`mast:` keys in `rom.py`).
- **Two possible lenses, both unconfirmed:** 78 (266.4731, 73.6712; F158 only) and 79 (264.4032, 72.9627; knots seen in four filters). Checked in NED only.
- **41 looks like a collision ring** (206.4689, 49.8391), but the ring has no measured distance.
- **Not checked:** persistence, and detector edges around most objects.
