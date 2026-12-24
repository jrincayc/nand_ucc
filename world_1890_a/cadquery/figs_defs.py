"""Figure definitions for report_figs.py.  Each takes the report_figs module R."""
import numpy as np, os
FIGS = {}
def fig(f): FIGS[f.__name__] = f; return f

_MEM = {}
def lathe_solids(names=None, zc=-330.0, c=0.0, r=45.5):
    """the lathe as view.py --gearbox --drive --power; built once and kept as BREP files in /tmp/rep/brep for later runs"""
    import cadquery as cq
    bd = "/tmp/rep/brep"; os.makedirs(bd, exist_ok=True)
    if not _MEM:
        if os.path.exists(bd+"/_done"):
            for f in os.listdir(bd):
                if f.endswith(".brep"): _MEM[f[:-5]] = cq.Workplane("XY").newObject([cq.Shape.importBrep(bd+"/"+f)])
        else:
            import lathe, gearbox, spindle_drive, halfnut, carriage_power
            d = dict(lathe.items(zc, c, False, r))
            d.update(gearbox.items()); d.update(spindle_drive.items()); d.update(halfnut.items(zc, False)); d.update(carriage_power.fixed()); d.update(carriage_power.moving(zc))
            for k, v in d.items():
                v.val().exportBrep(bd+"/"+k+".brep"); _MEM[k] = v
            open(bd+"/_done", "w").write("1")
    return {k: v for k, v in _MEM.items() if names is None or k in names}

@fig
def chuck_cut(R):
    names = ("spindle", "ring", "jaw0", "jaw1", "jaw2", "front_block", "front_cap", "worm", "worm_collar", "plunger", "spacer", "nut0", "nut1", "nut_cam", "thrust_sleeve", "front_bush_lo", "front_bush_up", "stud", "pin0", "pin1", "pin2", "worm_shaft")
    objs = R.sectioned(lathe_solids(names), 0, 0.0)
    lab = [("spindle nose", "spindle", (0.30, 0.10)), ("front block", "front_block", (0.45, 0.88)), ("cam ring (three spiral slots)", "ring", (0.55, 0.10)),
           ("soft jaw", "jaw0", (0.72, 0.22)), ("worm that turns the ring", "worm", (0.60, 0.32)), ("detent plunger (locks spindle)", "plunger", (0.03, 0.82)), ("jaw pin", "pin0", (0.72, 0.62))]
    view(R, objs, "chuck_cut", (1.0, 0.04, 0.0), (0, 0, 20), 700, lab, title="Headstock front and chuck, cut along the axis (cut faces pale)", angle=26)

@fig
def chuck_front(R):
    names = ("spindle", "ring", "jaw0", "jaw1", "jaw2", "front_block", "front_cap", "worm", "plunger", "pin0", "pin1", "pin2")
    objs = R.sectioned(lathe_solids(names), 2, -45.0, keep_low=False)   # a section across the jaws, looking toward the spindle
    lab = [("soft jaw (cut)", "jaw0", (0.03, 0.80)), ("soft jaw (cut)", "jaw1", (0.60, 0.88)), ("cam ring with 3 spiral slots", "ring", (0.03, 0.15)), ("worm", "worm", (0.55, 0.06)), ("spindle bore", "spindle", (0.60, 0.45))]
    view(R, objs, "chuck_front", (0.0, 0.0, -1.0), (0, 0, -45), 900, lab, title="Chuck section across the jaws at z -45, seen from the work side", angle=18, size=(1200, 1000))

# ---------------------------------------------------------------- arm solids (dock frame), cached as BREP
def arm_solids(lift=250.0, ext=140.0):
    import cadquery as cq
    bd = "/tmp/rep/armbrep"; os.makedirs(bd, exist_ok=True)
    if not os.path.exists(bd+"/_done"):
        import stations
        d = stations.arm_dock(0, lift, ext)
        for k, v in d.items(): v.val().exportBrep(bd+"/"+k+".brep")
        open(bd+"/_done", "w").write("1")
    return {f[:-5]: cq.Workplane("XY").newObject([cq.Shape.importBrep(bd+"/"+f)]) for f in os.listdir(bd) if f.endswith(".brep")}

def view(R, objs, name, d, focus, dist, labels=(), title=None, size=(1500, 950), angle=30, **kw):
    d = np.array(d, float); d /= np.linalg.norm(d); f = np.array(focus, float)
    L = []
    for text, nm, pos, *off in labels:
        L.append((text, nm, pos))
    R.render(objs, os.path.join(R.OUT, name+".png"), cam_pos=tuple(f+d*dist), focus=tuple(f), view_angle=angle, size=size, labels=L, title=title, **kw)

