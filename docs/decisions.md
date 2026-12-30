# Decision log

Newest first. Each entry: date, decision, reason, and anything still open.

## 2026-12-30

### First definition of "oddball"
- **Decision (owner):** a galaxy whose clear, striking shape doesn't look like a normal spiral or oval.
- **Reason:** it fits the oddballs the owner picked. It is a first version, to be refined with more picks.

### Use crispness to filter, not to choose
- **Decision (Claude, for the owner to review):** how far a galaxy stands out from the noise may filter candidates. The "clutter" number is dropped as it stands.
- **Reason:** crispness came close to, but missed, the pass mark set in advance (0.72 against 0.75). Clutter pointed the wrong way. See `analysis/taste/README.md`.

### Take tile lists from MAST, never from the S3 bucket alone
- **Decision (Claude, for the owner to review):** a tile is used only if MAST lists it.
- **Reason:** the bucket still holds unlisted tiles. The one we compared was an older calibration on a mirrored grid. See `docs/roman-data-notes.md`.

### Check distances before calling a pair a merger
- **Decision (Claude, for the owner to review):** look up published redshifts for both galaxies, and say so when only one or none is known.
- **Reason:** two of the most convincing "mergers" near Abell 3128 turned out to be chance line-ups.

### Claude may push finished steps to work branches
- **Decision (owner):** no need to ask before each push to a work branch. Changes to `main` still need the owner's OK.
- **Reason:** unpushed work in a cloud session can be lost.

### Gallery pictures share one set of filter weights
- **Decision (Claude, for the owner to review):** each filter is scaled so the typical galaxy of the 20 looks grey, and the same weights are used for all of them. The weights are measured each run, not stored.
- **Reason:** colours can then be compared between galaxies. Scaling each galaxy on its own would hide that.

### False-alarm checks come before scoring, and they flag rather than reject
- **Decision (owner):** build checks for star spikes, saturated stars and persistence before scoring candidates.
- **How they work:** everything is worked out from the mosaics and their headers, because the mosaics carry no quality flags. Spike angles are measured from the stars in the data each time. Details and results: `docs/false-alarms.md`.
- **Flag, don't reject:** two real-looking galaxies with starlike centres pass as stars in the spike count.
- **Open:** connect the checks to `make_cutout`; test the thresholds on another field; confirm single persistence smudges with individual exposures in the Nexus.

## 2026-12-27

