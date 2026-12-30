import sys,json;sys.path.insert(0,"analysis/standouts")
import numpy as np
from PIL import Image
from astropy.cosmology import Planck18
from final import T,F
import render
FIELD={1061:"Abell 3128 field",1062:"Euclid Deep Field South",1049:"COSMOS field",1060:"Fornax A field"}
G="NASA/IPAC Extragalactic Database (NED)"
# id,key,name,seen,interpretation,redshift,redshift kind,sourced fact,warning,look here [x,y,r] skipped
C=[
("Mergers","m1","The collision","Two bright cores almost touching, with dark dust lanes, blue edges and a huge lopsided haze.","Two galaxies in the last stages of joining.",None,"","",""),
("Mergers","m2","The bridge","Two orange cores side by side. A long arm curves off one, and a broad fan of light spreads from the other.","Both galaxies are being pulled apart as they fall together. Neither shows much blue, so they were probably old and gas-poor.",None,"","",""),
("Mergers","m3","The question mark","A ringed spiral with one wide, broken tail that hangs far below it.","A tidal tail, drawn out by a close pass.",None,"","",""),
("Mergers","m4","The scarf","A bright spiral wrapped in loose, off-centre loops, with small galaxies along them.","The loops may be a smaller galaxy that was torn apart in orbit.",.189187,"spec","",""),
("Mergers","m5","Shells","A smooth galaxy with sharp-edged shells and one big faint loop below.","Shells like these are usually what is left after a small galaxy falls almost straight in.",None,"","","Faint spikes from a star cross the left side. The shells and loop don't follow them."),
("Mergers","m6","The spill","A smooth oval galaxy with a wide, folded plume pouring out of one side.","Stars thrown out by a merger.",.062573,"spec","",""),
("Mergers","m7","The waterfall","A long pale tail falls from a small distorted galaxy, right beside a big smooth one.","The big galaxy may be stripping the small one.",.05773,"spec","","The distance is for one galaxy in the frame. I have not confirmed that both are at the same distance."),
("Mergers","m8","The afterglow","A round galaxy with ripples in its halo, and broad wings of light to the lower left and right.","A merger that is nearly finished.",.061179,"unsure","","The black specks are missing pixels. Few exposures cover this spot."),
("Mergers","m9","The plume","A swirling disk with a bright straight streak at the top and a wide plume at the lower right.","A galaxy that has recently swallowed, or is swallowing, a neighbour.",.143159,"photo","",""),
("Mergers","m10","The tangle","Two bright galaxies in one distorted envelope, a third below, and faint loops around all of them.","Several galaxies interacting at once.",.29135,"spec","","The distance is for one galaxy in the frame, not all three."),
("Lenses","l1","The Einstein ring","A nearly complete ring of blue and red arcs around a tight knot of orange galaxies.","The knot is the lens. Its shared gravity bends the light of galaxies behind it.",.66,"photo","Published lens: DES J0352-4928 (Diehl et al. 2017).",""),
("Lenses","l2","The giant arc","A thin, beaded blue arc sweeping around a huge orange galaxy.","The beads may be separate star-forming clumps in one stretched galaxy.",.43961,"spec","Published lens: DES J0330-5228. NED lists the arc at redshift 1.45, far behind the cluster.",""),
("Lenses","l3","The cross","Red images on an arc around a red galaxy, with another on the opposite side.","One distant galaxy seen several times.",.96085,"spec","Published lens in the COSMOS field (Faure et al. 2008, 0050+4901).","Only two filters exist here, so the colours carry less information."),
("Lenses","l4","The horseshoe","A blue ring, about three quarters closed, around a small red galaxy.","The best new lens candidate from this search. It could instead be an ordinary ring of young stars around a red core. Distances for both parts would settle it.",None,"","","Not confirmed. I did not find it graded A or B in the Euclid Q1 lens list. That doesn't make it a discovery: I haven't checked every catalog."),
("Lenses","l5","The hidden ring","A smooth orange galaxy with a small faint blue ring close to its centre.","The lens galaxy outshines its ring.",None,"","Published candidate: grade A in the Euclid Q1 lens list.","Subtle. Look just outside the bright core."),
("Lenses","l6","The halo","A red core with a bright, uneven ring wrapped tightly around it.","Could be mistaken for a small spiral.",None,"","Published candidate: grade A in the Euclid Q1 lens list.","Subtle. The picture alone would not convince me."),
("Lenses","l7","The eyebrow","A short, bright blue arc just above an orange galaxy, with a small blue image to the right.","The arc and the small image may be the same galaxy, seen twice.",None,"","Published candidate: grade B in the Euclid Q1 lens list.",""),
("Lenses","l8","The bull's-eye","A red core inside a broken ring with blue patches.","A lens, or a face-on disk with a star-forming ring.",None,"","Published candidate: grade B in the Euclid Q1 lens list.","Subtle."),
("Lenses","l9","The hook","A blue arc curls over the top of a red galaxy.","Looks like a lensed arc. It could also be a single spiral arm.",None,"","","Candidate from this search only. Not confirmed."),
("Lenses","l10","The smile","A thin straight-ish blue streak just below a round, smooth galaxy.","Could be a lensed arc, or a small edge-on galaxy that happens to lie there.",None,"","","Candidate from this search only. Not confirmed."),
("Oddballs","o1","The tadpole","A round orange galaxy with one long, narrow, curving tail.","A tail this thin and single is unusual. It may be a small galaxy pulled into a string.",None,"","",""),
("Oddballs","o2","The lollipop","Two merged orange blobs with a dusty bar across one, and a faint broad trail below.","A merger of old galaxies, seen along its direction of travel.",None,"","","The thin line that crosses the trail is a star spike. The trail itself shows in all three filters."),
("Oddballs","o3","The comet","A dusty edge-on disk with a glowing blue cloud at one end.","Either a companion being hit by the disk, or a second galaxy that just lines up.",.1947,"spec","",""),
("Oddballs","o4","The swan","A small yellow galaxy stretched into a long S, right beside a big spiral.","Something is pulling it apart. The spiral beside it is the obvious suspect, if the two are at the same distance.",None,"","",""),
("Oddballs","o5","The bow wave","A blue galaxy with a detached, crescent-shaped sheet of light on one side.","The crescent looks like a shell or a stream seen side-on.",None,"","","It shows in all three filters."),
("Oddballs","o6x","The archer's bow","A long blue curve with a bright knot in the middle, near a giant orange galaxy.","It could be a stretched lens arc, or a galaxy bent by its surroundings. I can't tell which.",None,"","NED lists a radio source (SUMSS J035651-492559) about 5″ from the frame centre.",""),
("Oddballs","o7","The integral sign","A bright lens-shaped galaxy with faint wings that bend in opposite directions.","A disk strongly warped by a neighbour.",.08417,"spec","",""),
("Oddballs","o9","The golden chain","Several orange galaxies strung together inside one glow.","The central galaxies of a cluster, merging. This one is here because you liked the golden cluster.",.58,"unsure","A published galaxy cluster is centred here (J0328-5240).",""),
("Oddballs","o10","The warped blade","An edge-on disk whose dark dust lane is bent and doesn't match the disk's tilt.","Dust and gas may have come in from outside, at a different angle.",.120617,"spec","",""),
("Oddballs","o11","The impostor","A swarm of blue points, with orange galaxies showing through.","Not a galaxy at all. A search for faint fuzzy things would pick it up, so it is a useful trap.",None,"","This is Arp-Madore 1, a star cluster on the far edge of the Milky Way, about 400,000 light-years away.",""),
("Rings and jellyfish","j1","Jellyfish one","A ragged blue galaxy with knotty blue strands hanging below it.","The best jellyfish of the three. Cluster gas may be pushing its own gas out, and stars are forming in the strands.",.06127,"spec","",""),
("Rings and jellyfish","j2","Jellyfish two","A clumpy blue disk with a knotty plume at the top and a faint trail at the bottom.","Probably losing gas, but a passing galaxy could do this too.",.06314,"spec","",""),
("Rings and jellyfish","j3","Jellyfish three","A blue spiral with fine threads streaming to the upper left.","The threads all trail to one side, which fits a galaxy falling through the cluster.",.059621,"spec","","The straight line is a star spike. The smooth galaxy at the lower left is listed at a slightly different distance."),
("Rings and jellyfish","r1","The double ring","A glowing inner ring around a smooth core, and a second, faint ring far outside it.","Rings like this usually come from a galaxy's own rotation, not from a collision.",.065615,"spec","",""),
("Rings and jellyfish","r3","The racetrack","A tilted oval ring with a wide, pale outer ring.","Also a calm, rotation-made ring.",.059271,"spec","",""),
("Ghostly","g1","The dandelion","A round, faint blue cloud, grainy at the edges.","A dwarf galaxy. Some of the grain may be its brightest individual stars.",.00526,"spec","",""),
("Ghostly","g2","The seed","A long, even blue oval with almost no centre.","A dwarf galaxy seen from the side.",.013956,"spec","Catalogued as FCCB 0138.",""),
("Ghostly","g3","The breath","A small, very faint blue disk, barely above the background.","Probably a dwarf galaxy. The most ghostly of the five.",None,"","","At the limit of what these images show. The area around it is patchy."),
("Ghostly","g4","The moon","A round, pale disk with a slightly brighter rim on one side and no bright centre.","A faint, thin disk galaxy.",None,"","",""),
("Ghostly","g5","The smudge","A small bright spot inside a wide, tilted veil of light.","A dwarf with a compact centre, and a halo that may be stretched.",None,"","",""),
]
FOOL=[("f1","Not a merger","Two blue galaxies that seem to press together. Their measured redshifts are 0.042 and 0.061, so one is far behind the other."),
("f3","Not a merger","A blue disk with a small white galaxy on its edge. Redshifts 0.063 and 0.140, so this is also a line-up.")]
T["o6x"]=T["x6"]; render.S["o6x"]=render.S["x6"]; render.LOOK["o6x"]=render.LOOK["x6"]
def pics(k,i):
    for im,n in zip(render.make(k),("standard","blueyellow")):
        p=Image.fromarray((np.nan_to_num(im)[::-1]*255).astype(np.uint8)); p=p.resize((800,800),Image.LANCZOS if p.width>500 else Image.BICUBIC); p.save(f"page/{i}-{n}.jpg",quality=87)
