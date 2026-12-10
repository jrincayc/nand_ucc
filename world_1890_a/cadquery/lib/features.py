# Shared feature library. Units mm. Turned parts lie along +z.
import math
import cadquery as cq

def cyl(d, l, p=(0, 0, 0), dir=(0, 0, 1)):
    return cq.Workplane().add(cq.Solid.makeCylinder(d/2, l, cq.Vector(*p), cq.Vector(*dir)))

def box(x, y, z, dx, dy, dz):
    return cq.Workplane().box(dx, dy, dz, centered=False).translate((x, y, z))

# segs = [(diameter, length), ...] stacked from z=0
def turned(segs):
    pts, z = [(0, 0)], 0
    for d, l in segs:
        pts += [(d/2, z), (d/2, z+l)]
        z += l
    return cq.Workplane("XZ").polyline(pts + [(0, z)]).close().revolve(360, (0, 0), (0, 1))

# external keyseat on a shaft of diameter d, pointing +x
def keyseat(d, w, depth, z, l):
    return box(d/2-depth, -w/2, z, depth+1, w, l)

# n holes on a pitch circle, drilled along +z
def pcd_holes(n, pcd, d, depth, z, a0=0):
    return (cq.Workplane().workplane(offset=z)
            .polarArray(pcd/2, a0, 360, n).circle(d/2).extrude(depth))

# female dovetail section opening toward -z, running along x
def dovetail_slot(w, depth, ang, l, y=0):
    s = depth/math.tan(math.radians(ang))
    return (cq.Workplane("YZ").center(y, 0)
            .polyline([(-w/2, 0), (w/2, 0), (w/2+s, depth), (-w/2-s, depth)])
            .close().extrude(l))

# Trapezoidal 30 degree external thread, single start, right hand.
def trap_thread(d, p, h, l):
    r1, ri = d/2, d/2-h-0.05      # ridge roots slightly inside the core
    crest = 0.366*p
    root = crest + 2*(r1-ri)*math.tan(math.radians(15))
    ridge = (cq.Workplane("XZ")
             .polyline([(ri, -root/2), (r1, -crest/2), (r1, crest/2), (ri, root/2)])
             .close()
             .sweep(cq.Workplane().add(cq.Wire.makeHelix(p, l+2*p, ri)), isFrenet=True)
             .translate((0, 0, -p)))
    core = cyl(d-2*h, l+4*p, (0, 0, -2*p)).rotate((0, 0, 0), (0, 0, 1), 37)  # avoid seam clash
    return core.union(ridge).intersect(box(-d, -d, 0, 2*d, 2*d, l))

# flat bar of width w and height h from z0, running from the origin to (sx, sy) and extra beyond it
def bar(sx, sy, w, h, z0, extra=0):
    return (box(0, -w/2, z0, math.hypot(sx, sy)+extra, w, h)
            .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(sy, sx))))
