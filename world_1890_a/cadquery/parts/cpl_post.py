# Contact post: brass rod d6 in a long insulating sleeve. Variants: tool half of the coupling (72.2), dock plate (62.2).
from lib.features import *

def make(l=72.2):
    return cyl(6, l)
variants = {"tool": (72.2,), "dock": (62.2,)}
part = make()
