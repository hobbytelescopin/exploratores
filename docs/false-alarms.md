# False-alarm checks: saturated stars, spikes, persistence

*Measured 2026-12-30 on the 40 F158 tiles around Fornax A (program 1060, calibration of 2026-12-05). Every number is printed by `analysis/false_alarms/01_measure.py`, except where a source is linked. Concept: `notebooks/learn/04_false_alarms.ipynb`.*

The mosaics carry no quality-flag array. Their header shows `propagate_dq: False`, so none of these problems is marked by the archive. We work them out from what is there.

| Check | How it works | Result | Control |
|---|---|---|---|
| **Saturated stars** `stars.saturated_stars` | A hole in the number of exposures per pixel, with a rim over 50 times brighter than the sky | 28 stars in 40 tiles | Holes without a bright rim are ignored |
| **Star or galaxy** `stars.count_spikes`, `star_flag` | Counts how many of the 12 spikes stand out; 10 or more means starlike | Compact objects called starlike: 125 of 125 at mag 14 to 17, 93 of 98 at 17 to 18, 71 of 106 at 18 to 19. Extended objects: 2 of 400 | Pattern turned 17°: 0 called starlike |
| **Features on spikes** `stars.spike_mask` | Predicts where each star's spikes are brighter than the noise | 686 thin, extended catalog entries lie on spikes | 11 on the same mask turned 17° |
| **Persistence** `persistence.find_ghosts` | Works out from the header where a detector pixel looked after a star filled it | Smudge of 0.0059 ± 0.0009 MJy/sr under 3 minutes after the star (63 places) | 0.0007 ± 0.0005 with time reversed (92 places) |

## What this means

- **Spikes are the big one.** The archive's catalog lists hundreds of spike pieces as long, thin, extended objects. A search for unusual shapes would have put them near the top.
- **Persistence is real but faint** here: about 26.0 AB mag per square arcsecond. It matters for faint smudges and tidal features, not for bright galaxies. It is gone, as far as we can measure, in the 12 to 18 minute group. No place has a shortest delay between 3 and 12 minutes, so we can't say when it fades in between.
- STScI's documentation agrees that persistence isn't corrected in prompt products, fades to the background in about 1 to 5 minutes, and differs about fivefold between detectors ([Non-ideal detector effects](https://roman-docs.stsci.edu/roman-instruments/the-wide-field-instrument/wfi-detectors/non-ideal-detector-effects)).

## Limits

- **Flags, not verdicts.** The two extended objects called starlike look by eye like round galaxies with bright, unresolved centres. Real galaxies crossed by a spike are flagged too.
- **Fainter stars get through.** Beyond about mag 18 the spikes sink into the noise. Those need the catalog's size measurements.
- **The threshold of 10 and the spike distances (40 to 66 pixels) were chosen on 14 of these same 40 tiles.** They need a test on another field.
- **One field, one telescope roll.** A mosaic that mixes rolls has more than 12 lines, and `measure_spikes` is not built for that.
- **Only saturated stars get a spike mask and a persistence prediction.** Fainter stars have short spikes that are not masked.
- **Persistence strength is not predicted.** Checking a single smudge needs the individual exposures, in the Nexus: the smudge should be in one or two exposures and missing from the rest.
- **Unexplained:** very bright stars show a fainter pair of lines near 2° and 182°, between the spikes. They are not masked.
- The spike pattern and saturation were also tried in F062 and F213 on six tiles. The angles agreed within about 0.5°. That run is not in the script.
