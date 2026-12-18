# Exploratores: project brief

Draft v0.1, December 18, 2026

## Name

The *exploratores* were Roman scouts who went ahead of the legion to map unknown ground. In this project, AI agents are the scouts: they range ahead through the Nancy Grace Roman Space Telescope's deep fields and report back what they find. The owner is the Legatus, the commander who decides what is real and what is worth sharing.

## Mission

Discover, verify and share interacting and unusual galaxies in Roman's deep fields, using a tested pipeline with AI review, and learn as much astronomy and agent workflow practice as possible along the way.

The output is a regular digest of beautiful, verified galaxies, each explained in plain language, that teaches the owner and can later teach others.

## Why this project

- **Discovery suits a hobbyist.** Roman data is public within about two days of observation, with no exclusive period. Large collaborations focus on headline science (dark energy, microlensing planets); unusual galaxies in the deep fields are side science they often skip.
- **Strong fit for AI.** Roman already produces stacked mosaics and source catalogs. The hard part is reviewing many galaxy images and explaining them, which is where AI image review helps most.
- **Medium effort, runs on modest hardware.** Heavy data work runs in the cloud; image models can run on a home GPU.
- **Beauty.** Interacting galaxies are among the most striking objects in astronomy, so the results are worth sharing.

## Scope

### Phase 0: setup (December 2026)
- Accounts: MyST (Roman Research Nexus), GitHub, Claude Pro.
- Claude Code installed natively on Windows.
- Private GitHub repo with this brief and `CLAUDE.md`.
- Python environment on the PC that matches the Nexus where it matters.

### Phase 1: known-answer test on Fornax A (late December 2026 to early January 2027)
- Fornax A (NGC 1316) is a well-known merger remnant with shells and tidal features, and it appears in Roman's first released images with its companion NGC 1317.
- Goal: stream the relevant commissioning data, make color cutouts, and show that the pipeline recovers features already described in the literature.
- Pass condition: the known features appear in the pipeline output, and nothing is claimed as new without a check against published catalogs.

### Phase 2: deep fields (from January 7, 2027)
- Data: the High Latitude Time Domain Survey, which revisits its fields every 5 days. Its stacked images get deeper over time.
- First digest from the deep fields, then a regular cadence.

### Out of scope for now
- The oldest, most distant galaxies: a year-two goal that needs deeper stacks and measurement-grade rigor.
- Gravitational lens hunting, Galactic Bulge variables, Galactic structure.
- Measuring physical quantities for publication.
- Public release: the repo stays private until first verified results.
- Research notes and catalog submissions: decide after results exist.

## Definitions (to refine with real data)

- **Interacting:** two or more galaxies showing signs of gravitational interaction: tidal tails, bridges, shells, plumes, strongly disturbed shapes, or close pairs with distortion.
- **Other unusual:** anything that scores as unusual but is not explained by a known artifact. Every one is reviewed by a person.
- **New:** not found in NED or SIMBAD within a set matching radius, and not described in papers found through ADS. Anything else is "known," which can still be featured.
- **Verified:** passed artifact checks, the catalog cross-check, AI review and human review.

## Pipeline (planned stages)