@fig
def overview(R):
    objs = R.lathe_objs(zc=-330, r=R.R_SHUT)+R.station_objs()+R.arm_objs()+[R.bar_obj(-57.0, 370.0, 47.5)]
    lab = [("headstock", "front_block", (0.03, 0.10)), ("chuck jaws", "jaw0", (0.03, 0.22)), ("saddle and turret", "t_body", (0.03, 0.34)),
           ("bed", "bar_front", (0.03, 0.46)), ("spindle motor", "motor", (0.03, 0.58)),
           ("transfer arm: column, boom, wrist, gripper", "boom_tube", (0.55, 0.06)), ("rail car", "car_frame_l", (0.74, 0.90)),
           ("input station", "in_plate", (0.30, 0.90)), ("output station", "out_plate", (0.03, 0.90))]
    view(R, objs, "overview", (0.55, 0.85, 0.25), (450, 100, -330), 3600, lab, title="World_1890-A lathe cell: lathe, transfer arm on its rail car, and the two stations", angle=30)

@fig
def lathe_labelled(R):
    objs = R.lathe_objs(zc=-330, r=R.R_SHUT)
    lab = [("spindle", "spindle", (0.60, 0.06)), ("chuck jaws", "jaw0", (0.78, 0.06)), ("headstock block", "front_block", (0.45, 0.06)),
           ("spindle drive plate", "sd_plate0", (0.03, 0.06)), ("main motor", "motor", (0.03, 0.18)), ("thread gearbox", "plate_a", (0.03, 0.30)),
           ("bed bars", "bar_front", (0.45, 0.93)), ("lead screw", "lead_screw", (0.65, 0.93)), ("saddle", "saddle", (0.25, 0.93)),
           ("turret tower", "t_body", (0.84, 0.30)), ("chip bin", "chip_bin", (0.84, 0.42)), ("cross-slide module", "x_module", (0.84, 0.54))]
    view(R, objs, "lathe_labelled", (-0.55, 0.55, 0.35), (200, -40, -120), 2400, lab, title="The lathe: parts named")

@fig
def head_cut(R):
    names = ("spindle", "ring", "jaw0", "jaw1", "jaw2", "front_block", "rear_block", "front_cap", "rear_cap", "front_bush_lo", "front_bush_up", "rear_bush_lo", "rear_bush_up",
             "keeper_f", "keeper_r", "nut0", "nut1", "g_spindle", "pulley", "worm", "worm_collar", "worm_shaft", "plunger", "pin0", "pin1", "pin2", "stud",
             "detent_coil", "detent_cup", "detent_disc", "detent_spring", "det_sleeve", "det_bcap", "det_brush")
    objs = R.sectioned(lathe_solids(names), 0, 0.0)
    lab = [("spindle (26 mm bore)", "spindle", (0.30, 0.10)), ("front bearing (two-piece bush)", "front_bush_up", (0.55, 0.10)), ("rear bearing", "rear_bush_lo", (0.03, 0.22)),
           ("pulley (belt from drive)", "pulley", (0.03, 0.36)), ("headstock front block", "front_block", (0.45, 0.88)), ("preload nuts", "nut0", (0.03, 0.82)),
           ("spindle gear", "g_spindle", (0.03, 0.62)), ("cam ring", "ring", (0.75, 0.12)), ("chuck jaws", "jaw0", (0.75, 0.24)), ("detent plunger", "plunger", (0.72, 0.78))]
    view(R, objs, "head_cut", (1.0, 0.05, 0.0), (0, -10, 130), 850, lab, title="Headstock cut along the spindle axis (cut faces pale)", angle=28)

@fig
def carriage_cut(R):
    names = ("saddle", "cross_slide", "cross_gib", "way_gib", "cross_nut", "cross_screw", "bar_front", "bar_rear", "apron", "t_body", "t_base", "t_post", "t_bridge", "t_ring", "t_nut", "t_locknut",
             "t_spring0", "t_spring1", "t_spring2", "t_spring3", "turning_holder", "boring_holder", "parting_holder", "probe_holder", "bit", "wbush0", "wbush1", "lead_screw", "half_n", "half_p", "nut_cam", "base", "t_cpinion", "t_ipinion")
    objs = R.sectioned(lathe_solids(names), 2, -330.0, keep_low=True)
    lab = [("saddle", "saddle", (0.03, 0.78)), ("cross slide", "cross_slide", (0.03, 0.40)), ("turret tower", "t_body", (0.70, 0.10)), ("tool holder and bit", "turning_holder", (0.70, 0.30)),
           ("bed bar (on edge)", "bar_front", (0.03, 0.90)), ("lead screw and half nut", "lead_screw", (0.55, 0.90)), ("cross screw", "cross_screw", (0.03, 0.60))]
    view(R, objs, "carriage_cut", (0.0, 0.12, 1.0), (20, -30, -330), 600, lab, title="Carriage section across the saddle and turret at z -330 (looking toward the tailstock end)", angle=28)