L={"Mergers":"M","Lenses":"L","Oddballs":"O","Rings and jellyfish":"R","Ghostly":"G"}; n={}; out=[]
KIND={"spec":"measured from a spectrum","photo":"estimated from colours","unsure":"from the literature, method not stated"}
for sec,k,name,seen,guess,z,zk,src,warn in C:
    n[sec]=n.get(sec,0)+1; i=f"{L[sec]}{n[sec]}"; pics(k,i); p,r,d,w=T[k]; s=[]
    if src: s.append(src)
    if z:
        t=Planck18.lookback_time(z).value; s.append(f"Redshift {z:.3f}, {KIND[zk]} (NED). Its light left about {t*1000:.0f} million years ago." if t<1 else f"Redshift {z:.2f}, {KIND[zk]} (NED). Its light left about {t:.1f} billion years ago.")
    out.append(dict(i=i,sec=sec,name=name,seen=seen,guess=guess,src=s,warn=warn,ra=f"{r:.4f}",dec=f"{d:.4f}",w=w,field=FIELD[p]))
fl=[]
for j,(k,name,tx) in enumerate(FOOL,1): pics(k,f"X{j}"); fl.append(dict(i=f"X{j}",name=name,tx=tx,ra=f"{T[k][1]:.4f}",dec=f"{T[k][2]:.4f}",w=T[k][3]))
json.dump([out,fl],open("cards.json","w"),indent=1)
h=open(__file__.replace("page.py","page_template.html")).read().replace("/*C*/[]",json.dumps(out).replace("<","\\u003c")).replace("/*X*/[]",json.dumps(fl).replace("<","\\u003c")); open("page/index.html","w").write(h); print(len(out),n)