### Continue the project in Claude Code cloud sessions
- **Decision:** make a fresh clone of the repo enough to work from. `CLAUDE.md` now holds setup, status, limits and next steps, and the scripts behind the M2 results moved from a temporary folder into `analysis/fornax_a/`.
- **Reason:** cloud sessions start from the GitHub repo and see nothing else on the PC.
- **The repo stays public** (owner's decision). An old GitHub username was removed from the current files; the owner chose not to rewrite the history for it.
- **Open:** the first cloud session has not been tried.

## 2026-12-23

### Scope review, and a second track: a gallery of beautiful galaxies
- **Owner's request:** alongside the search for unusual galaxies, use the same image processing to report on beautiful ones. Being new to science is not required.
- **Fit:** this is already in the brief's mission ("a regular digest of beautiful, verified galaxies"), but had slipped behind the discovery goal. It is now named as its own track.
- **Approved by the owner on 2026-12-23**, with a roll-up after the first 20 galaxies on how background slopes affected each one. Artifact rejection and tracking Roman's calibration stay active alongside it.
  1. Close M2 as a partial pass, with results as recorded in `docs/ngc1316-known-features.md`.
  2. Next, build a thin version of the whole pipeline, end to end, on ordinary galaxies in the Fornax A field. Its first product is a small gallery.
  3. The owner's picks from it start both the taste set and the gold test set.
- **Parked work:** the trigger for reopening the slope correction was met, because the slope spoiled the planned L2 test. Recommendation: leave it parked and compare features with their immediate surroundings, which slopes barely affect.

### Jobs of up to about 15 GB may run on the PC
- **Decision (owner):** the PC may stream up to about 15 GB per job. Bigger jobs run in the Nexus, and the Nexus stays the default for large data.
- **Reason:** it removes the manual hand-off for small jobs. The full Nexus run took 9.7 minutes for 120 tiles; the PC is estimated at 13 to 15.
- **Open:** can Nexus jobs be started remotely, and is that allowed? Ask the Roman help desk.

### Each wide run ends in one self-explaining file
- **Decision:** `exploratores.wide` writes one dated zip with the map, a preview picture, a README explaining every array, and `run.json` with settings, code version, calibration, seam results and timings.
- **Reason:** The owner had to download a file and also copy terminal text by hand. Now one file carries everything, and an old run can still be understood later.
- **Proposed, awaiting the owner's decision:** run jobs of up to about 15 GB on the PC instead of the Nexus. Timings are close (about 3.5 to 4.5 s per tile against 2.9), and it removes the hand-off. The Nexus stays the place for bigger jobs. This would relax the rule in `CLAUDE.md` that anything touching large data runs in the Nexus.
- **Hardware:** no case for an upgrade from this workload; the download is the limit (`docs/roman-data-notes.md`).

### Wide maps are made in the Nexus and analysed locally
- **Decision:** `python -m exploratores.wide` streams tiles in the Nexus, averages each one down 40 x 40, and writes one small file to download. Analysis happens on the PC.
- **Reason:** L1, L2 and the sharp boundaries lie 5′ to 10′ from the centre. Covering them, with some margin, takes 40 tiles per filter, about 4 GB each. The features are arcminutes across, so 2.2″ pixels lose nothing we need.
- **Filters:** F146, F158 and F062 first. F213 has the largest edge jumps, so it is left out for now.

### After the pause: flag edges, track quality, return to M2
- **Decision (owner):** Keep the tile correction as an option with a safeguard. Park the detector-edge and slope corrections and watch STScI's calibration. Mark edges in every cutout and distrust features that lie along them. Chart quality over time. Return to M2.
- **Built:**
  - The tile correction is rejected, with a flag, if it would make the worst seam bigger.
  - Every cutout from `make_cutout` carries a mask of detector and tile edges, and plain-language `flags`. `edge_overlap` tests whether a feature sits on edges more than chance would explain.
  - `qc.py` measures 12 fixed blank-sky tiles and logs them in `docs/qc/edge-history.csv` with the calibration version.
- **Metric chosen:** the *size* of the jump at detector edges, not the number of flags. Every stack has edges, so the count can't fall; the size can.
- **Two tracks, never mixed:** data quality (Roman) and false alarms on known-empty sky and planted features (our tool). Thresholds are not changed to make either trend look better.
- **Open:** the false-alarm rate can't be measured until there is a detector. Downloaded tiles are cached by name, so a reprocessed tile needs the cache cleared; `qc.py` always fetches fresh copies.

### Pause to assess the pipeline
- **Decision:** The owner paused development to ask whether the image corrections are worth it, and whether they still make sense as Roman's calibration improves. No code was changed.
- **What we checked:**
  - *Does the tile correction step aside if the archive improves?* Yes. It is worked out from each file's own records. Given consistent records, it shrinks from as much as 0.12 MJy/sr for a single exposure to effectively zero.
  - *Do these lines matter for small galaxies?* Tile edges hardly do: no 11″ cutout needs two tiles, and 14% of 30″ cutouts do. Detector edges are common: 31% of 11″ cutouts and 63% of 30″ cutouts contain one, measured in F158 around Fornax A. The deep fields will be observed differently, so these numbers may change.
- **Assessment:** Measuring the lines was needed, because they could pass for real features. The tile correction is cheap and adapts by itself. Correcting detector edges and broad slopes would cost much more, mainly helps the faint loops of one very large galaxy, and may be overtaken by better calibration.
- **Recommended path (awaiting the owner's decision):**
  1. Keep the tile correction as an option. Add a safeguard that rejects it if it makes the seams worse.
  2. Park the detector-edge and broad-slope corrections.
  3. Flag detector edges in every cutout instead, so a feature lying along one is treated as suspect.
  4. Go back to M2: test the "must find" features on Fornax A.
- **Reopen the parked work if:** an edge or slope stops a "must find" feature from being tested; edges cause many false candidates in the deep fields; or we decide the faint loops are worth it for their own sake.
- **Standing rule proposed:** never store a calibration number as a constant. Measure it from the data each time, so newer data gets newer values.

### Seam correction built, off by default
- **Decision:** `make_cutout(background=...)` removes the steps between tiles, using one agreed level per exposure solved across the whole field. It is off unless asked for. Each corrected cutout holds the amount added, so the original pixels can be recovered.
- **Reason:** It cuts the steps from as much as 0.03 MJy/sr to about 0.0001 or less, and can't absorb a faint feature because it never looks at the pixels. It stays off by default because it makes broad slopes larger in F062 and F213.
- **Open:** Broad slopes and the true sky level (C), and detector edges (B). See `docs/seams-plan.md`.

### Seams plan approved; steps inside tiles need their own fix
- **Decision:** Treat the steps between tiles and the steps inside tiles as two problems. `src/exploratores/background.py` holds the measuring tools; no image is changed yet.
- **Reason:** The header levels explain the steps between tiles almost perfectly, but don't remove the larger ones along detector edges near the galaxy.
- **Open:** Whether to solve the inside steps from the pixels or rebuild the mosaic from L2 exposures in the Nexus.

## 2026-12-22

### Figures must be readable without telling red from green
- **Decision:** Maps use a dark-to-light, blue-to-yellow scale such as cividis. Every standard colour composite is paired with a blue-yellow version. Charts and explanations never rely on colour alone.
- **Reason:** Red-green colour blindness is common, and the digests are meant to be public. The filter-to-colour choice is arbitrary for infrared data, so little is lost.

### Cutouts join tiles without changing pixel values; seams are reported
- **Decision:** `src/exploratores/cutouts.py` joins neighbouring tiles by an exact shift and leaves every pixel value as delivered. Each cutout reports the brightness step at every seam, the fraction of missing pixels and the number of negative pixels. It refuses to join tiles on different grids, or to choose between two mosaics of the same tile.
- **Reason:** The tiles share a grid, so resampling isn't needed. Correcting the seams would hide a real limit of the data (rule 5), and a single constant per tile doesn't fix them.
- **Open:** How to handle seams when looking for the faint loops. Options include modelling the background per tile, or rebuilding a larger mosaic from the L2 images.

### M2 pass criteria approved
- **Decision:** Three tiers, listed in `docs/ngc1316-known-features.md`: the bright inner features must be found, the faint loops within about 20′ should be, and L5 is a stretch goal. NGC 1317 must show no tidal features.
- **Reason:** Set before seeing results, so the bar can't drift to fit them. The owner expects to refine them as results come in; log each change with its reason.

### Informal build log started
- **Decision:** Keep `docs/build-log.md` as the high-level story of the project, updated at a loose cadence, usually at session end.
- **Reason:** The owner wants a record of the big questions and architecture ideas for sharing later. The brief mentioned a build log, but no file existed.
- **Open:** Add notes from the original planning chat, which Claude Code can't see.

### Notebook tools added
- **Decision:** A `notebooks` dependency group holds matplotlib, JupyterLab and the tools to run notebooks. Teaching notebooks are committed with their outputs so they can be read on GitHub.

### Scaling vision recorded; built later
- **Decision:** Aim for parallel Python workers for search and image processing, and layers of specialist AI agents for review and narrative. Recorded in `docs/architecture.md`, with a short version in `CLAUDE.md`. For now, only write stage functions that handle one tile or one candidate at a time.
- **Reason:** The owner wants the project to scale. Parallelizing an unproven pipeline would only multiply its errors, so M2 comes before parallel workers and the gold test set comes before AI review agents.
- **Open:** The candidate record's format, to be defined from what M2 needs. The M2 pass criteria were approved later the same day (see above).

### Local Python moved from 3.12 to 3.13 to match the Nexus
- **Decision:** Pin Python 3.13 in `.python-version`, `requires-python = ">=3.13"` in `pyproject.toml`, and assert 3.13 in `tests/test_environment.py`. The local interpreter is CPython 3.13.18, the same as the Nexus.
- **Reason:** Code tested on one Python version and run on another can behave differently. The Nexus runs 3.13.18 (seen in its pytest header).
- **Verified:** After `uv sync`, all 16 tests pass locally (14 offline, 2 network).
- **Closes:** the 2026-12-18 open item to check the Nexus Python version.

### Milestone M1 met: Fornax A mosaic streamed and checked in the Nexus
- **Result:** In the Roman Research Nexus, `PYTHONPATH=src python -m pytest -m network -v tests/test_access.py` gave 2 passed in 9.20 s. One test found the NGC 1316 F158 mosaic; the other opened it and confirmed program 1060, filter F158 and shape 5000 x 5000.
- **Nexus environment (seen in the pytest header):** conda environment `RomanNexus-2026.3` at `/opt/conda/envs/RomanNexus-2026.3`, **Python 3.13.18**, pytest 9.1.1. Running with `PYTHONPATH=src` works without installing anything into the Nexus environment.
- **Open:** Local Python is pinned to 3.12, but the Nexus runs 3.13. `tests/test_environment.py` asserts 3.12, so it would fail there. Decide whether to move the local pin to 3.13 to match.

### Stream mosaics with astroquery's get_product; network tests opt-in
- **Decision:** `src/exploratores/access.py` opens L3 mosaics with `MastMissions.get_product`, STScI's documented route, not hand-rolled S3 code. Added the `fsspec` and `aiohttp` dependencies it needs. Tests that call MAST are marked `network` and skipped by default (`uv run pytest -m network` runs them).
- **Reason:** It's the route STScI supports and keeps reading lazy: about 5 MB to read a 507 MB file's metadata. Marking network tests keeps the default suite fast and offline, while still letting the archive tests run on demand.
- **Also:** The project is now an installable package (`src/exploratores/`, built with `uv_build`), so tests and notebooks can `import exploratores`.
- **Open:** How to install the package in the Nexus kernel (for now `PYTHONPATH=src` works). Whether astroquery 0.4.12 can stream the Parquet catalogs.

### Repo made public
- **Decision:** The owner made the GitHub repo public on 2026-12-22, earlier than milestone M4 planned. This was deliberate.
- **Check before logging:** No personal email appears anywhere in the git history, every commit's author is the noreply address, and no data, `.env`, key or token files are tracked.
- **Effect:** The Nexus no longer needs a token to clone or pull; a plain `git clone` works. The `roman-nexus-read` token (next entry) is now unnecessary. Revoking it is the least-privilege choice, unless the repo may go private again.
- **Open:** M4 kept its "go-public decision" wording; it now only needs to confirm the choice.

### Nexus reads the repo with a fine-grained, read-only GitHub token
- **Decision:** The Roman Research Nexus cloned the repo (then private) over HTTPS using a fine-grained personal access token named `roman-nexus-read`. It works only on `exploratores`, has Contents: Read-only (plus the required Metadata: Read-only), and expires after 90 days, on about 2027-03-22. In the Nexus, git holds the token in memory only (`credential.helper 'cache --timeout=28800'`). The token is never put in a URL, a file or the repo.
- **Reason:** Least privilege. A leaked token could only read this one repo, which contains no data or secrets. Workflow: write code locally and push from the PC; `git pull` and run in the Nexus.
- **Verified:** The owner cloned the repo in the Nexus with it on 2026-12-22.
- **Closed:** The owner deleted the token on 2026-12-22 after making the repo public, so there is nothing to renew. Pushing from the Nexus would still need a separate read-write decision.

### No quiz questions; plain-English session summary instead
- **Decision:** Drop the two quiz questions after teaching and at session end. `/session-end` now writes a plain-English, step-by-step summary of everything done in the session, saved in `docs/session-log.md`.
- **Reason:** The owner's choice: a written summary they can reread is a better learning tool for them than quizzes.
- **Changed:** `docs/owner-profile.md` (playbook rule 5), `.claude/skills/session-start/SKILL.md`, `.claude/skills/session-end/SKILL.md`.

### Fornax A known-answer data: program 1060, four filters
- **Decision:** Use the program 1060 L3 skycell mosaics (and their L4 catalogs) in F062, F146, F158 and F213 for the Phase 1 known-answer test. No backup galaxy needed.
- **Reason:** A MAST query found that program 1060 is the only Roman data covering NGC 1316. It is public and part of STScI's recommended Dataset F. Its four filters match NASA's published Fornax A image. Details and links: `docs/roman-data-notes.md`.
- **Open:** NGC 1316 lies across many 4.58′ skycells, so cutouts must combine neighbours. Check the published shell extents to confirm which skycells we need.

## 2026-12-18

### Repo layout confirmed
- **Decision:** Keep the current layout: `CLAUDE.md` at the repo root, the brief at `docs/project-brief.md`, and skills in `.claude/skills/`.
- **Reason:** It already matches the planned layout in `CLAUDE.md`, so nothing needed to move.

### Python environment: uv with Python 3.12
- **Decision:** Use [uv](https://docs.astral.sh/uv/) (installed with winget) to manage Python and packages. Pin Python 3.12 in `.python-version`. Declare dependencies in `pyproject.toml` and commit the exact versions in `uv.lock`.
- **Reason:** One tool installs Python, creates the project environment (`.venv/`) and locks versions, so results can be traced to exact software versions (brief, verification item 6). It runs natively on Windows and needs no admin rights or WSL.
- **Packages:** roman_datamodels, asdf, astropy, astroquery, photutils; pytest for tests.
- **Open:** Check the Python version and package versions in the Roman Research Nexus, and align the local pins where it matters.

### Environment smoke test
- **Decision:** `tests/test_environment.py` checks the Python version and that every required package imports.
- **Reason:** "Tests before done" (rule 2). A broken install should fail in a 5-second test, not halfway through a pipeline run.

### Git identity: GitHub noreply address
- **Decision:** Author commits with GitHub's private noreply address, not a personal email.
- **Reason:** Keeps the personal email out of the history, which matters if the repo goes public (milestone M4).
- **Identity:** name `hobbytelescopin`, email `370584738+hobbytelescopin@users.noreply.github.com` (set in the global Git config). The account was renamed once; it is one account.

### History rewritten to remove the personal email
- **Decision:** Rewrite the two starter commits (made on the GitHub website, authored with the personal email) to use the noreply address, and force-push.
- **Reason:** Cheapest now, while the repo has only three commits and no other copies. Doing it after going public would leave the email in forks and caches.
- **How:** `git rebase --root` with `--amend --author`, which keeps the original dates and messages. The file contents were verified identical before and after (same tree hash). Pushed with `--force-with-lease`. New hashes: `bae8bcf`, `7d97dbf`, `3b5b702`.

### .gitignore: data and secrets
- **Decision:** Ignore astronomy data files (`*.asdf`, FITS variants, `*.parquet`, HDF5, NumPy arrays), local data folders (`data/`, `cutouts/`, `outputs/`), `.env*` files except `.env.example`, key and credential files, and `.claude/settings.local.json`.
- **Reason:** Rule 8: never commit data or secrets. API keys live only in environment variables (brief, risks table).
- **Open:** Small reference values for tests (`tests/reference_values/`) may later need a narrow exception. Add one deliberately when it comes up.
