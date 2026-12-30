# Standout galaxies

Working scripts behind the "Standout Roman galaxies" page (2026-12-30): 10 mergers, 10 lenses, 10 oddballs, 5 ring or jellyfish galaxies and 5 ghostly ones. Not tested pipeline code.

Run everything from `outputs/standouts/` (create it first), for example `uv run python ../../analysis/standouts/footprints.py`.

| Step | Script | What it does |
|---|---|---|
| 1 | `inventory.py`, `footprints.py` | List every public mosaic, and the tiles MAST lists for the useful programs |
| 2 | `binstack.py 1061 f158,f106,f062 _054m53` | Average visits and shrink each tile by 2 |
| 3 | `ov.py 1061 f158,f106,f062 3 10` | Colour maps of a field, for looking through by eye |
| 4 | `hunt.py 1061 lens` or `lsb`, then `hsheet.py` | Search for blue arcs around red galaxies, or for faint broad glows |
| 5 | `nedq.py` | Published names and redshifts from NED |
| 6 | `final.py 1061` (each program) | Full-resolution cutouts of the chosen objects; positions are in this file |
| 7 | `perfilt.py`, `edges.py` | Is each feature in every filter, and does it follow a detector edge? |
| 8 | `page.py` (make a `page/` folder first) | Pictures, descriptions and the page |

Helpers: `rom.py` streams tiles, `stamp.py` finds the tiles behind a position, `draw.py` and `render.py` make pictures.

## What we learned

- **Two "obvious" mergers were chance line-ups.** Published redshifts showed it. Check distances before calling a pair a merger.
- **The arc search is weak.** Most of its top 120 in each field are spirals, stars or neighbours. It did find L4, L9 and L10, which are unconfirmed. It has not been scored against known lenses.
- **The faint-glow search mostly finds halos, star glare and background patches.** Its real finds were picked out by eye.
- **A star cluster can pose as a ghostly galaxy:** Arp-Madore 1.
- **The final choice was by eye.** It is not a complete census, and nobody has checked the interpretations.
