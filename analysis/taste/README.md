# Can numbers predict the owner's picks?

Exploration, not pipeline code. Written before any result was seen (2026-12-30).

## Plan, fixed in advance

The owner said standouts are "clearly visible", and that a lot in the surroundings makes a picture less stunning. We turn that into two numbers, measured on the frame each picture shows, in F158 (the filter shown as red, available for all 40). Each frame is averaged onto a 100 x 100 grid, so a grid cell is the same size on screen for every picture.

- **Subject:** the connected patch of light more than 5 noise units above the sky that carries the most light near the middle of the frame. An overlay is checked by eye.
- **Visibility:** the subject's median brightness divided by the noise in one grid cell. Expected to be higher for picks.
- **Clutter:** the share of the frame outside the subject that other sources cover. Expected to be lower for picks.
- **Also reported, not used to decide:** the subject's share of the frame, and its share of all the light.

**Pass mark:** for each main number, a randomly chosen pick beats a randomly chosen non-pick at least 75% of the time (AUC of 0.75 or more), and fewer than 2.5% of random reshuffles do as well (two tests, 5% overall).

**Control:** all picks come from two of the five categories, so any number that merely tells categories apart would look good. The same comparison is repeated inside those two categories (8 picks, 7 others).
