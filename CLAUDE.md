# Exploratores

Discover, verify and share interacting and unusual galaxies in the Nancy Grace Roman Space Telescope's deep fields. A hobby project with a public-facing goal: a regular digest of beautiful, verified galaxies explained in plain language.

The full brief is in `docs/project-brief.md`. Read it when a task touches scope, pipeline design, verification or risks.

**New here, or in a cloud session?** Read this file, then the top of `docs/session-log.md`, which has the exact next steps.

## Who you're working with

- The owner is a space systems engineer: fluent in MATLAB, new to Python, new to observational astronomy. Details and how to pitch explanations: `docs/owner-profile.md`. Read it before explaining anything.
- They want Claude to build most of the code, but to understand the astronomy deeply.
- When explaining Python, relate it to MATLAB where it helps (0-based indexing, NumPy arrays vs. matrices, row-major order).

## Session workflow

- Sessions start with `/session-start` and end with `/session-end` (skills in `.claude/skills/`).
- If the owner starts working without a goal and a "done when," ask for them before doing anything else.
- Work in small steps the owner can stop after at any point; the owner works in evening sessions of varying length.

## Rules

1. **No number without code.** Every value in a result comes from code that ran, never from your own reasoning or memory. If you can't run it, say so.
2. **Tests before "done."** Run the test suite before saying a change works. Add a test with every new pipeline function.
3. **Artifact first.** Treat any unusual feature as a detector or processing artifact until ruled out: diffraction spikes (Roman has 12-point spikes), detector edges and gaps, saturated stars, persistence.
4. **Label explanations.** In digests, mark each claim as *sourced* (with a citation) or *interpretation*. Never present interpretation as fact.
5. **Flag, don't hide.** Report failed checks, unphysical values, results pinned at a limit and anything surprising, even if it spoils a nice result.
6. **Teach first for astronomy code.** Before adding a function for cutouts, sky coordinates (WCS), photometry, color images or shape measures, write a short notebook in `notebooks/learn/` explaining the concept with a worked example, and wait for the owner's OK.
7. **Small steps.** Keep changes small and explain what changed and why in plain language.
8. **Never commit data or secrets.** No Roman data files, cutouts in bulk, `.env` files or API keys in the repo.
9. **Cost discipline.** Use the cheapest model that passes the gold test set. Ask before any single run that could spend more than $1 of API credits.
10. **Log decisions.** When a decision is made, add it to `docs/decisions.md` with the date and reason. At the end of a session, summarize what changed and what's open.
11. **Readable figures.** Every figure must work without telling red from green: use cividis or similar for maps, and pair each colour composite with a blue-yellow version. Never rely on colour alone.
12. **Keep the build log.** `docs/build-log.md` is the informal story of the project: big questions, architecture ideas, turning points, surprises. Add to it at a loose cadence, usually at session end, never per command. The repo is public, so keep personal details out.

## Set up, run, test