| Stage | What happens | Runs where | Agent role |
|---|---|---|---|
| 1. Data access | Stream stacked images (Level 3) and catalogs (Level 4) | Nexus | Exploratores |
| 2. Selection | Catalog cuts: size, brightness, signal-to-noise | Nexus | Exploratores |
| 3. Cutouts | Small multi-filter color images per galaxy | Nexus | Exploratores |
| 4. Artifact rejection | Remove diffraction spikes (Roman's bright stars have 12-point spikes), detector edges, saturated stars, detector defects | Nexus or PC | Exploratores |
| 5. Scoring | Simple shape measures first (asymmetry, clumpiness); optional image-model similarity scores later | PC (GPU) | Exploratores |
| 6. Cross-match | Check NED, SIMBAD and the literature for known objects | PC | Augur |
| 7. AI review | Cheap model triages; stronger model reviews top candidates | Claude API | Augur |
| 8. Human review | The owner accepts or rejects | Owner | Legatus |
| 9. Digest | Write and publish the digest to the repo | PC | Scriba |

Coordination: Centurion. Spending: Quaestor.

Principle: **agents build the pipeline; the pipeline runs as plain, testable code.** The AI makes judgment calls (review, explanation) but never produces numbers itself.

## Digest specification

- **Cadence:** per batch of new data, aiming for weekly. Quiet weeks become deep dives on earlier finds.
- **Contents per digest:** about 10 candidates plus 1 featured deep dive.
- **Each candidate:** color cutout, sky coordinates, key measurements, known/new status with sources, a one-paragraph explanation, and a confidence level.
- **Featured deep dive:** a longer lesson on the physics: what likely happened, how long it took, what will happen next, and what astronomers have learned from similar systems.
- **Labeling:** every explanation marks what comes from published sources (with citations) and what is interpretation.
- **Format:** Markdown in the repo, `digests/YYYY-MM-DD.md`, with images. It can later become a public gallery page.

## Verification and quality assurance

The goal is to avoid confident wrong results, the most serious failure mode found in studies of AI agents doing astrophysics.

1. **Known-answer tests:** reproduce Fornax A's known features before anything else; keep these tests in the suite permanently.
2. **Artifact first:** treat every unusual feature as an artifact until ruled out.
3. **Gold test set:** about 100 cutouts labeled by the owner. Every change to a model or prompt is scored against it. Prompts are versioned like code.
4. **Planted-signal tests (phase 2+):** insert synthetic features into real cutouts to measure how often the pipeline finds them (completeness) and how often it raises false alarms (purity).
5. **Second-model review:** featured claims are reviewed by a model from a different family.
6. **Traceability:** every result records the data product IDs, calibration reference files, software versions and code commit.
7. **Chance:** with thousands of galaxies, rare-looking flukes are guaranteed. Set thresholds before looking at results.

## Constraints

- **Budget:** $20 a month for Claude Pro; up to $10 a month of Claude API credits, prepaid, with auto-reload off.
- **Time:** 5 to 10 hours a week.
- **Hardware:** Windows PC, Intel i5-9600K, 32 GB RAM, AMD Radeon RX 9070 XT (16 GB). Native Windows, no WSL. Avoid tools that only work with NVIDIA GPUs.
- **Nexus terms:** use only for research relevant to Roman science; no commercial use; never let anyone else use the account.
- **Data caveats:** commissioning data includes non-standard observations; only STScI's recommended datasets are uniformly calibrated. Prompt products use the best calibration at the time and may be reprocessed; formal data releases are expected no earlier than late 2027.

## Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Artifacts mistaken for features | False discoveries | Artifact-first rule, artifact rejection stage, human review |
| AI states confident wrong facts | Wrong explanations in digests | Sourced vs. interpretation labels, cross-match, second-model review |
| Image models trained on optical surveys work poorly on Roman's infrared images | Weak scoring | Start with simple shape measures; test models on the gold set before relying on them |
| Survey schedule changes | Gaps in data | Quiet weeks become deep dives; schedule tracked in the build log |
| Nexus policy on running coding agents unknown | Workflow limits | Ask the Roman Help Desk; develop on the PC, run code in the Nexus |
| AMD GPU compatibility with some tools | Tools fail locally | Prefer PyTorch tools AMD supports; fall back to CPU or the Nexus |
| API key leak | Unexpected charges | Keys only in environment variables; `.env` in `.gitignore`; prepaid credits |
| Scope creep | Nothing finishes | One mission at a time; changes go through the decision log |

## Milestones

| Milestone | Target | Done when |
|---|---|---|
| M0 Setup | December 2026 | Repo exists; Claude Code reads `CLAUDE.md`; Python runs locally |
| M1 First data | Early January 2027 | One Fornax A image streamed in the Nexus; metadata checked by a test |
| M2 Known-answer pass | Mid January 2027 | Pipeline recovers Fornax A's known features end to end |
| M3 First deep-field digest | February 2027 | Ten candidates and one feature, all verified |
| M4 Gold set and go-public decision | Spring 2027 | 100 labeled cutouts; decide whether the repo goes public |

## Learning goals

- Python, starting from MATLAB fluency.
- A deep understanding of the astronomy tools: data levels, sky coordinates, cutouts, color images, shape measures, catalogs.
- Agent workflow skills: context files, skills, tests as guardrails, cost control.
- Material for videos and posts, recorded in the build log.

## Open questions

- Which commissioning program covers Fornax A, and in which filters?
- Does the Nexus allow a coding agent to run inside it?
- How should "unusual" be scored before the gold set exists?
- Which Python distribution suits native Windows best for this stack?
