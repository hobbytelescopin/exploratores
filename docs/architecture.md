# Scaling vision: parallel workers and agent layers

*Recorded 2026-12-22. This is a direction, not a build order. Don't build any of it before its prerequisite below is met.*

## The idea

The owner wants the pipeline to scale by splitting work across many workers: a search layer that finds data, and an analysis layer where image processing, categorization and the physics narrative are each split up and run in parallel.

This extends the nine stages in `docs/project-brief.md` and keeps its principle: **agents build the pipeline; the pipeline runs as plain, testable code.** AI makes judgment calls and never produces numbers.

## Two kinds of parallelism

| Layer | Brief stages | Runs as | Split by | Limited by |
|---|---|---|---|---|
| Search and image processing | 1-6: access, selection, cutouts, artifact rejection, scoring, cross-match | Plain Python workers | Tile (skycell) for 1-4, candidate for 5-6 | Nexus compute and memory; request limits of outside catalogs |
| Judgment | 7 and the drafting part of 9: AI review, explanation | AI agents | Candidate, then specialty | API budget (up to $10 a month) |
| Decision | 8: human review | The owner | Not parallel | The owner's time |

Watching for new data is a scheduled query, not an AI agent.

### Specialist agents (judgment layer)

- **Artifact skeptic:** argues that the feature is not real.
- **Morphology:** says what kind of structure it is (tail, loop, shell, ring).
- **Context:** finds what catalogs and papers already say.
- **Narrator:** writes the explanation from what the others established, with each claim labeled sourced or interpretation.

The Centurion merges their verdicts; the Quaestor tracks spending.

## What makes it possible: the candidate record

Proposed: stages communicate only through one standard record per candidate, holding its ID, position, source files, cutout paths, artifact flags, scores, review verdicts, explanation, sources and software versions. Any stage can then run as one worker or many, or be replaced, without changing the others.

Two habits to keep from now on:
- Write each function to handle one tile or one candidate, with no shared state.
- Make stages safe to rerun, so one failed worker doesn't spoil a batch.

## Order and prerequisites

1. **Single-worker pipeline on Fornax A (M2).** Proves it is correct.
2. **Candidate record,** defined from what M2 actually needed.
3. **Parallel tile workers in the Nexus.** Needs 1 and 2.
4. **Gold test set** of about 100 cutouts labeled by the owner.
5. **One review agent,** scored on the gold set.
6. **Specialist agents,** added one at a time. Each stays only if it beats the simpler setup on the gold set and fits the budget.

## Open

- How many parallel workers does a Nexus server allow?
- Does the Nexus allow a coding agent to run inside it?
- What does an AI review cost per candidate? Measure it at step 5.
