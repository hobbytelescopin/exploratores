# Build log

The informal story of how this project is being built: the big questions, when they came up, and how the thinking changed. Raw material for videos and posts.

- **What goes here:** high-level ideas, architecture questions, turning points, surprises, mistakes worth telling, lessons about working with AI agents.
- **What doesn't:** command-by-command detail (`session-log.md`) or formal decisions (`decisions.md`).
- **Cadence:** loose. Usually a few lines at the end of a session, sometimes a look back over several.

Oldest first, so it reads as a story.

**Gap at the start:** the project was first planned in a separate chat, before Claude Code. That conversation isn't captured here. The brief (`project-brief.md`) is what came out of it. Notes from that chat can be pasted in under "Origins."

## Origins (before December 18, 2026)

*To be filled in from the original planning chat.*

## December 18: foundations

- Set up the repo, Python, a decision log and rules for the AI before writing any astronomy code. Two rules shaped everything after: no number without code, and treat anything unusual as an artifact first.
- Removed a personal email from the Git history while the repo was three commits old and that was still easy.

## December 22: from "where is the data?" to a working stream

**Question: which Roman observation actually shows Fornax A?** NASA's page said four filters and a news story said eight. Asking the archive directly settled it: one program, four filters, one day of observing.

**Question: how do I want to learn from this?** Quiz questions weren't helping. Switched to plain-English write-ups of each session.

**The repo went public,** earlier than planned and on purpose.

**First real code.** We opened a 507 MB image from a home PC by transferring about 5 MB, then ran the same check in the Roman Research Nexus. A test caught a bug in the AI's file-name pattern within minutes of it being written.

**Question: what should the pipeline be able to find?** Reading the papers changed the target. The brief said "shells," but the parts we read describe loops, arcs and a plume. The largest loop also reaches past the area we had first searched. A neighbouring galaxy that looks undisturbed became a free false-alarm check.

**Question: could many agents do this in parallel?** The owner pictured layers: searchers finding images, then analysts splitting up the image processing, categorization and physics narrative. What came out of it:
- There are two kinds of parallel work. Image processing splits across plain code workers. Judgment splits across AI agents.
- Order matters: prove one worker is right before running fifty. Label a test set before trusting AI reviewers.
- Written up in `architecture.md`.

**Question: what are we even trying to learn from this image?** Asked after a break, and a good reset. The answer: nothing new about Fornax A. It's a calibration target with a known answer, like testing a sensor on something already measured.

**First picture from our own code:** the core of Fornax A, joined from four tiles that meet almost on top of it.

**A turning point: the joins between tiles may be brighter than what we're hunting.** Each tile's background is a hair different. The steps are invisible in a normal picture, but comparable to or brighter than the faintest loops. Finding faint features may turn out to be mostly a background problem.

**Question: does being unable to tell red from green matter here?** It sounds like a side issue and turned out to be a lesson in what astronomical colour is: a choice for pictures, a number for measurements. Every figure now works without red against green.

**First physics result.** The dark wisps near the core lose about 18% of the light in the shortest filter and under 4% in the longest, as dust should. The prediction was written down before measuring.

**Detective work on the seams.** The guess was that each tile sets its own background. The file headers listed the levels, and they predicted all six measured steps.

**Mistakes worth telling:**
- The AI wrote that faint features were "1000 to 2500 times fainter" than the sky. Running the arithmetic gave 630 to 1600.
- The AI said streaming fetches only the pixels you touch. The files turned out to be compressed in blocks of about 100 MB, so one pixel costs the whole block.
- The AI's teaching notebook said the sky glow had been subtracted. The file's own records said it hadn't.

**Lesson about working with agents:** "every number comes from code or a citation" keeps paying for itself. These mistakes surfaced because something was run instead of trusted.

## December 23: one problem turns out to be two

**The seams between tiles cracked open neatly.** Numbers sitting in the file headers predict them almost perfectly, down to less than 1% of the worst one.

**Then the control experiments earned their keep.** The first two tests for steps inside the tiles proved nothing: a deliberately wrong version did just as well. Only the third, following each edge and watching how the step changed with brightness, gave an answer. The steps inside the tiles are real, they are bigger, and the neat fix doesn't touch them.

**Then a simple question overturned the conclusion.** The owner asked what actually *causes* the lines. Checking the documentation to answer it exposed a hole in the AI's reasoning, and a recheck split the inside steps into two different faults in two different filters.

**Lesson about working with agents:** ask "why?" even after the answer sounds settled. And ask for the control, not just the result. "It improved the fit" sounded convincing until the wrong answer improved it too.

**The first seam disappears.** In the notebook, the worst one drops from 0.026 to 0.00002, using only the archive's own records. The first version of the picture didn't show it, though: the numbers were right and the caption claimed something nobody could see. Always look at the figure.

**Fix one thing, uncover another.** The correction went into the pipeline and passed every test, including a planted fake loop. Then a before-and-after picture showed something no test had looked for: a gentle slope across the whole image. Making all the tiles agree with their neighbours lets tiny errors add up over distance, like a long survey line drifting. Sharp steps became soft hills.

**We stopped to ask whether we were on the right road.** The owner noticed we were getting deep into correcting what are probably calibration errors, and asked two things: will this still help when the telescope's calibration improves, and is it worth it?

