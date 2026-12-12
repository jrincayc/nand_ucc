# The axis module (MODULE.md v2): a case of 125 x 80 x 80 with the output shaft on the centre of one 80 x 80 end face.
# mod_box places it by the centre of the output end face and the direction the shaft points; the body lies behind the face.
import cadquery as cq

L, W = 125.0, 80.0

def mod_box(face, axis):
    """face = (x, y, z) centre of the output end face; axis = '+x', '-x', '+y', '-y', '+z' or '-z' (the way the shaft points)."""
    sign = 1 if axis[0] == "+" else -1
    k = "xyz".index(axis[1])
    dims = [W, W, W]
    dims[k] = L
    lo = [face[i]-W/2 for i in range(3)]
    if k == "xyz".index(axis[1]):
        lo[k] = face[k]-L if sign > 0 else face[k]
    return cq.Workplane().box(*dims, centered=False).translate(tuple(lo))
