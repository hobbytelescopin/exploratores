# Exploratores

Scouting Roman Space Telescope deep fields for interacting and unusual galaxies.

Named after the *exploratores*, the Roman scouts who rode ahead of the legion to map unknown ground. Here the scouts are AI agents: they help build a pipeline that searches open Roman data, and a person reviews what they find.

## How it works

- **Claude Code** writes and tests the code on a home PC.
- **GitHub** stores the code and the decision log.
- **The Roman Research Nexus** runs the code next to the data in the cloud.

Plain code does the heavy lifting on the pixels. Language models only review a short list of the most interesting candidates.

## Status

Phase 1: testing the pipeline on Fornax A, a galaxy whose features are already known. It has recovered the dust lanes, the plume and one of the great loops. Next: a first gallery of galaxies from the same field.

## Project docs

- [CLAUDE.md](CLAUDE.md): rules Claude Code follows in every session
- [docs/project-brief.md](docs/project-brief.md): full scope, pipeline and verification plan

A personal hobby project, not affiliated with NASA or STScI.
