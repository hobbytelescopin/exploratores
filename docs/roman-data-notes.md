# Roman data notes

Facts about Roman data we rely on. Each fact is marked:
- **Verified (source):** stated by a cited STScI/NASA page.
- **Verified (query):** printed by code that ran against MAST. The query is described at the end of each section.
- **Assumed:** not yet checked.

---

## Fornax A (NGC 1316): which data to use

*Checked 2026-12-22.*

### Answer

Use **program 1060** L3 skycell mosaics in **F062, F146, F158, F213**. These are public prompt products in MAST and on AWS S3.

### Details

| Fact | Status |
|---|---|
| Public commissioning data has been in MAST since 2026-12-08. No exclusive access period. | Verified (source: [data access FAQ](https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq), [Accessing WFI data](https://roman-docs.stsci.edu/data-handbook/accessing-wfi-data)) |
| NGC 1316 is one of three targets of recommended **Dataset F, "WFI First Look Observations"** (PIDs 1059, 1060, 1061; targets Gum 31, Abell 3128, NGC 1316). The dataset as a whole uses F062–F213 and the grism. | Verified (source: [Roman commissioning datasets](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets)) |
| Every Roman data row within 0.3° of NGC 1316 is from **program 1060** (category COM, title "CAR 169.2: Mosaics and Dithers - BOXGAP9 and SUB4/2, Imaging"). Access: PUBLIC. | Verified (query) |
| Filters covering NGC 1316: **F062, F146, F158, F213** only. These are the same four filters as [NASA's Fornax A image](https://science.nasa.gov/asset/roman/fornax-a/) (Blue F062, Green F158, Red F213, Luminosity F146). The other filters in Dataset F were not used on this target. | Verified (query + source) |
| Visits started between 2026-11-10 15:15 and 23:38 UTC, one observation per filter (F213 = obs 1, F062 = obs 2, F158 = obs 3, F146 = obs 4). | Verified (query) |
| Maximum per-pixel exposure in the L3 mosaics: F062 3.61 h, F213 2.04 h, F146 and F158 1.80 h each. | Verified (query) |
| L3 skycells: 5000 × 5000 px, 0.0550″/px, 4.58′ on a side. 70 distinct skycells lie within 0.3° of NGC 1316, each available in all 4 filters. | Verified (query) |
| NGC 1316's centre is only 0.41′ from the north edge of its skycell (`052m38x64y60`). The galaxy and its shells span **many skycells**, so cutouts must combine neighbouring skycells. | Verified (query) |
| The companion NGC 1317 is 6.29′ from NGC 1316 and is also covered by program 1060. | Verified (query) |
| The NASA press image may include "additional non-recommended datasets." Our files may not reproduce it exactly. | Verified (source: FAQ) |
| The 0.3° search radius covers the shells. | **Assumed.** Check the shell extents against the literature before making cutouts. |

### Files and links

**File set** for each skycell and filter (example: the skycell holding the galaxy centre, in F158):

| File | Level | Size (bytes) | S3 location |
|---|---|---|---|
| `r01060_p_v01001001003001_052m38x64y60_f158_coadd.asdf` | L3 mosaic | 507,255,930 | `.../roman/public/1060/L3/` |
| `..._f158_cat.parquet` | L4 catalog | 1,257,091 | `.../roman/public/1060/L4/` |
| `..._f158_segm.asdf` | L4 segmentation map | 100,966,976 | `.../roman/public/1060/L4/` |
| `..._f158_asn.json`, `_preview.png`, `_thumb.png` | L3 extras | small | `.../roman/public/1060/L3/` |

**File name pattern:**
- Subset ID: `v010010010NN001`, where `NN` is the observation number: 01 = F213, 02 = F062, 03 = F158, 04 = F146.
- Skycell names near the centre: `052m38x63y60`, `052m38x63y61`, `052m38x64y60`, `052m38x64y61`, `052m38x65y60`.

**Links:**
- S3 bucket: `stpubdata`, region us-east-1, prefix `roman/public/1060/`. Example URL: <https://stpubdata.s3.us-east-1.amazonaws.com/roman/public/1060/L3/r01060_p_v01001001003001_052m38x64y60_f158_preview.png>. Verified (query: `get_cloud_uri_map`).
- MAST WFI search form: <https://mast.stsci.edu/search/ui/#/roman_wfi>. Search for program 1060.

### Gotchas found

- **`productLevel` holds a list.** It's a comma-separated string such as `"1, 2, 4"`, not a single number. Filter on `dataset_category` instead (`detector` = one exposure, `skycell` = one L3 mosaic tile).
- **`pixel_scale` is in degrees.** The column description says arcsec/pixel, but the value is 1.527e-5. The skycell's footprint polygon confirms degrees: the sides are 4.58′ = 5000 × 0.0550″.
- **Name lookup:** `SkyCoord.from_name` (CDS Sesame) timed out. `MastMissions.resolve_object` works.
- **Query tool:** astroquery 0.4.12, `MastMissions(mission="roman")`.

**How the query was run:** a cone search `query_region` with a 0.3° radius around NGC 1316, which MAST resolves to RA 50.67412°, Dec −37.20820°, on 2026-12-22. It returned 1610 rows: 1330 detector rows and 280 skycell rows. Metadata only; nothing was downloaded.

---

## Streaming L3 mosaics (how `access.py` opens files)

*Checked 2026-12-22.*

| Fact | Status |
|---|---|
| STScI's documented route is `MastMissions(mission="roman").get_product(filename)`, then `roman_datamodels.open(...)`. All Roman data is public, so no MAST token is needed. | Verified (source: [data discovery and access tutorial](https://spacetelescope.github.io/roman_notebooks/notebooks/data_discovery_and_access/data_discovery_and_access.html)) |
| In astroquery 0.4.12, `get_product` opens an ASDF file through `fsspec` over HTTPS in 1 MB blocks, fetching blocks only when they're read. It needs the `fsspec` and `aiohttp` packages, and recommends `gwcs` and `lz4` (installed with roman_datamodels). | Verified (astroquery source code) |
| Opening the 507 MB F158 mosaic and reading its metadata and image shape took about 7 s from a home PC and transferred 5,250,177 bytes (about 1% of the file). | Verified (query, from the local PC, not the Nexus) |
| It works from outside the Nexus too. Nexus matters for speed when reading many full files, not for access. | Verified (query) |
| Opened model type: `MosaicModel`. `meta.product_type` = `p_visit_coadd`. | Verified (query) |
| Useful metadata paths: `meta.observation.program` (1060), `meta.instrument.optical_element` ('F158'), `meta.wcsinfo.skycell_name`, `meta.wcsinfo.image_shape`, `meta.coadd_info` (exposure times, first/last/mean time), `meta.resample.members` (the L2 detector files stacked into the mosaic), `meta.cal_step` (processing steps run). | Verified (query) |
| The F158 mosaic has `coadd_info.exposure_time` = 5001 s, but `max_exposure_time` = 6489 s. The first is presumably typical, the second the deepest pixel. | Meaning **assumed**; check the Roman docs before using either for noise estimates |
| The Nexus uses a "Roman Research Nexus {version}" kernel with Roman software preinstalled, and home directories persist. How to install our own package there isn't documented on the pages read. | Verified (source: [Nexus page](https://roman-docs.stsci.edu/data-handbook/roman-research-nexus)); install method **open** |
| The tutorial says astroquery 0.4.12 cannot stream the Parquet catalogs, and the Nexus uses a newer beta astroquery. | Per the tutorial; **not yet tested** by us |

### Correction: reading pixels fetches whole arrays

*Checked 2026-12-22 on the F158 tile `052m38x64y60`.*

| Fact | Status |
|---|---|
| Each pixel array is stored as one lz4-compressed block. `data`, `err` and `weight` are about 100 MB each, so reading any pixel fetches the whole array. Only the metadata is cheap (about 5 MB). An earlier note implied small regions were cheap to read; they aren't. | Verified (file's block headers) |
| Streaming one full array to a home PC took 9 to 11 s, with three running at once. | Verified (measured) |
| 58 pixels are below −1 MJy/sr (lowest about −3453), and some weights are negative, including around NGC 1316's core. Neither is physical. Treat the core as unreliable until the cause is known. | Verified (values); cause **open** |
| 927 pixels have no data (NaN); the same number have zero weight. | Verified (query) |
| The brightest point of NGC 1316 in F158 is 1.1″ from the position MAST's name lookup gives. | Verified (computed); cause **open**. Check the image's coordinates against stars with well-known positions. |

## Joining tiles, and the seams between them

*Checked 2026-12-22 on the four F158 tiles around NGC 1316's core.*

| Fact | Status |
|---|---|
| The four tiles share one pixel grid (same reference point, scale and rotation). Neighbours are offset by exactly 4800 pixels and overlap by 200, so they join without resampling. | Verified (headers). Tiles from other parts of the sky can be on another grid; `cutouts.py` refuses to join those. |
| **The sky background is not subtracted** in L3 `data`. The header lists `subtracted: False`, method `match`, and an outer tile has a median of 0.247 MJy/sr. Negative pixels are therefore suspect. | Verified (header and values) |
| Tiles disagree slightly in background level where they overlap. The median step is 0.0003 to 0.0024 MJy/sr, equal to about 29.4 to 27.0 AB mag/arcsec². | Verified (computed) |
| The step changes along the seam, by up to 0.002 MJy/sr, so one constant per tile won't fully remove it. | Verified (computed) |
| **Cause of the seams:** each tile sets its own background level for the exposures in it, so an exposure shared by two tiles gets two different levels. For all six pairs of tiles, the median difference in those header levels predicts the measured step: right sign, and within about 0.0005 MJy/sr. Applied pixel by pixel, the levels leave at most 0.00013 MJy/sr in any 250-pixel segment, in all four filters (2026-12-23). | Verified (header levels against measured steps, F158) |
| Steps are worst in F213: up to 0.026 MJy/sr, against 0.0024 in F158 and 0.0056 in F062. | Verified (computed) |
| Straight diagonal edges also cross tiles in the F062/F158 colour map. They follow the outlines of individual exposures, and look like a mix of a background offset (F158) and a sensitivity difference of about 3% (F062). | Outlines verified 2026-12-23; the split is moderate evidence, see `docs/seams-plan.md` |
| Each L3 file's `context` array records which exposures went into each pixel (typically 12 of 44 in the centre tile). | Verified (file) |

**Why it matters for M2:** the faintest known loops are about 29 to 30 mag/arcsec² in visible light (g and r bands). F158 is infrared, so the two aren't directly comparable, but seams of 27 to 29 are a serious source of false straight edges. Faint-light work needs a plan for them.

## Stars, spikes and persistence

*Checked 2026-12-30. Results and limits: `docs/false-alarms.md`.*

| Fact | Status |
|---|---|
| L3 mosaics here have no quality-flag array (`propagate_dq: False`). Arrays: data, context, err, weight, var_poisson, var_rnoise. | Verified (header) |
| Pixels at the core of a bright star have fewer or no exposures in `context`. | Verified (28 stars) |
| `meta.individual_image_meta` lists start and end time, detector and sky corners (`s_region`) of every exposure in a mosaic. | Verified (header) |
| Each exposure also has a small square (about 16 detector pixels) with no data: the guide-star window. It shows up as a square dent in the exposure count around some stars. | Window positions verified (header); the link to the dents is **assumed** |

## Running times: home PC and Nexus

*Measured 2026-12-23, shrinking F146 tiles with `exploratores.wide`. Home PC: i5-9600K (6 cores), 32 GB RAM.*

| Where | Workers | Seconds per tile | Network | CPU in use | Peak memory |
|---|---|---|---|---|---|
| Nexus | 3 | 2.9 | not measured | not measured | not measured |
| PC | 1 | 9.3 | 100 Mbit/s | 19% | 0.9 GB |
| PC | 3 | 3.9 to 4.5 | 234 Mbit/s | 29% | 2.2 GB |
| PC, larger pieces per request | 6 | 3.5 | 364 Mbit/s | 40% | 2.5 GB |

- **The PC is limited by the download, not the hardware.** With 6 workers the CPU was 40% busy and memory use was small. The GPU isn't used by this job.
- The Nexus time comes from the progress lines of one run (tiles 5 to 30), so it is approximate.
- A full run of 120 tiles moves about 12 GB.

## Other public fields, and old tiles in the bucket

*Checked 2026-12-30. Scripts: `analysis/standouts/`.*

| Fact | Status |
|---|---|
| Besides Fornax A, three public fields are good for galaxies: **Abell 3128** (program 1061: F062, F106, F146, F158, F213), **Euclid Deep Field South** (1062: F062 to F184) and **COSMOS** (1049: F062 and F158 only). All three are on STScI's recommended list. | Verified (query, and the [dataset list](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets)) |
| **The S3 bucket also holds tiles that MAST doesn't list.** For program 1061, 590 of 1180 mosaics are missing from MAST's list. | Verified (query) |
| One such tile was compared with its listed twin: same patch of sky, but calibration 1.0.2 (file dated 2026-10-27) instead of 1.2.0, on a grid flipped left to right. So listing the bucket directly can give mirror-image pictures and count galaxies twice. | Verified for one pair; **assumed** for the rest |
| `access.py` asks MAST, so it isn't affected. | Verified (code) |

## Fields worth knowing, and a gap in the public bucket

*Checked 2026-12-30. Scripts: `analysis/clear40/`.*

- **Famous nearby galaxies in program 1089:** M51 (F062, F158, F213), the Antennae (F062, F087, F158, F184), NGC 1433 (seven filters) and NGC 300.
- **About 20 blank fields in program 1020**, in seven filters. Good for finding large, clear galaxies.
- **The deepest field we used is program 1084** (RA 264, Dec +73), with up to 45 visits in F158 at one spot. Blue filters cover only part of it.
- **The public bucket lags behind MAST.** MAST listed M51 and the Antennae as public, but the bucket had no tiles for them. MAST's download address serves them, and reading part of a file works.
- **Catalog units:** `segment_area` is in square arcsec, not pixels.
