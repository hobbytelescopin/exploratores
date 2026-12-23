# NGC 1316 (Fornax A): known features for the known-answer test

*Researched 2026-12-22. Groundwork for milestone M2 ("pipeline recovers Fornax A's known features end to end").*

Status marks:
- **Sourced:** stated in the cited paper. Section numbers are given.
- **Computed:** printed by code that ran (MAST queries or unit conversions).
- **Assumed:** not checked yet.

## Sources

- **[I17]** Iodice et al. 2017, *The Fornax Deep Survey with VST. II. Fornax A: a two-phase assembly caught in the act*, ApJ 839, 21. [arXiv:1703.07989](https://arxiv.org/abs/1703.07989). Deep VST imaging (g, r, i bands) to μg ≈ 31 mag/arcsec². **This is the main reference.**
- **[S19]** Serra et al. 2019, *Neutral hydrogen gas within and around NGC 1316*, A&A. [arXiv:1907.08265](https://arxiv.org/abs/1907.08265). Radio map of hydrogen gas. It links gas tails to optical features L5 and L9.
- **[S80]** Schweizer 1980, ApJ 237, 303. The original photographic study that named loops L1–L4. *Not read directly; cited through I17 and S19.*

Our reading covered the first ~40% of each paper word for word. Later sections came through as summaries, and anything from those parts is marked below.

## Scale

| Fact | Status |
|---|---|
| I17 adopts D = 20.8 ± 0.5 Mpc, so 101 pc/arcsec = **6.06 kpc per arcmin** | Sourced (I17 §I); computed (conversion) |
| S19 adopts 20 Mpc, so 1′ = 5.8 kpc | Sourced (S19 §1, footnote 1) |
| Brightness profile traced to **33′ (~200 kpc)** radius, down to μg ≈ 31 and μr ≈ 29 mag/arcsec² | Sourced (I17 abstract) |
| The inner spheroid gives way to the outer envelope at 5.5′ (~33 kpc) | Sourced (I17 abstract, Fig. 4) |

**Surface brightness** (μ, in mag/arcsec²) measures how faint the light is per patch of sky. The magnitude scale runs backwards: each +2.5 means 10× fainter. The night sky at a dark site is about 22 mag/arcsec² in visible light (a textbook value; **assumed**, not checked). Features at 29–30 would then be about 630–1600× fainter than the sky glow around them (computed). That is why they need long exposures and careful sky subtraction.

## Feature list

Distances are measured from the galaxy centre. In the Notes column, "new in I17" means first found in that paper.

| Feature | Type | Where | Size / distance | Brightness | First seen | Status |
|---|---|---|---|---|---|---|
| **L1** | loop | south | not given in text read | "one of the most luminous" substructures | S80 | Sourced (I17 §II) |
| **L2** | loop | east | not given | — | S80 | Sourced (I17 §II) |
| L3, L4 | loops | not given in text read | — | — | S80 | Sourced (I17 Fig. 2 caption) |
| **L5** | giant loop | south-west | out to **0.44° ≈ 26′ ≈ 160 kpc** | knots and filaments at μr ≈ 29–30 | S80 plates; confirmed by I17 | Sourced (I17 §IV.1); 26′ computed |
| L6 | arc | north-west, from the west edge of L1 | not given | μg ≈ 29–30 | new in I17 | Sourced (I17 §IV.1) |
| L7, L8 | faint loops | north to north-west of the envelope | not given | faint | new in I17 | Sourced (I17 §IV.1) |
| **L9** | faint loop | north-west, bends east | **15′ ≈ 91 kpc** extent | fainter than L5's knots | named in I17 | Sourced (I17 §IV.1; S19 §3.3) |
| Plume | plume | north-west | ~2′ (~12 kpc) long | blue (g−r ≈ 0.6 at its edge) | S80 | Sourced (I17 §IV.2) |
| Blue tail | tail | north of the plume | not given | colours like the plume | — | Sourced (I17 §IV.2) |
| φ-shape | structure | south of the nucleus | not given | bluer (g−r ≈ 0.68) | Richtler et al. | Sourced (I17 §IV.2) |
| Y-shape | probably patchy dust | 4.6′ south-west | — | — | — | Sourced (I17 §IV.2) |
| Sharp boundaries | edges | south to south-east side | — | — | S80 | Sourced (I17 §II, Fig. 2) |
| Dust lanes / spiral | dust | inner 3′ | — | — | — | Sourced (I17 §IV.2) |
| SH2 | ring of ~100-Myr-old star clusters | south of the centre | — | — | S80; Richtler et al. | Sourced (S19 §3.2) |

**Companion NGC 1317** is 6.30′ from NGC 1316, computed from the I17 Table 1 coordinates. Our MAST name lookup gave 6.29′ on 2026-12-22. I17 §IV.2 says NGC 1317's spiral is unperturbed, so "an interaction between them can be reasonably excluded." **A known-answer pass must not report tidal damage in NGC 1317.** That makes it a useful negative test: a feature that must *not* be found.

**"Shells":** the brief calls NGC 1316's features "shells," but in the parts we read, I17 and S19 describe **loops, arcs, tails and a plume**, not shells. A shell is a sharp-edged arc that wraps around the galaxy, usually from a small galaxy falling in nearly head-on. A loop is a broader, open stream. The summarised part of I17 may mention shells; not verified.

## Does Roman's data cover these features?

*Computed 2026-12-22.* We searched for F158 tiles of program 1060 around the centre and around four points offset 30′ to the N, E, S and W, then combined the results. One MAST search can cover at most a 30′ radius.

| Fact | Status |
|---|---|
| Program 1060 has 128 F158 tiles around NGC 1316. Their centres span about 55′ east–west by 66′ north–south. | Computed |
| The galaxy sits roughly centred east–west. From the galaxy, the outermost tile centres are 26′ west, 29′ east, 29′ north and 37′ south. Tiles add about 2.3′ beyond their centres. | Computed |
| **Depth falls with distance.** The median of each tile's deepest-pixel exposure (`max_exposure_time`) is 6489 s within 20′, 3605 s at 20–30′ and 1442 s beyond 30′. | Computed |
| So everything within ~20′ (L1–L4, L6–L9, plume, φ-shape, NGC 1317) is in the deepest part of the data. **L5, out to 26′ south-west, falls where the exposure is about half.** | Computed (coverage); feature positions from I17 |
| Whether Roman's ~1.8 h (F158) is deep enough to see 29–30 mag/arcsec² features | **Open.** VST reached μg ≈ 31 with ground-based imaging. Roman sees in the infrared with a different sky background. Expect the faintest loops (L5 knots, L6–L9) to be hardest. |
| `max_exposure_time` is the deepest pixel in a tile, not a typical one | **Assumed** reading of the field; typical depth could be lower |

**Correction, 2026-12-23:** reading I17 §VI and Fig. 10 directly shows that it does describe two "shell-like features" west of the centre, at about 2.7′ and 3.5′. The paragraph above predates that.

## Positions

*Added 2026-12-23.* Read by eye from I17 Fig. 2 and Fig. 10, then converted to arcminutes from the galaxy's centre. Expect errors of a few tenths of an arcminute. Fig. 2's scale was checked against the known positions of NGC 1316 and NGC 1317 (both within 0.1′). Fig. 10's was checked against distances in the text (O1 at 1.6′, shells at 2.7′ and 3.5′; ours are 1.7′, 2.6′ and 3.4′).

| Feature | Where (arcmin from the centre) | Distance | In the four central tiles? |
|---|---|---|---|
| Plume | centre 2.2 W, 2.2 N; about 3.3′ long as outlined in Fig. 10 | 3.1′ | yes |
| Inner and outer shell | 2.4 W, 0.9 N and 3.2 W, 0.8 N | 2.6′ and 3.4′ | yes |
| O1 | 0.4 W, 1.6 S | 1.7′ | yes |
| L1 | band from 1 W, 5.5 S to 9 W, 0 N | 5.5′ to 9′ | no |
| L2 | arc centred near 9 E, 0 N | 7.5′ to 10′ | no |
| L4 | arc near 6 E, 1 S | 5.6′ to 6.3′ | no |
| Sharp boundaries | from 3.6 E, 7.6 S to 6.6 W, 6.5 S | 7.7′ to 9.3′ | no |

**L1 and L2 are not bright inner features,** as the list below assumed. In Fig. 2 the light there is very roughly 27 to 28.5 mag/arcsec² in g (read by eye). They stay "must find," but expect them to be hard.

## Results so far

| Feature | Test | Result |
|---|---|---|
| Dust lanes | Light lost falls with wavelength (`notebooks/learn/02_colour.ipynb`) | **Found** |
| Plume, extra light | Compared with the smooth galaxy at the published position: +43% in F062, +36% in F158. The same region at 29 other angles never exceeds +10%. It is no more on edges than chance (6% and 6%). Holds with and without the seam correction. | **Found** |
| Plume, bluer colour | Bluer than most control angles, but its close neighbours are nearly as blue, and the order changes with the seam correction | **Not shown** |
| Shells | Extra light near both positions, by eye only | Not tested yet |
| O1 | +2%, within the control range of −6% to +6% | **Not detected by this test**, though a patch is visible by eye |
| **L1** | Extra light at the published position, F146, F158 and F062, against 24 to 26 other positions | **Found.** First of all positions in all three filters |
| **L2** | Same planned test | **Mixed.** First in F158 (narrowly), 6th in F146, 14th in F062 |
| L2, second measure | Brighter than its immediate surroundings, just inside and outside | First of about 30 in all three filters. This measure was added while testing, not planned, so L2 counts as **likely, not a clean pass** |
| Sharp boundaries | A sudden fall in brightness at the published line | **Not settled.** The south-west line has a fall of about 30% exactly in place in all three filters, not along detector edges. But 3 to 7 of about 29 other positions fall as steeply. |
| NGC 1317 undisturbed | Lopsidedness of its own light | **Not settled.** The test measured 12% to 13%, but light from NGC 1316 leaks into it, so the number means nothing yet |

*Wide map: 40 tiles per filter, made in the Nexus on 2026-12-23.* One change was made after a first run: the fitted galaxy model did not reach L2, so it was replaced by the typical light at each distance, for every filter and feature alike.

**Why L2 is mixed:** the background slopes across the field (problem C in `seams-plan.md`). From the south-east to the north-west corner it rises by about 0.025 MJy/sr in F062, as much as L2's own light, and by 0.010 in F158. The filter with the flattest background is the one where L2 passes. That fits, but isn't proof.

## Scope for the known-answer test

Approved by the owner on 2026-12-22, to be refined as results come in.

1. **Tier 1, must find (bright, inner, < ~10′):** L1, L2, the north-west plume, the dust lanes and the sharp boundaries. Also NGC 1317 with **no** tidal features. If the pipeline misses these, it's broken.
2. **Tier 2, should find (faint, ≤ ~20′, deepest data):** L3, L4, L6–L9. A miss here should be reported with the depth we reached, not hidden (rule 5).
3. **Tier 3, stretch (≤ 26′, shallower data):** L5. Finding it would show the faint end works. Missing it may just mean Roman's data isn't deep enough there.

**Sky area needed:** a ~30′ radius around NGC 1316 covers every listed feature. That's the 128 F158 tiles found, about 65 GB per filter at 507 MB per tile (computed), and four filters. Streaming metadata is cheap, but loading full pixels for that many tiles belongs in the Nexus.

## Open

- **Feature positions:** most come only as directions ("south", "north-west"). Exact positions need I17 Fig. 2, which we haven't read. Ideally, draw each feature's outline in sky coordinates from that figure, so a test can check "something faint was found *here*."
- **Unread parts:** I17 §V onwards and Table 3 (brightness measured in marked regions) came only as summaries. Re-read them before fixing the pass criteria.
- **Depth:** estimate Roman's depth per filter in surface-brightness terms, and compare it with 29–30 mag/arcsec².
- **Schweizer 1980:** read it to place L1–L4 precisely.
