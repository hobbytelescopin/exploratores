# Plan: background steps between and inside tiles

*Proposed 2026-12-22. Not started; needs the owner's OK.*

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