The first answer was reassuring. The fix we built reads the archive's own records, so it fades to nothing if those become consistent. The second was a correction to the AI's course. It had been about to spend two more rounds perfecting one enormous galaxy, when the real targets are small ones where most of this matters far less. The better idea was cheaper: don't fix every line, just know where the lines are and distrust anything that sits on one.

**Lesson about working with agents:** an agent will happily keep solving the problem in front of it. Someone has to ask whether it's still the right problem.

**Question: can we chart our quality over time?** The owner's idea: as Roman's calibration improves, our warning flags should become rarer, so plot them. The refinement: count is the wrong measure, because every stacked image has edges. Their *size* is what should shrink. Twelve patches of empty sky are now the yardstick. The other half of the idea is to measure our own false alarms separately, so a better telescope can't hide a worse tool.

**First known feature recovered.** The plume, a streak of light north-west of the core, turned up exactly where a 2017 paper put it. The same test at 29 other positions found nothing like it. A colour prediction made at the same time did not hold up, and is logged as not shown.

**The wide map.** Forty tiles, joined in the cloud in ten minutes, and there it was: the great loops around Fornax A, right where the papers drew them. L1 passed every test. L2 is plain to the eye but only half-passed the test written beforehand, because the background slopes. It is logged that way.

**Question: is a better PC the answer?** Measured, not guessed: the computer was mostly idle, waiting for the internet.

**Question: are we asking the right questions?** The owner asked for the whole picture again. The honest review: careful work, but a lot of it on one unusual galaxy, while the pipeline still can't look at an ordinary one from start to finish. The way forward came from the owner: also make a gallery of simply beautiful galaxies. It needs no discovery claim, so it is the safest way to get the whole machine running.

## December 27 to 30: the project leaves the desk

**Question: does this have to happen in front of one PC?** Until now, all the building was done on the owner's desktop. The owner wanted to pick the project up from anywhere, including a phone: ask what's built, decide what's next, and set agents to work.

**Two ways to do it.** Control the PC remotely, or move the work to the cloud. Remote control needs the PC switched on. Cloud sessions work from the GitHub repo, so the PC can stay off. The owner chose the cloud.

**The move was mostly writing things down.** A cloud session starts from a fresh copy of the repo and knows nothing else. So `CLAUDE.md` was rewritten to say how to set up, what works, what doesn't and what comes next. The scripts behind the Fornax A results were sitting in a temporary folder on the PC; they were rerun, matched and saved in the repo.

**It worked, with two loose ends.** GitHub still had to be linked to Claude, and the cloud had to be allowed to reach the Roman archive. Neither needed the PC. The first cloud session then set itself up and passed all 38 offline tests. The five tests that read the Roman archive had not been run there yet.

**What didn't move:** downloaded data stays on the PC, and the biggest jobs still run in the Roman Research Nexus, where the owner has to log in.

**Lesson about working with agents:** if a fresh copy of the repo isn't enough to carry on, something important was only in one place. Moving house is a good way to find out what.

## December 30: one star, three disguises

**Question: how would a star fool us?** Before ranking galaxies by how odd they look, we asked what else looks odd. A bright star can leave a hole where it sits, twelve thin lines around it, and a faint smudge somewhere else entirely.

**The surprise.** The archive's own catalog had listed hundreds of pieces of star spikes as long, thin objects: 686 of them in one field, against 11 when the same test was turned to the wrong angle. Our "most unusual galaxies" list would have been full of star.

**The neat trick.** Afterglow lands wherever the telescope looked next, and the image headers say where that was. So its position can be predicted without seeing the raw exposures. The control was to run time backwards: a place a star is about to visit can't hold its afterglow. Forwards there was a smudge, backwards there wasn't.

## December 30: the hunt for standouts

**Question: can we find obvious mergers, lenses and oddballs?** Yes, but not where we had been looking. Moving from Fornax A to a distant cluster, Abell 3128, turned up tails, shells and jellyfish within a few maps. The best lens came from a third field.

**The mirror surprise.** The same galaxies kept appearing twice, once flipped left to right. The public bucket still holds older tiles on a mirrored grid, which the archive's own search doesn't list.

**Two perfect mergers that weren't.** Two of the prettiest pairs had published distances that put one galaxy far behind the other. A picture alone can't tell a collision from a line-up.

**Simple searches struggle.** A search for blue arcs mostly returned spirals and stars. The eye still did most of the choosing, which is what the scoring step has to improve on.

## December 30: forty clear ones

**Question: can a number stand in for taste?** We wrote down two numbers and a pass mark before looking. "Stands out from the noise" nearly passed. "Quiet surroundings", which sounded obvious, pointed the wrong way.

**Turning point: let the catalogs do the walking.** Instead of scrolling through maps, we asked Roman's own catalogs for every large galaxy in nine programs, cut out about 4,200, and ranked them by how much a smooth oval fails to explain them. Rings, bars and wrecks floated to the top.

**Hiding in plain sight.** M51, the Antennae and NGC 1433 were already public. Behind the Antennae sat a small bonus: two spirals joined by an S-shaped stream.

**Best surprises.** An empty ring with its core knocked to one side, and a stack of thin arcs that looks like a gravitational lens. Neither is confirmed.
