# Session log

Newest first. One entry per session. (The 2026-12-18 setup session has no entry; see `docs/decisions.md` for what it did.)

## 2026-12-30 (third thread: forty clear galaxies)

**Goal:** 40 more galaxies in any category, chosen for clarity, with more face-on rings.

**Outcome:** done, waiting for the owner's picks.

**Start here next time:**
1. Record the picks from the [second page](https://claude.ai/artifact/1YrnGvrLn3jUqFPZMcFacR) in `docs/taste/favourites.md`, then test the crispness number on them (`analysis/taste/`). It is a fresh test.
2. Follow up three objects: 41 (collision ring) and 78 and 79 (possible lenses). Search the literature, then look for distances.
3. Check persistence and detector edges for the picks before anything goes in a digest.

## 2026-12-30 (first cloud session: the gallery)

**Goal:** check the cloud handoff, then take about 20 galaxies from catalog to gallery.

**Outcome:** done, waiting for the owner's favourites.

**Start here next time:**
1. Record the owner's favourites, with reasons, in `docs/taste/`. They start the gold test set.
2. Look at galaxy 10 in a wider frame (a possible companion) and cross-match the interacting candidates: 7, 13, 17, 18, 19 and 20.
3. Merge the false-alarm checks (`stars.py`, `persistence.py`), built in a separate thread and already run on the 20. Then find the cause of the streaks on 2 and 20.

**Summary:**
- The repo installs and runs in the cloud. The archive needed `mast.stsci.edu` allowed. 4 of 5 network tests pass. `test_find_fornax_f158_mosaics` fails there because looking up a galaxy by *name* uses another server, `mastresolver.stsci.edu`. Coordinates work.
- We joined catalog pieces of the same galaxy, removed stars, cut out 20 galaxies in three filters and made each picture in two colour versions.
- New code: `colour.py`, and `looks_like_bright_star` in `artifacts.py`, both with tests. How artifacts affected each galaxy: `docs/gallery-rollup.md`.

## 2026-12-22 to 23 (third session: from cutouts to the wide map)

### Start here next time

**Where we left off:** M2 is closed as a partial pass. We had just started the **gallery**: about 20 good-looking galaxies taken from start to finish through the pipeline.

**Next steps, in order:**
1. Choose about 20 galaxies from the 580 that pass a first simple rule (below).
2. Make colour cutouts of them, standard and blue-yellow, each with its quality flags.
3. Build a one-page gallery. The owner picks favourites and says why. Those picks start the taste set (`docs/taste/`) and the gold test set.
4. Roll-up: for each galaxy, did background slopes, detector edges or other artifacts matter?

**Known problems to solve in step 1:**
- **One big galaxy counts as many.** The archive's catalog splits large galaxies into pieces. At least seven of the 25 brightest entries belong to a single galaxy near RA 50.595, Dec -37.397.
- **Bright stars can pass as galaxies.** Some of the brightest compact entries may be saturated stars. We have no check for star spikes or saturation yet, and need one here.

**The first rule tried** (F158 catalogs, 40 tiles, 1,022,985 entries, 580 pass): `is_extended`, `fluxfrac_radius_50` above 0.8 arcsec, `kron_abmag` brighter than 20, more than 4 arcmin from NGC 1316 and 1.8 arcmin from NGC 1317, and at least 100 pixels from the tile edge, which also removes repeats. The rule is saved as `analysis/fornax_a/05_first_galaxy_selection.py`. The catalogs are in `data/cache/cat/` on the PC only; elsewhere the script fetches them again (467 MB).

**Waiting for the owner:**
- May Claude push after each finished step without asking? Until then, ask each time.
- Optional: paste the original planning chat, to fill in "Origins" in `docs/build-log.md`.

### Summary of the session

**Goal:** M2, recover Fornax A's known features.

**Outcome:** partial pass. Dust, plume and loop L1 found. L2 likely. Sharp edges and the NGC 1317 check not settled. Details: `docs/ngc1316-known-features.md`.

1. **Learned what we're looking for.** We read the main paper on Fornax A and listed its features and positions. The galaxy is a calibration target: the answers are known, so it tests our tool.
2. **Learned to cut out and colour.** Three teaching notebooks cover sky coordinates, colour, and backgrounds. *Colour* is a number (one filter compared with another) as well as a picture.
3. **Showed the dark wisps behave like dust.** They block 18% of the light in the shortest filter and under 4% in the longest, as predicted beforehand.
4. **Found seams.** Tiles don't quite agree on the background level, which leaves faint straight lines. We fixed the lines *between* tiles using the archive's own records.
5. **Paused to ask if it was worth it.** Lines *inside* tiles and broad slopes are parked. We mark detector edges in every cutout instead, and track the size of the jumps over time in `docs/qc/edge-history.csv`.
6. **Made the wide map in the Nexus.** 120 tiles in 9.7 minutes, shrunk to one 9.7 MB file. L1 and L2 are plainly visible.
7. **Reviewed the scope.** Two tracks now: discovery, and a gallery of beautiful galaxies. The gallery comes first because it runs the whole pipeline on ordinary galaxies.

### Don't lose track of

- **Calibration on Roman's side.** After STScI reprocesses the data, run `uv run python -m exploratores.qc` and compare. It adds rows only if the data changed. Clear `data/cache` too, because old tiles are kept by name.
- **Artifact rejection is only partly built.** Edges are done. Star spikes, saturation and persistence are not.
- **Parked:** detector-edge and slope corrections (`docs/seams-plan.md`).
- **Ideas for later:** a daily check for new Roman data; asking the Roman help desk whether Nexus jobs can be started remotely; parallel agents (`docs/architecture.md`).

## 2026-12-22 (second session: milestone M1)

**Goal:** Stream one Fornax A mosaic (skycell `052m38x64y60`, F158) from the archive in the Nexus, and check its metadata with a test.

**Outcome:** Done. Milestone M1 met: 2 network tests passed in the Nexus (9.20 s), and all 16 tests pass locally.

**Summary:**
1. **Found STScI's way to open files from the cloud.** Their tutorials use astroquery's `get_product` and then `roman_datamodels.open`. Reading astroquery's code showed it fetches the file in 1 MB chunks, and only the chunks you touch. This is *lazy loading*: like opening a huge file whose pages arrive only when you turn to them. It needed two small libraries, `fsspec` and `aiohttp`.
2. **Tried it from your PC.** Opening the 507 MB mosaic and reading its metadata transferred 5.25 MB (about 1%) in about 7 s. So the data is reachable from anywhere. The Nexus will matter for speed when we read many full images.
3. **Made the project an installable package** (`src/exploratores/`), so tests and notebooks can `import exploratores`. It's like adding a folder to MATLAB's path permanently.
4. **Wrote `access.py`** with three functions:
   - `parse_product_name` splits a file name into program, tile, filter and type.
   - `find_skycell_coadds` finds the mosaics near a target, nearest first.
   - `open_coadd` opens one mosaic lazily.
5. **Wrote tests in two groups.**
   - *Offline* tests run every time and check file-name parsing.
   - *Network* tests run only when asked (`-m network`) and check the real Fornax file against the values from the first session's archive search.
   - The offline tests caught a bug: my file-name pattern assumed a fixed number of digits in tile names, and STScI's own example breaks that.
6. **Ran it in the Nexus.** You pulled the code and ran the network tests there, and both passed. The test output also showed the Nexus runs **Python 3.13**, while we pinned 3.12 on the PC. That answers an open question from Dec 18 and raises a small decision (below).

**Changes:** `src/exploratores/__init__.py`, `src/exploratores/access.py` (new); `tests/test_access.py` (new); `tests/test_environment.py` (also checks fsspec, aiohttp); `pyproject.toml` (build system, `network` test marker, new dependencies); `uv.lock`; `docs/roman-data-notes.md` (streaming facts); `docs/decisions.md`.

**Open questions:**
- Move the local Python pin from 3.12 to 3.13 to match the Nexus?
- What does `coadd_info.exposure_time` (5001 s) mean, compared with `max_exposure_time` (6489 s)?
- Can astroquery 0.4.12 stream the Parquet catalogs? The tutorial says no.
- How far out do NGC 1316's shells reach in the literature? That decides which tiles the known-answer test needs.

**Parking lot:** Start the `docs/taste/` reference image set.

**Suggested next goal:** Align Python versions (a small fix). Then, for M2, research the published shell extents of NGC 1316. After that comes the rule 6 teaching notebook on cutouts and sky coordinates, before any cutout code.

## 2026-12-22

**Goal:** Find which public Roman observation covers Fornax A (NGC 1316), and in which filters.

**Outcome:** Done. The answer, with archive links, is in `docs/roman-data-notes.md`. No backup galaxy needed.

**Summary:**

1. **Read the official documentation first.** We read STScI's pages on accessing Roman data. STScI (the Space Telescope Science Institute) runs Roman's science operations and its archive, MAST (the Mikulski Archive for Space Telescopes).
   - Roman's commissioning data has been public in MAST since December 8, 2026, with no waiting period. Commissioning is the months after launch spent checking out the telescope.
   - STScI publishes a list of *recommended* commissioning datasets and warns against using observations that aren't on it. Early data can be odd: defocused, unguided, or taken with test settings.
   - NGC 1316 appears in recommended "Dataset F" (programs 1059–1061).
   - NASA's page for its Fornax A press image lists four filters. News stories said eight. That conflict was left for the archive query to settle.

2. **Asked the archive directly, with code.** We ran a short Python script using `astroquery`, a library that talks to astronomy archives. It found the galaxy's sky position by name, then ran a *cone search*: "give me every Roman data product within 0.3° of this point." This reads only *metadata* (descriptions of the files), so nothing large was downloaded.
   - The first name lookup service (CDS Sesame) timed out. MAST's own resolver worked.

3. **What the archive said:**
   - Only **program 1060** covers Fornax A. A *program* is one approved block of observations with an ID number.
   - It used four filters: **F062, F146, F158, F213**, the same four as NASA's image. The "eight filters" in the news described the whole dataset, not this galaxy.
     - A *filter* lets through one band of wavelengths. The number is the central wavelength in hundredths of a micron: F062 = 0.62 µm (red light you can see), F213 = 2.13 µm (infrared).
     - Colour images are built by assigning filters to blue, green and red. Colour then means "relatively bluer or redder," not what an eye would see.
   - The observations ran on November 10, 2026: the visits started between 15:15 and 23:38 UTC. This fits NASA's "9 hours."
   - The stacked images are deepest in F062 (up to 3.6 h of exposure per pixel). The other filters have about 1.8–2 h.
     - More exposure means less noise, which matters for faint shells. Noise falls as one over the square root of exposure time, so twice the time gives about 1.4× less noise, not 2×.

4. **How the archive packages the data.** Raw detector readouts are Level 1. Calibrated single-detector images are Level 2. Level 3 *mosaics* stack every exposure onto fixed squares of sky called *skycells*.
   - Each skycell is 5000 × 5000 pixels, 4.58 arcminutes on a side, at 0.055 arcseconds per pixel. For scale, the full Moon is about 30 arcminutes across.
   - Because skycells are fixed, every filter lines up pixel for pixel, which makes colour images straightforward.
   - Level 4 is a *catalog*: a table of every detected object.
   - The files stream from Amazon's cloud storage (the `stpubdata` bucket). One Level 3 image is about 500 MB.

5. **Two surprises:**
   - **The galaxy sits near a tile edge.** NGC 1316's centre is only 0.41 arcminutes from the edge of its skycell, and the galaxy covers several skycells. Our cutout code will need to stitch neighbouring tiles. Tile edges are also a place where artifacts (fake features from processing) can appear.
   - **One column is mislabelled.** The archive's `pixel_scale` column says arcseconds per pixel but is actually in degrees. We confirmed this from the tile's size. It shows why rule 5 matters: check units, flag surprises.

6. **Connected the Nexus to this repo.** The Roman Research Nexus is STScI's cloud computer next to the data. It can now read this private GitHub repo using a *fine-grained token*: a password-like key that works for only this one repo, can only read it, and expires on about 2027-03-22. Later that evening the owner made the repo public, so the token is no longer needed. The plan is to write code on the PC, push it, then `git pull` and run it in the Nexus, close to the data.

7. **Changed how sessions work.** You asked to drop quiz questions in favour of a plain-English summary like this one. The skills and your owner profile now say so.

**Changes:**
- `docs/roman-data-notes.md` (new): the Fornax A data facts, each marked verified or assumed, with file names, S3 locations and query gotchas.
- `docs/decisions.md`: two entries. One for using program 1060 in four filters, one for replacing quizzes with a summary.
- `docs/owner-profile.md`, `.claude/skills/session-start/SKILL.md`, `.claude/skills/session-end/SKILL.md`: quizzes replaced by the plain-English summary.
- `docs/session-log.md` (new): this log.

**Open questions:**
- How far out do NGC 1316's shells reach, according to published studies? That decides which skycells the known-answer test needs. (Assumed for now: within 0.3°.)
- Nexus Python and package versions vs. local pins (still open from 2026-12-18).
- Can a coding agent run inside the Nexus?

**Parking lot:**
- Turn today's throwaway query into `src/exploratores/access.py` with a test (milestone M1).
- Start the `docs/taste/` reference image set.

**Suggested next goal:** Milestone M1. Stream the NGC 1316 F158 skycell mosaic from S3 in the Roman Research Nexus, and have a test confirm its program (1060), filter (F158) and shape (5000 × 5000). The Nexus login and repo clone already work (done 2026-12-22).
