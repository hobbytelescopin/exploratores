# Gallery roll-up: did artifacts matter?

*2026-12-30.* The 20 galaxies are numbered as on the gallery page. Numbers come from `analysis/gallery/`.

## Choosing them

- The first rule plus a minimum outline size (0.3 square arcsec) passes 546 catalog entries, which become **297 objects** once touching pieces are joined. The largest single galaxy had been 45 entries.
- Of the 60 brightest objects, **10 were saturated stars** and 50 were galaxies, by eye. `looks_like_bright_star` agrees on all 60, but its limit was chosen on the same 60, so it needs a fresh test.
- The 20 were picked by eye for variety. They are not a fair sample.

## What affected them

| Problem | Galaxies | Effect |
|---|---|---|
| Background slope above 25% of the light at the galaxy's rim, in the worst filter | 2 of 20 (16, 17) | Faint outskirts not reliable. The typical (median) worst case is 12%. |
| Detector edges across the galaxy (over 10%, or 1.5 times chance) | 5 (7, 10, 12, 17, 18) | No visible step in the pictures. The tails of 18 do not follow the edges. |
| Tile seams | 1 (20) | Largest step 0.0148 MJy/sr, in F213 |
| Negative pixels | 1 (1) | 6 pixels |
| Straight streaks, by eye | 3 (2, 7, 20) | On 7 it crosses the end of the outer arm, where a star spike is predicted. Those on 2 and 20 match no spike of the 28 saturated stars searched: cause unknown. |
| Predicted spikes over the galaxy (brighter than a third of the pixel noise) | 2 (5, 7) | The predicted band covers 45% and 44% of them. On 5 it is faint and was missed by eye. |
| Star spikes in the frame, by eye | 1 (4) | Corner only |
| Persistence, from those 28 stars | 0 | One possible place in the frame of 1, off the galaxy |
| Starlike centre (`star_flag`) | 0 | |

**Reading:** for bright galaxies, slopes and edges rarely matter, which supports leaving those corrections parked. Spikes and streaks matter more. The checks in `stars.py` find spikes from saturated stars, but two streaks remain unexplained.

## Limits of the pictures

- Filters blur light by different amounts and this is not corrected. It probably causes the small coloured rings around bright centres.
- Interpretations on the page are guesses by eye, with no source and no cross-match.