Needs [uv](https://docs.astral.sh/uv/). It installs Python 3.13 (the Nexus version) and the locked packages.

```
uv sync --all-groups                  # set up
uv run pytest -q                      # offline tests, about 10 seconds
uv run pytest -q -m network           # tests against the MAST archive; first run fetches about 1 GB
uv run python -m exploratores.qc      # remeasure the quality tiles (about 1.2 GB)
uv run python -m exploratores.wide    # wide map (about 12 GB; Nexus or PC)
```

Everything downloaded or generated goes in `data/` and `outputs/`, which Git ignores.

## Where work runs

| Place | Use it for | Limits |
|---|---|---|
| **PC** (Windows, no WSL; i5-9600K, 32 GB, Radeon RX 9070 XT) | Development; jobs streaming up to about 15 GB | Avoid CUDA-only tools |
| **Claude Code cloud** (Linux) | Development, tests, docs, small data jobs | Starts from a fresh clone, so `data/` is empty and unpushed work is lost. Allow `mast.stsci.edu` and `releases.astral.sh` in the environment's network settings. First used 2026-12-30; looking up a target by name fails there, so use coordinates. |
| **Roman Research Nexus** (Linux, next to the archive) | Bigger jobs: L2 exposures, whole fields | The owner logs in and pastes a command; Claude can't reach it. Use `PYTHONPATH=src python -m ...`; nothing needs installing. |

- **No secrets are needed.** Roman data is public. A Claude API key will be needed later, for AI review; never put it in the repo.
- **Commits:** author must be `hobbytelescopin` with the GitHub noreply address (see `docs/decisions.md`). Check `git config user.email` before committing on a new machine. The repo is public: no real name or personal email.
- **Pushing:** finished steps may go to work branches without asking (owner, 2026-12-30). Ask before changing `main`. Never force-push without an explicit OK.
- **Data:** images are ASDF, catalogs are Parquet. We mainly use L3 mosaics (`_coadd`) and L4 catalogs (`_cat.parquet`). Use STScI's recommended datasets; prompt products may be reprocessed. Don't download in bulk.

## What works, and what doesn't yet

| Stage | State |
|---|---|
| Find and stream tiles (`access.py`) | Working, tested, also run in the Nexus |
| Cutouts across tiles (`cutouts.py`) | Working, tested; carries quality flags |
| Tile-seam correction (`background.py`) | Working, tested; off by default |
| Artifacts (`artifacts.py`) | Detector edges, and a first check for bright stars. **Missing:** streaks that match no star spike |
| Star checks (`stars.py`) | Working, tested: saturated stars, spike count, spike mask. Not yet called by `cutouts.py` |
| Persistence (`persistence.py`) | Predicts where, not how strong. Working, tested; not yet called by `cutouts.py` |
| Quality history (`qc.py`) | Working; one baseline so far, calibration 1.2.0 |
| Wide maps (`wide.py`) | Working; an older version ran in the Nexus. The zip bundle has only been tested locally. |
| Colour images (`colour.py`) | Working, tested; filters are not blur-matched |
| Picking galaxies from catalogs | Working scripts, not in the pipeline (`analysis/gallery/`) |
| Search beyond Fornax A | Working scripts, not in the pipeline (`analysis/standouts/`): 40 mergers, lenses, oddballs, rings and ghostly galaxies, chosen by eye. Second set of 40, chosen for clarity (`analysis/clear40/`): ranked by code from Roman's catalogs, then by eye |
| Scoring, cross-match, AI review, digest | Not started |

## Current phase

**Phase 1, known-answer test on Fornax A (NGC 1316).** M2 closed on 2026-12-23 as a partial pass: dust, plume and loop L1 found, L2 likely, sharp edges and the NGC 1317 check not settled (`docs/ngc1316-known-features.md`).

**Two tracks share the pipeline:** *discovery* (unusual or interacting galaxies, high bar for claims) and *gallery* (beautiful galaxies, known or not, no claim of discovery).

**Next steps, in order** (detail in `docs/session-log.md`):
1. Turn the owner's favourites (`docs/taste/favourites.md`) into a gold test set. It also needs galaxies they don't like: only one so far.
2. Cross-match the interacting candidates, and check them in wider frames.
3. Merge the false-alarm checks (star spikes, persistence), and find the cause of the streaks on gallery galaxies 2 and 20.
4. Prepare for Phase 2, the High Latitude Time Domain Survey deep fields (data from January 7, 2027).

## Key decisions

Full list with reasons: `docs/decisions.md`.

- **Flag, don't over-correct.** Only tile seams are corrected, using the archive's own records. Never store a calibration number as a constant; measure it each time.
- **Set pass criteria before looking,** and compare with controls (the same test in the wrong place).
- **Track the size of artifacts,** not the number of flags, against the calibration version.
- **End to end first,** then improve the weakest stage.

## Known problems and open questions

- Detector edges inside tiles and broad background slopes are not corrected; both are parked (`docs/seams-plan.md`). Don't trust absolute brightness in seam-corrected images.
- Reading any pixel of a mosaic fetches a whole array, about 100 MB.
- Cached tiles are kept by name, so clear `data/cache` after STScI reprocesses data.
- Fornax A's core has unphysical pixels, cause unknown.
- Can Nexus jobs be started remotely, or run a coding agent? Ask the Roman help desk.

## Scaling vision (later)

The long-term goal is to run the pipeline in parallel: plain Python workers split the search and image processing by tile, and layers of specialist AI agents split the review, categorization and physics narrative by candidate. Details and prerequisites: `docs/architecture.md`. Read it before designing a new stage.

- **Now:** write each stage function to handle one tile or one candidate, with no shared state, so it can be parallelized later.
- **Not yet:** no AI review agents before there is a gold test set to score them.

## Layout

```
.claude/skills/        session-start and session-end
analysis/false_alarms/  tests and pictures of the star and persistence checks
analysis/fornax_a/     working scripts behind the M2 results (not tested pipeline code)
analysis/gallery/      working scripts behind the 20-galaxy gallery
analysis/standouts/    working scripts behind the 40 standout objects
analysis/clear40/      working scripts behind the 40 clear galaxies
analysis/taste/        does a number predict the owner's picks?
docs/
  session-log.md       START HERE: next steps, then what each session did
  decisions.md         every decision, with reasons
  build-log.md         informal story of the project
  project-brief.md     full brief: scope, stages, verification, risks
  owner-profile.md     how to explain things to the owner
  architecture.md      scaling vision
  roman-data-notes.md  facts about Roman data, each verified or assumed
  ngc1316-known-features.md   Fornax A answer key and results
  false-alarms.md      star, spike and persistence checks: results and limits
  seams-plan.md        background steps: what is fixed, what is parked
  qc/edge-history.csv  artifact size over time
notebooks/learn/       teaching notebooks, one concept each
src/exploratores/      the pipeline
tests/
```

Planned, not there yet: `scoring.py`, `crossmatch.py`, `review.py`, `digest.py`, `digests/`.

## Agent roles (project theme)

Legatus: the owner. Centurion: coordinates work. Exploratores: data access, selection, cutouts, scoring. Augur: cross-matching, AI review, explanations. Quaestor: tracks API spending. Scriba: writes digests and the decision log.

## Key references

- Accessing WFI data: https://roman-docs.stsci.edu/data-handbook/accessing-wfi-data
- WFI data levels and products: https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products
- Roman data access FAQ: https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq
- Roman Research Nexus: https://roman-docs.stsci.edu/data-handbook/roman-research-nexus
- Roman notebook tutorials: https://spacetelescope.github.io/roman_notebooks/markdown/tutorials.html
- High Latitude Time Domain Survey: https://roman-docs.stsci.edu/roman-community-defined-surveys/high-latitude-time-domain-survey
