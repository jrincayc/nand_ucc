# Brass quill lock plug, end shaped to the quill. Quill axis along z at the origin.
from lib.features import *

part = cyl(9.9, 14, (-22, 0, 0), (1, 0, 0)).cut(cyl(22, 12, (0, 0, -6)))
