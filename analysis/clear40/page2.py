"""Build the page of 40 galaxies chosen for clarity."""
import json,numpy as np,os,re
from astropy.cosmology import Planck18
import short,final2
L=short.L; NED=json.load(open("ned2.json"))
FIELD={"1061":"Abell 3128 field","1062":"Euclid Deep Field South","1060":"Fornax A field"}
R,I,S,B,Z="Face-on rings","Interacting","Spirals","Blades","Lenses and line-ups"
# section, key, name, seen, interpretation, extra fact, warning
C=[
(R,1870,"The smoke ring","A clean, almost empty ring with its bright core pushed to one edge, right beside a big smooth galaxy.","A collision ring: something hit the disk off-centre, and a wave of stars spread outwards. The big neighbour is the obvious suspect.",["Models of off-centre hits make this shape: an empty ring with the core moved into it (arXiv 1111.0028).","The big neighbour is the main galaxy of a cluster, at redshift 0.270 (NED). The ring has no measured distance."],"Until the ring's distance is measured, the two could be a chance line-up."),
(R,"n1433","NGC 1433","A bright bar with a tiny ringed whirl at its centre, a blue-speckled ring around the bar, and a huge pale ring outside that.","The rings mark places where the turning bar gathers gas and stars.",["A well-known nearby barred spiral with an active core (ESA)."],"The big orange star is in our own galaxy."),
(R,627,"The propeller","A dusty, twisted bar with blue-white tips, and two smooth arms that nearly close into a ring.","The bar sweeps dust along its edges and feeds gas to its ends, where new stars form.",[],""),
(R,2440,"The porthole","A pale bar sitting inside a neat, round disk with a crisp edge.","A barred galaxy with a ring that joins the ends of the bar.",[],""),
(R,2685,"The eye","An orange bar like an eyelid, set in a round ring.","A ring lined up with the bar, probably shaped by the bar's pull.",[],""),
(R,1091,"The halo","A golden centre, a dark gap, and one enormous pale-blue ring.","Old stars in the middle, younger ones in a wide outer ring.",[],"The outer ring is fainter than most here, so this one scored low on crispness."),
(R,796,"Saturn","A small, bright centre inside one thin, separate ring, tilted like Saturn.","A ringed galaxy with very little between the core and the ring.",[],"Tilted, not face-on. It was too good to leave out."),
(R,3631,"The opal","A glowing centre wrapped in two or three smooth oval rings.","A tidy, undisturbed disk whose arms have wound into near-rings.",[],""),
(R,1322,"The seashell","A bar curling into a tight inner ring, then a second, wider coil.","A barred spiral with its arms wrapped almost closed.",[],""),
(R,592,"The locket","A bright vertical bar that just touches the inside of a smooth oval ring.","A bar and the ring it probably made.",[],"Faint straight lines at the top are star spikes."),
(R,3782,"The yin-yang","A straight bar with one arm springing from each end, almost closing into a circle.","A very symmetric barred spiral, so probably undisturbed.",[],"Faint straight lines at the top are star spikes."),
(R,3912,"The orbit","A glowing oval centre, a clear gap, and a thin ring that crosses over itself.","Two tightly wound arms that overlap to look like a ring.",[],"The specks of blue are leftover bad pixels."),
(R,1449,"The doughnut","A small, plump, complete ring around an oval core.","A ringed galaxy seen almost exactly face-on.",[],""),
(R,786,"The ember","A dusty red S-shaped bar inside a pale, almost closed ring.","Dust lanes channel gas inwards along the bar.",["Catalogued as a quasar: a black hole at the centre is feeding (NED, from SDSS)."],"The tiny coloured dot at the centre is partly a filter effect. The line at lower left is a star spike."),
(I,"hook","The fishing line","A disturbed spiral trailing a long blue stream to a small spiral, which trails a second, S-shaped tail of its own.","Two galaxies pulling streams of stars out of each other during a close pass.",["The larger one has redshift 0.151 (NED), so it is far behind the Antennae, which are in the same images."],"The smaller galaxy has no measured distance, but the stream links them."),
(I,"m51","The Whirlpool (M51)","A grand spiral with dusty orange lanes and blue star clusters, and a companion at the end of one arm. Broad, faint sheets of stars spread around both.","The companion's pull helped shape the arms and threw out the faint sheets.",["About 28 million light-years away (8.58 Mpc, McQuinn and others 2016)."],"The faintest sheets include some leftover detector-edge steps, for example at lower left."),
(I,"ant","The Antennae","Two merging galaxies make a heart, with red dust, blue star clusters, and two enormous curved tails.","The tails are stars flung out as the two disks swung past each other.",["About 72 million light-years away (22 ± 3 Mpc, Schweizer and others 2008)."],"The very faintest light was cut off to hide background steps, so the tails go on further than shown. The blue star at upper right is in our galaxy."),
(I,1289,"The embrace","Two dusty, bright cores inside one swirl of pale loops.","A merger well under way: the disks have mixed, the cores have not.",[],"The straight line through it is a star spike."),
(I,1154,"The boomerang","A dusty disk with a broad, bent wing of light on one side, and a separate faint streamer on the other.","Tidal tails, pulled out by an encounter.",[],"I can't tell whether the streamer on the left belongs to it."),
(I,1473,"The slingshot","A round spiral with two long, sweeping arms. One ends exactly on a small galaxy.","The small galaxy is swinging past and drawing the arms out.",["NED lists a compact galaxy group at this spot."],"Faint arms, so this one scored lowest on crispness."),
(I,1534,"The splash","A blue spiral with a bright blue knot and a Y-shaped splinter at the edge of one arm.","A small galaxy falling in, or a piece of the arm torn loose.",[],""),
(I,3233,"The kite","A dusty edge-on galaxy with a small, S-shaped galaxy above it like a kite on a string.","The small one is being stretched as it passes.",[],"Neither galaxy has a measured distance."),
(I,4170,"The jellyfish that isn't","A bright, ringed knot with two forked tails on one side.","Two small galaxies that have almost finished merging. The forked tails are what each one threw out.",[],"I levelled a background step that runs beside the galaxy."),
(I,2821,"The scythe","A dusty orange disk with one great blue arm curling over it.","Either one badly disturbed galaxy, or an edge-on disk crossing in front of a blue spiral.",[],""),
(I,908,"The collision course","A dusty edge-on slab cutting across the face of a round, ringed galaxy.","A merger in progress, or a very neat overlap.",[],"Two thin lines of missing pixels cross the slab. I filled them from their neighbours."),
(I,848,"The ribbon","A round, bright galaxy with a thick plume curling away on each side.","Tidal tails from a recent merger.",[],"The bright star at the right edge is in our galaxy."),
(S,2152,"FCCB 0100","Dozens of fine blue arms around a warm core.","A calm spiral with many short arms, instead of two big ones.",["FCCB 0100 in the Fornax Cluster catalog, on its background list, which means it is thought to lie behind the cluster."],""),
(S,2118,"The pinwheel","Crisp, white-blue arms that break off at different angles.","One arm runs unusually straight, which hints at a past tug.",[],""),
(S,996,"The blue rose","Thick blue arms studded with bright knots, around a golden bar.","The knots are probably groups of newborn stars.",[],""),
(S,2512,"The great spiral","A big face-on spiral with loose arms, dotted all over with blue knots.","Star formation spread across the whole disk.",[],"The spiky orange star is in our galaxy."),
(S,2598,"The square","A spiral whose arms turn corners, so the disk looks nearly square.","Arms can straighten and bend where they cross a bar's rhythm. This is my oddball of the set.",[],""),
(S,953,"The question of balance","Two bright, graceful arms sweeping out of a small golden core.","A classic two-armed spiral.",[],"The faint lines at the bottom are star spikes."),
(S,81,"The figure skater","A small bright bar with two long, thin, perfectly matched arms.","So symmetric that it has probably been left alone for a long time.",[],""),
(B,2364,"The ink stroke","A razor-thin disk with a red spine and blue tips that bend opposite ways.","A warped disk, seen exactly edge-on. The bent tips hint at a past tug.",[],""),
(B,237,"The needle","A long, straight, golden sliver split by a dark red dust lane.","A thin spiral seen exactly edge-on.",["2MFGC 12829, from a catalog of flat galaxies (NED)."],""),
(B,1290,"The bow and the button","A slim disk with a peaked middle, tips that bend, and a tiny ringed spiral next to it.","A warped edge-on galaxy. The little spiral is probably far behind.",[],"Neither has a measured distance."),
(B,3770,"The flying saucer","A thin, bright disk with a glowing orange dome above and below.","An edge-on galaxy with a big bulge of old stars.",[],""),
(Z,3941,"The nested arcs","Three or four thin arcs stacked beside a bright galaxy, with a row of knots on the far side.","Very likely a strong gravitational lens: the galaxy's mass bends light from behind it into arcs. I found no record of it as a lens in NED, and that is the only place I checked.",[],"Unconfirmed. Only one filter has data at this spot, so this picture has no colour and I couldn't compare filters."),
(Z,3530,"The ring of pearls","At least six blue points spaced around a smooth red galaxy.","Possibly one distant blue galaxy, lensed into several copies. It could also be a ring of young star clusters.",[],"Unconfirmed. The points show in all four filters I checked. NED has no lens record at this spot."),
(Z,2174,"The eclipse","A blue spiral tucked against a giant golden galaxy.","A chance line-up, not a collision.",["The golden galaxy has redshift 0.063 and the spiral 0.115 (NED), so the spiral is far behind it.","A supernova, SN 1997cu, was seen in the golden one (NED)."],""),
]
POS={"n1433":(55.5062,-47.2219,506),"m51":(202.4696,47.1952,682),"ant":(180.4716,-18.8772,792),"hook":(180.5454,-18.9110,37)}
if __name__=="__main__":
    out=[]
    for n,(sec,k,name,seen,guess,src,warn) in enumerate(C,41):
        s=list(src)
        if isinstance(k,int):
            z=L[k]; ra,de=z["ra"],z["dec"]; w=final2.V[k][0]; f=FIELD.get(z["prog"],f"Roman program {z['prog']}")
            o=[q for q in NED[str(k)] if q[0]<1.6 and q[3] and q[2]!="GClstr"]
            if o and k not in(1870,2174):
                red=float(o[0][3]); t=Planck18.lookback_time(red).value; how={"S":"measured from a spectrum","P":"estimated from colours"}.get(o[0][4][0],"method not stated")
                s.append(f"Redshift {red:.3f}, {how} (NED). Its light left about "+(f"{t*1000:.0f} million" if t<1 else f"{t:.1f} billion")+" years ago.")
        else: ra,de,w=POS[k]; f="Roman program 1089"
        for t in("standard","blueyellow"): os.replace(f"page2/{k}-{t}.jpg",f"page2/{n}-{t}.jpg") if os.path.exists(f"page2/{k}-{t}.jpg") else None
        assert os.path.exists(f"page2/{n}-standard.jpg"),k
        out.append(dict(i=str(n),sec=sec,name=name,seen=seen,guess=guess,src=s,warn=warn,ra=f"{ra:.4f}",dec=f"{de:.4f}",w=w,field=f,key=k))
    json.dump(out,open("cards2.json","w"),indent=1); assert len(out)==40
    h=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"page2_template.html")).read().replace("/*C*/[]",json.dumps(out).replace("<","\\u003c")); open("page2/index.html","w").write(h); print(len(out),{s:sum(c["sec"]==s for c in out) for s in (R,I,S,B,Z)})
