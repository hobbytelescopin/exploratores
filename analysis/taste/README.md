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

## Changes made after the plan

1. The first overlay showed that the code had taken the wrong subject, or joined a neighbour to it, in 14 of the 40 pictures. Marks were placed by hand for those (`MARKS` in `measure.py`), and touching objects were split. This was done before any comparison was run.
2. The owner added M3 to the picks, also before any comparison was run. That makes 9 picks.

## Result

| Number | Group | Picks, median | Others, median | AUC | Reshuffles as good | Pass? |
|---|---|---|---|---|---|---|
| Visibility | all 40 | 17.2 | 14.3 | 0.72 | 2.3% | No, just short of 0.75 |
| Visibility | oddballs and rings | 18.5 | 11.5 | 0.82 | 2.1% | Yes |
| Clutter | all 40 | 0.14 | 0.07 | 0.33 | 94% | No, it points the wrong way |
| Clutter | oddballs and rings | 0.12 | 0.09 | 0.48 | 57% | No |

- **Visibility helps, but it missed the pass mark set in advance.** Use it to filter, not to choose.
- **Clutter fails.** The picks have slightly more around them than the rest. Either the number measures the wrong thing, or a quiet background matters less than a bold subject. It counts every faint speck the same as a bright neighbour.
- **How far to trust this:** not far. It rests on 9 picks by one person, 8 of them from two categories, with some subjects marked by hand. The second set of 40 is a fresh test: the owner has not seen these scores.