@fig
def arm_labelled(R):
    objs = R.arm_objs(phi=-90.0, ext=100.0, lift=300.0, jaws=0.0)+R.station_objs()[:0]
    lab = [("dock base and latch", "arm_base", (0.03, 0.88)), ("turntable and worm rim", "arm_table", (0.03, 0.70)), ("turntable drive module", "tt_module", (0.03, 0.52)),
           ("collector rings", "turn_col_ring0", (0.03, 0.34)), ("lift columns (two rods)", "col_rod0", (0.03, 0.16)),
           ("lift module", "mod_lift", (0.70, 0.07)), ("carriage", "col_carriage", (0.70, 0.22)), ("boom tube", "boom_tube", (0.70, 0.37)), ("boom module", "bm_module", (0.70, 0.52)),
           ("wrist head", "wrist_head", (0.70, 0.67)), ("gripper body and module", "tool.grip_body", (0.70, 0.82))]
    view(R, objs, "arm_labelled", (0.85, 0.30, -0.55), (720, 400, -230), 2900, lab, title="The transfer arm (turntable at -90 degrees, boom extended 100, lift 300)", angle=30)

@fig
def arm_cut(R):
    import cadquery as cq
    sol = arm_solids(250.0, 140.0)
    objs = R.sectioned(sol, 1, 0.0, groups={k: "arm" for k in sol}, keep_low=True, M=R.TO_LATHE)
    lab = [("dock plate and latch", "arm_base", (0.03, 0.90)), ("turntable", "arm_table", (0.03, 0.78)), ("collector drum and rings", "arm_drum", (0.03, 0.66)),
           ("column rods", "col_rod0", (0.70, 0.40)), ("lift module", "mod_lift", (0.70, 0.08)), ("boom tube", "boom_tube", (0.03, 0.12)), ("ram, telescopes in the tube", "ram_tube", (0.03, 0.24)),
           ("wrist head (roll axis)", "wrist_head", (0.03, 0.36))]
    view(R, objs, "arm_cut", (0.0, 0.1, -1.0), (1000, 400, -390), 3000, lab, title="Arm cut along the boom (turntable at 0 degrees, boom reach 750, lift 250)", angle=30)

def tool_solids():
    import cadquery as cq
    bd = "/tmp/rep/toolbrep"; os.makedirs(bd, exist_ok=True)
    if not os.path.exists(bd+"/_done"):
        import arm, stations, pickle
        F = pickle.load(open("/tmp/animC/anim_cache.pkl", "rb"))["F"]
        t = arm.tool(0, 0, F["roll"], "barpad", 0.0, 39)
        for k, v in t.items(): v.translate((0, 0, F["z0"]+91.5+stations.DRUM)).val().exportBrep(bd+"/"+k+".brep")
        open(bd+"/_done", "w").write("1")
    return {f[:-5]: cq.Workplane("XY").newObject([cq.Shape.importBrep(bd+"/"+f)]) for f in os.listdir(bd) if f.endswith(".brep")}

def tool_world(R):
    """tool solids moved to the chuck pose (bar along the lathe z)"""
    import cadquery as cq
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    M = R.TOOLM(R.F["phi"], R.F["ext"], R.F["lift"])
    tr = gp_Trsf(); tr.SetValues(*[float(M[i, j]) for i in range(3) for j in range(4)])
    out = {}
    for k, w in tool_solids().items():
        s = BRepBuilderAPI_Transform(w.val().wrapped, tr, True).Shape()
        out[k] = cq.Workplane("XY").newObject([cq.Shape.cast(s)])
    return out

@fig
def gripper(R):
    objs = [o for o in R.arm_objs() if o.group == "tool"]+[R.bar_obj(-57.0, 370.0, 47.5)]
    lab = [("gripper body", "tool.grip_body", (0.03, 0.12)), ("axis module (motor, clutch, gears)", "tool.grip_module", (0.03, 0.26)), ("screw", "tool.grip_screw", (0.03, 0.40)),
           ("jaw with V pad", "tool.jaw_n", (0.70, 0.12)), ("jaw with V pad", "tool.jaw_p", (0.70, 0.26)), ("tool-change coupling", "tool.cpl_hub", (0.70, 0.40)), ("bar d95", "bar", (0.70, 0.90))]
    view(R, objs, "gripper", (0.9, 0.7, -0.2), (0, 100, -242), 900, lab, title="Gripper holding a d95 bar at its centre (pipe-grip V pads)", angle=30)

@fig
def gripper_cut(R):
    import cadquery as cq
    sol = tool_world(R)
    bar = cq.Workplane("XY").newObject([cq.Solid.makeCylinder(47.5, 370.0, cq.Vector(0, 0, -427.0), cq.Vector(0, 0, 1))])
    sol["bar"] = bar
    objs = R.sectioned(sol, 2, -242.0, groups={k: "tool" for k in sol}, keep_low=True)
    for o in objs:
        if o.name == "bar": o.group = "stock"; o.rgb = (0.55, 0.62, 0.72)
    lab = [("bar d95", "bar", (0.03, 0.85)), ("jaw pad with serrations", "jaw_n", (0.03, 0.15)), ("jaw pad", "jaw_p", (0.60, 0.15)), ("screw", "grip_screw", (0.60, 0.45))]
    view(R, objs, "gripper_cut", (0.0, 0.0, 1.0), (0, 100, -242), 900, lab, title="Section across the bar at its centre, z -242: jaws closed on the d95 bar", angle=30)
