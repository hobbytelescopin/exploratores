# Plan: background steps between and inside tiles

*Approved 2026-12-22. Problem A fixed 2026-12-23. Problems B and C are open.*

**B and C are parked (2026-12-23, owner's decision).** Edges are flagged in every cutout instead, and their size is tracked in `docs/qc/edge-history.csv`. See `docs/decisions.md`.

## Status

| Problem | State |
|---|---|
| A. Steps between tiles | **Fixed**, as an option in `make_cutout(background=...)` |
| B. Steps inside tiles, along detector edges | Open. Needs the L2 exposures. |
| C. Broad slopes and the true sky level | Open. Fixing A makes C more visible. |

**A, measured on real data** (units of 0.0001 MJy/sr, target 1):

| Where | Largest step before | After |
|---|---|---|
| F158, core | 24 | 0.3 |
| F213, core | 261 | 0.6 |
| F062, core | 56 | 1.3 |
| F146, core | 49 | 1.4 |
| F213, 10′ from the core | 299 | 0.6 |

F062 and F146 miss the target slightly. In simulated exposures, a planted loop at 29 mag/arcsec² keeps its brightness to within 1%.

**The side effect (C).** Joining every tile consistently turns sharp steps into broad slopes. Across the outer tiles, the spread in typical level (including any galaxy light) goes from 140 to 273 in F062 and from 826 to 1045 in F213. It hardly changes in F158 and F146. These slopes are smooth and have no straight edges, but corrected images must not be used for absolute brightness until C is done. That is why the correction is off by default.

## Plan for what is left

**C. Slopes and the true zero**
1. Mask the galaxy, stars and small galaxies across the whole field.
2. Fit one smooth surface to the blank sky, stiff enough that it can't bend around a loop.
3. Subtract it, then check with planted loops of several sizes, including one as large as L5.

It needs all 128 tiles per filter (about 13 GB), so it runs in the Nexus.

**B. Detector edges**
1. Take pairs of L2 exposures that cover the same sky with different detectors.
2. Plot one against the other. They should fall on a straight line: its slope is the difference in sensitivity, and its offset is the difference in background. Fornax A helps here, because it gives a wide range of brightness in every pair.
3. Check whether each detector shows the same sensitivity in the other fields of program 1060's dataset. If it does, it is calibration. If not, it is something about this field.
4. Apply one factor and one offset per exposure, and remeasure the edges with controls.

About 76 exposures touch the four core tiles in F158 (16 GB), and 152 in F062 (33 GB). This also runs in the Nexus.

Each part gets its own short teaching notebook first (rule 6).

## Where we are

There are **two** problems, and they need different fixes. Measured on the four tiles around NGC 1316's core, in units of 0.0001 MJy/sr (the target is 1):

**A. Steps between tiles: understood, and fixable from the headers.** The header levels, applied pixel by pixel, predict the steps almost exactly.

| Filter | Largest median step | Worst 250-pixel segment left after prediction |
|---|---|---|
| F062 | 39 | 1.3 |
| F146 | 38 | 0.9 |
| F158 | 24 | 0.6 |
| F213 | 261 | 0.8 |

Three filters meet the target. F062 just misses it at one tile edge.

**B. Steps inside tiles: real, larger, and not fixed by step 2.**
- The straight diagonal edges in the colour maps follow the outlines of individual exposures. Following 6 of them gives colour steps 3 to 5 times larger than control lines placed where no outline runs.
- **Corrected 2026-12-23:** we first called these "mostly background." A closer fit, splitting each step into a fixed amount and a fixed percentage and comparing three filters, shows both:
  - **F158 has a fixed-amount step** of about 0.004 MJy/sr (about 26.5 mag/arcsec²) on three of the five edges measured. It shows up with opposite signs in F062−F158 and F158−F213, and vanishes in F062−F213, which points to F158.
  - **F062 has a percentage step** of about 3% on two of the five edges. It shows up in both colours that use F062 and not in F158−F213.
  - The evidence is moderate. A few control lines reach about 2%, so the quoted fit errors are too small.
- Giving each exposure one agreed level barely changes these steps.
- In six F158 tiles farther out, a fit for fixed-amount steps did no better than a deliberately wrong control. So the F158 problem may be worst near the galaxy. The cause is unknown.

### What causes each one

| Problem | Cause | Status |
|---|---|---|
| A. Between tiles | The pipeline's `match` method finds one correction per image from overlaps ([romancal docs](https://roman-pipeline.readthedocs.io/en/latest/roman/skymatch/description.html)). It was run separately for each tile. | Verified for these tiles |
| B. Percentage, F062 | Detectors not yet calibrated to exactly the same sensitivity. STScI reports ice on the detectors during commissioning, with sensitivity that varies by wavelength and position ([considerations page](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/commissioning-data-considerations)). | **Assumed**; a candidate |
| B. Fixed amount, F158 | One number per exposure can't describe a background that slopes or is disturbed near a bright galaxy. | **Assumed**; a candidate |

STScI's considerations page doesn't mention seams or detector edges.

**What this changes:** step 3 below fixes A only. B needs two corrections: a sensitivity factor per detector and an offset per exposure. Both are easiest to measure on the individual L2 exposures, before stacking, so the Nexus is the likely place for it.

## Problem

Fornax A's faintest loops are about 29 to 30 mag/arcsec² (visible light). The background steps where tiles meet are about 27 to 29.4 in F158, and larger in F213. Until they are fixed, a straight edge can look like a feature and a faint loop can be lost.

**Cause (verified in F158):** the archive matches exposures to each other separately for every tile, so one exposure gets a different background level in each tile it touches.

## Target, set before starting

Every remaining step at a tile or detector edge is below **0.0001 MJy/sr**, about 30.5 mag/arcsec². That is fainter than the faintest listed loop.

## Steps

1. **Measure first.** Record the steps at tile edges and at detector edges, in all four filters. Confirm that the diagonal edges really are detector outlines.
2. **Give each exposure one level.** Collect the levels from every tile's header and solve for the single best level per exposure, by least squares. This needs headers only, about 5 MB per tile.
3. **Correct the pixels.** Each file records which exposures made each pixel (`context`). Use it to work out how far each pixel is from the agreed level, and subtract that. No raw exposures are needed.
4. **Prove it worked, and did no harm.**
   - Remeasure the steps against the target.
   - Plant a fake loop at 29 mag/arcsec² and check that it survives with the right brightness.
   - Keep the original pixels available, and record the correction in every cutout.
5. **Fallback:** if the target isn't met, rebuild one large mosaic in the Nexus from the L2 exposures, matching backgrounds once across the whole field.

Before step 3, rule 6 applies: a short teaching notebook on backgrounds.

## Known limits

- The files don't store each exposure's weight per pixel, so step 3 assumes equal weights. Step 4 shows whether that is good enough.
- This fixes constant offsets only. Smooth gradients, such as stray light across a detector, would remain.
- Some outer tiles (`048m38...`) belong to a different pixel grid, so covering the giant loop L5 may need resampling.
