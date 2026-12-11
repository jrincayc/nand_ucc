# Insulating sleeve for a contact (hard rubber or fibre tube): OD12, ID6.2. Variants: in the hub (40), standing on the tool (66).
from lib.features import *

def make(l=40):
    return cyl(12, l).cut(cyl(6.2, l))
variants = {"hub": (40,), "post": (66,)}
part = make()
