# Session log

Newest first. One entry per session. (The 2026-12-18 setup session has no entry; see `docs/decisions.md` for what it did.)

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
