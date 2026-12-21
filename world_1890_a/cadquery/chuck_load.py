# STALE since README step 119 (the gripper takes the bar itself, see animate.py): long cradle (bar) with the hook gripper swung to the chuck (README step 59): usage  CC=60 python chuck_load.py -228   (work centre z; saddle parked at -480, cross slide c from CC)
import sys, math; sys.path.insert(0,'.')
import importlib, cadquery as cq
CC=float(__import__("os").environ.get("CC","0"))
import swing, lathe, stations, gripper
m = lambda n: importlib.import_module("parts."+n)
cr = m("cradle_plate"); up = m("seat_pad").make.__defaults__[1]
d=95; wk=gripper.work("long", d); zw=wk.val().BoundingBox().zmax-d/2     # work axis height in station frame
drop=m("grip_jaw").variants["bar"][0]; zb=up-2-12+drop
yb=zb-zw
print("body bottom to work axis", yb, "work axis above cradle top", zw-(up+cr.t))
st=stations.station("long")
def place(Zc):
    out={}
    for k in ("cradle","vee0","vee1"):
        out["cr_"+k]=st[k].rotate((0,0,0),(1,0,0),-90).translate((0,-zw*0+ -zw,Zc)) if False else st[k].rotate((0,0,0),(1,0,0),-90).translate((0,-0,Zc))
    return out
# station frame: z up (0 at plate face); work axis at z=zw. After rotate about x by -90: y_new=z, z_new=-y. shift y by -zw so axis is y=0.
def place(Zc):
    return {"cr_"+k: st[k].rotate((0,0,0),(1,0,0),-90).translate((0,-zw,Zc)) for k in ("cradle","vee0","vee1")}
def bar(Zc): return cq.Workplane().add(cq.Solid.makeCylinder(d/2,370,cq.Vector(0,0,Zc-185),cq.Vector(0,0,1)))
for Zc in [float(a) for a in sys.argv[1:]]:
    it=lathe.items(-480,CC,station=0); base={**it,**stations.items(arm=False)}
    p=swing.pose(0,Zc,yb,"bar",180,f"gripper bar, work centre z {Zc}",1)
    if not p: continue
    w={**place(Zc),"work":bar(Zc)}
    swing.clash(p,{**base,**{k:v for k,v in w.items() if k!="work"}},f"z {Zc} arm vs lathe+cradle")
    ov=[(k,round(v.val().intersect(w["work"].val()).Volume(),0)) for k,v in base.items() if not k.startswith(("jaw","pin")) and v.val().intersect(w["work"].val()).Volume()>0.5]
    print("  work vs lathe:",ov); sys.stdout.flush()
