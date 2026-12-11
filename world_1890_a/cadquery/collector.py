# Collector stack on a d30 pin end (wrist roll pin, turntable pivot pin): sleeve, four rings, five insulating washers. Stack bottom at z0.
import importlib
m = lambda n: importlib.import_module("parts."+n)

def stack(z0=0):
    out = {"col_sleeve": m("col_sleeve").part.translate((0, 0, z0))}
    for k in range(5):
        out[f"col_spacer{k}"] = m("col_spacer").part.translate((0, 0, z0+9*k))
    for k in range(4):
        out[f"col_ring{k}"] = m("col_ring").part.rotate((0, 0, 0), (0, 0, 1), 90*k).translate((0, 0, z0+3+9*k))
    return out
