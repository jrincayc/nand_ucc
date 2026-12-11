# Steel channel carrying the boom conductor strip on the tube's +y side. Boom frame: x 120..470, web y 95..105, legs y 80..95 at z +-30..40.
from lib.features import *

part = box(120, 95, -40, 350, 10, 80).union(box(120, 80, -40, 350, 15, 10)).union(box(120, 80, 30, 350, 15, 10))
