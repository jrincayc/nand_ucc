# Two-hand screw of the gripper: right-hand thread on x>0, left-hand on x<0 (per specification), Tr20x4.
# Lies along +z, z=0 at the drive stub end; placed along -x with the stub at x=+205.
from lib.features import *

part = turned([(10, 25), (16, 10), (34, 6), (20, 334), (16, 10)])
