# Chip brush tool: body (as the key body), brush head, two M10 screws not drawn. Frame as the gripper (main block bottom z=0, top z=40).
import importlib
import cadquery as cq
m = lambda n: importlib.import_module("parts."+n)

def brush():
    return {"brush_body": m("brush_body").part, "brush_head": m("brush_head").part}

def check():
    d = brush()
    for k, p in d.items():
        if not p.val().isValid() or len(p.solids().vals()) != 1:
            print("invalid or multi-solid:", k)
    a, b = d["brush_body"].val(), d["brush_head"].val()
    print("overlap body/head", round(a.intersect(b).Volume(), 1), "distance", round(a.distance(b), 3))
    print(f"brush tool {sum(p.val().Volume() for p in d.values())*7.85e-6:.1f} kg (bristles as steel)")

if __name__ == "__main__":
    check()
