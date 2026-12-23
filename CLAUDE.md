# Exploratores

Discover, verify and share interacting and unusual galaxies in the Nancy Grace Roman Space Telescope's deep fields. A hobby project with a public-facing goal: a regular digest of beautiful, verified galaxies explained in plain language.

The full brief is in `docs/project-brief.md`. Read it when a task touches scope, pipeline design, verification or risks.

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

## Environment

- **Local:** Windows, native (no WSL), PowerShell and Git Bash. Intel i5-9600K, 32 GB RAM, AMD Radeon RX 9070 XT (16 GB). Avoid NVIDIA-only (CUDA-only) tools; prefer PyTorch builds AMD supports on Windows.
- **Cloud:** Roman Research Nexus, a Linux JupyterHub in AWS us-east-1 next to the MAST archive. Large data runs there. Jobs that stream up to about 15 GB may run on the PC. Don't download in bulk.
- **Data formats:** images are ASDF files (open with `roman_datamodels` or `asdf`); catalogs are Parquet.
- **Data levels:** L1 raw ramps, L2 calibrated single-detector images, L3 stacked mosaics (`_coadd`), L4 catalogs (`_cat.parquet`). This project mainly uses L3 and L4.
- **Data caveats:** commissioning data includes non-standard observations; use STScI's recommended datasets. Prompt products may be reprocessed later.

## Current phase

Phase 1, the known-answer test on Fornax A (NGC 1316). M0 and M1 are done. M2 closed on 2026-12-23 as a partial pass: dust, plume and loop L1 found, the rest likely or not settled (`docs/ngc1316-known-features.md`).

Now: the first gallery, about 20 good-looking galaxies from the Fornax A field, taken through the whole pipeline end to end. Then a roll-up of how slopes, edges and other artifacts affected them. The exact next steps are at the top of `docs/session-log.md`.

Phase 2, the High Latitude Time Domain Survey deep fields, starts when that data arrives (from January 7, 2027).

Two tracks share the same pipeline: **discovery** (unusual or interacting galaxies, high bar for claims) and **gallery** (beautiful galaxies, known or not, no claim of discovery).

## Scaling vision (later)

The long-term goal is to run the pipeline in parallel: plain Python workers split the search and image processing by tile, and layers of specialist AI agents split the review, categorization and physics narrative by candidate. Details and prerequisites: `docs/architecture.md`. Read it before designing a new stage.

- **Now:** write each stage function to handle one tile or one candidate, with no shared state, so it can be parallelized later.
- **Not yet:** don't build parallel workers before M2 passes, or AI review agents before there is a gold test set to score them.

## Planned layout

```
CLAUDE.md
.claude/skills/
  session-start/SKILL.md
  session-end/SKILL.md
docs/
  project-brief.md
  architecture.md            scaling vision: parallel workers and agents
  qc/edge-history.csv        artifact size over time, by calibration version
  seams-plan.md              plan for background steps between and inside tiles
  ngc1316-known-features.md  answer key for the known-answer test
  owner-profile.md
  decisions.md
  session-log.md
  build-log.md               informal story of how the project is built
  roman-data-notes.md
  taste/        reference images the owner finds beautiful
notebooks/
  learn/        teaching notebooks, one concept each
  nexus/        notebooks that run in the Roman Research Nexus
src/exploratores/
  access.py     data discovery and streaming
  cutouts.py
  background.py
  artifacts.py              edge masks and edge-jump meter
  qc.py                     quality history on fixed tiles
  wide.py                   shrinks a wide field to one small file; runs in the Nexus
  scoring.py
  crossmatch.py
  review.py     AI review prompts and calls
  digest.py
tests/
  reference_values/
digests/
```

## Agent roles (project theme)

Legatus: the owner. Centurion: coordinates work. Exploratores: data access, selection, cutouts, scoring. Augur: cross-matching, AI review, explanations. Quaestor: tracks API spending. Scriba: writes digests and the decision log.

## Key references

- Accessing WFI data: https://roman-docs.stsci.edu/data-handbook/accessing-wfi-data
- WFI data levels and products: https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products
- Roman data access FAQ: https://roman-docs.stsci.edu/roman-news-hub/roman-data-access-faq
- Roman Research Nexus: https://roman-docs.stsci.edu/data-handbook/roman-research-nexus
- Roman notebook tutorials: https://spacetelescope.github.io/roman_notebooks/markdown/tutorials.html
- High Latitude Time Domain Survey: https://roman-docs.stsci.edu/roman-community-defined-surveys/high-latitude-time-domain-survey
