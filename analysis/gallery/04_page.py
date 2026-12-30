"""Build the gallery page from the pictures and the measured table.

Run after 03_gallery.py: uv run python analysis/gallery/04_page.py
Writes outputs/gallery/page/ (index.html plus one JPEG per picture).
"""
import json
from pathlib import Path

import matplotlib.image as mpimg
import numpy as np
from PIL import Image

src, page = Path("outputs/gallery"), Path("outputs/gallery/page")
page.mkdir(parents=True, exist_ok=True)
table = {r["n"]: r for r in json.load(open(src / "table.json"))}

# n: (name, what is seen by eye, interpretation, hand-written warning)
TEXT = {
    9: ("The blade", "A disk seen edge-on, with a dark, yellowish band along its middle and a round haze around it.", "The band is probably dust, which hides short wavelengths most.", ""),
    10: ("The eye", "A bright bar inside a smooth ring, with small blue patches near the middle.", "A barred ring galaxy. The blue patches may be young stars.", "A thin straight streak enters from the left. It looks like a star spike, but it matches none of the 28 saturated stars we searched."),
    11: ("The ghost", "A huge, faint, even oval with one tiny bright point in the middle. Other galaxies show through it.", "Probably a small, nearby dwarf galaxy, with a star cluster at its centre.", ""),
    13: ("Tall spiral", "A tilted spiral, white in the middle and blue outside.", "Older stars in the middle, younger ones outside.", "The spikes in the lower right corner belong to a star. The galaxy runs off the top and bottom of the frame."),
    14: ("Blue ring", "A tilted disk with a compact centre and a blue, clumpy ring.", "The ring is probably where stars are forming.", "A faint spike from a bright star outside the picture is predicted to cross this galaxy."),
    16: ("The needle", "A very thin blue disk, edge-on, with bright knots along it.", "A thin disk like this has probably not had a big collision recently.", ""),
    22: ("Swept arm", "Two tight inner arms, and a faint outer arm that sweeps away to the lower right.", "The outer arm could be a tidal tail, pulled out by a passing galaxy.", "The straight streak at the end of the outer arm lies where a bright star's spike is predicted. Don't trust that part of the arm."),
    23: ("The S", "A bar with two short arms that make an S.", "A small barred spiral.", ""),
    24: ("Lopsided spiral", "Blue clumps in a broken ring, heavier on one side.", "Lopsided star formation can follow a close encounter.", ""),
    26: ("Off-centre bar", "A blue disk with a jagged bright ridge that sits to one side. A diffuse blue patch touches the top of the frame.", "The patch may be a faint companion. A wider picture would show it.", ""),
    31: ("Pinwheel", "A face-on spiral with many fine, tightly wound arms.", "A calm, undisturbed spiral.", ""),
    33: ("Blue arc", "A bright centre with an arc of blue clumps on one side only.", "Uneven star formation, possibly from a disturbance.", ""),
    35: ("Touching pair", "A ringed disk whose edge meets a second, edge-on galaxy.", "They may be interacting, or only lined up. We need their distances to know.", ""),
    37: ("Bent disk", "An edge-on disk with an orange core and blue ends that curve in opposite directions.", "A warped disk, which a neighbour's gravity can cause.", ""),
    39: ("Golden cluster", "Several smooth yellow galaxies in one shared haze.", "Probably old galaxies in a small group.", ""),
    46: ("Classic spiral", "Two clear, symmetric blue arms around a bright centre.", "A well-ordered spiral.", ""),
    47: ("Three together", "A yellow galaxy with a pink clump and an orange galaxy at its edges, and a faint wisp at the upper right.", "Could be a merger. The colours differ, so some may only be in the background.", ""),
    49: ("Long tails", "A small spiral with two long, thin, curved tails, above and below.", "Tails like these are a typical sign of a past encounter.", "The tails do not follow detector edges, and they appear in both F062 and F158."),
    52: ("Spiral and companion", "A clumpy spiral with a round, smooth companion at its upper left.", "Possibly a small galaxy falling in.", ""),
    54: ("Hooks and shells", "A smooth galaxy with a hook at the upper right and a sharp-edged patch at the left.", "Leftovers of a swallowed galaxy often look like this.", "The straight green streak at the lower right is probably an artifact, because galaxies have no ruler-straight edges. It matches no spike of the 28 saturated stars we searched, so its cause is unknown. Ignore any light along it."),
}

cards = []
for k, (n, (name, seen, guess, warn)) in enumerate(TEXT.items(), 1):
    r = table[n]
    for kind in ("standard", "blueyellow"):
        rgb = (mpimg.imread(src / f"{n:02d}_{kind}.png")[..., :3] * 255).astype(np.uint8)
        im = Image.fromarray(rgb)
        im.thumbnail((900, 900))
        im.save(page / f"{k:02d}-{kind}.jpg", quality=88)
    flags = [warn] if warn else []
    filters = ("F062", "F158", "F213")
    slope = {f: r[f]["slope_vs_rim"] for f in filters}
    worst = max(slope, key=lambda f: slope[f] or 0)
    if (slope[worst] or 0) > 0.25:
        flags.append(f"Background slope: up to {slope[worst]:.0%} of the light at the galaxy's rim ({worst}). Don't trust its faintest parts.")
    if r["on_edges"] > 0.1 or r["on_edges"] > 1.5 * r["edges_chance"] > 0:
        flags.append(f"Detector edges cross {r['on_edges']:.0%} of the galaxy.")
    seam = max(filters, key=lambda f: r[f]["seam"])
    if r[seam]["n_tiles"] > 1:
        flags.append(f"Joined from {r[seam]['n_tiles']} tiles; largest step {r[seam]['seam']:.4f} MJy/sr ({seam}).")
    neg = sum(r[f]["negative"] for f in filters)
    if neg:
        flags.append(f"{neg} bad (negative) pixels across the three filters.")
    cards.append(dict(k=k, name=name, seen=seen, guess=guess, flags=flags, ra=f"{r['ra']:.4f}", dec=f"{r['dec']:.4f}",
                      width=f"{r['width']:.0f}", colour=f"{r['F062-F158']:.2f}"))
json.dump(cards, open(src / "cards.json", "w"), indent=1)
slopes = [max(r[f]["slope_vs_rim"] or 0 for f in ("F062", "F158", "F213")) for r in table.values()]
print(f"median worst slope/rim {np.median(slopes):.0%}, above 25%: {sum(s > .25 for s in slopes)} of {len(slopes)}")
print("edges flagged:", [c["k"] for c in cards if any("Detector" in f for f in c["flags"])])
html = Path("analysis/gallery/page_template.html").read_text(encoding="utf-8")
(page / "index.html").write_text(html.replace("/*CARDS*/[]", json.dumps(cards).replace("<", "\\u003c")), encoding="utf-8")
for c in cards: print(c["k"], c["name"], c["flags"])
