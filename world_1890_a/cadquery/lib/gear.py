# 20 degree involute spur gear blank with teeth; one tooth centred on +x.
import math
import cadquery as cq

def profile(m, z, thin=0.08):
    rp, rb = m*z/2, m*z/2*math.cos(math.radians(20))
    ra, rf = rp+m, rp-1.25*m
    inv = lambda r: math.tan(math.acos(rb/r))-math.acos(rb/r)
    half = (math.pi*m/2-thin)/(2*rp)           # half tooth angle on the pitch circle
    rs = max(rb, rf)
    flank = [(r, half+inv(rp)-inv(r)) for r in (rs+(ra-rs)*i/5 for i in range(6))]
    pts = []
    for k in range(z):
        c = 2*math.pi*k/z
        side = [(rf, -flank[0][1])] + [(r, -a) for r, a in flank] + [(r, a) for r, a in reversed(flank)] + [(rf, flank[0][1])]
        for r, a in side:
            p = (r*math.cos(c+a), r*math.sin(c+a))
            if not pts or math.dist(p, pts[-1]) > 1e-6:
                pts.append(p)
    return pts

def spur(m, z, width, thin=0.08, ch=0):
    """ch: 45 degree chamfer of the tooth ends (radial and axial size), so a sliding gear can ride into mesh."""
    g = cq.Workplane().polyline(profile(m, z, thin)).close().extrude(width)
    if ch:
        ra = m*z/2+m
        cone = (cq.Workplane("XZ").polyline([(0, 0), (ra-ch, 0), (ra+0.01, ch+0.01), (ra+0.01, width-ch-0.01), (ra-ch, width), (0, width)])
                .close().revolve(360, (0, 0), (0, 1)))
        g = g.intersect(cone)
    return g

def helical(m, z, width, beta, thin=0.08):
    """right-hand helical gear of transverse module m (the worm wheel of a worm of axial module m); helix angle beta (deg) at the pitch circle."""
    rp = m*z/2
    twist = math.degrees(width*math.tan(math.radians(beta))/rp)
    return cq.Workplane().polyline(profile(m, z, thin)).close().twistExtrude(width, -twist)
