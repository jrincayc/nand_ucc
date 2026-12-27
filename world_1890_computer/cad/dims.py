"""Dimensions (mm) for the core-memory hardware of the world_1890_a computer.
Documented values: core in case, hole about 4 mm, height about 2.5 mm, mean magnetic path 16 mm, tape 1/16 inch wide,
22 wraps of 1/4 mil tape (WINDING.md, CORES.md).  Everything marked CHOICE is a layout decision made here, not simulated or measured."""
import math
TAPE_W = 25.4 / 16              # tape width
TAPE_T = 0.25 * 0.0254          # tape thickness (1/4 mil)
WRAPS = 22
MEAN_PATH = 16.0
TAPE_DM = MEAN_PATH / math.pi   # mean diameter of the tape ring, 5.09
TAPE_RI = TAPE_DM / 2 - WRAPS * TAPE_T / 2
TAPE_RO = TAPE_DM / 2 + WRAPS * TAPE_T / 2
HOLE_D = 4.0                    # through hole of the case (documented)
CASE_H = 2.5                    # documented
CASE_OD = 7.0                   # CHOICE: tube wall 0.4, cavity 0.6 mm radial, outer wall 0.5
TUBE_OD = 4.8                   # CHOICE
FLOOR = 0.3                     # CHOICE: case floor and lid thickness
PITCH = 14.0                    # CHOICE: grid pitch on a plate (core 7 mm plus room for wires and the 10-turn coils)
N = 16                          # cores per side on a plate
PLATE_T = 3.0                   # CHOICE
MARGIN = 14.0                   # CHOICE
PLATE = (N - 1) * PITCH + 2 * MARGIN + CASE_OD   # plate side
STACK_PITCH = 14.0              # CHOICE: space between plates in a stack (access for threading and wiring)
RAM_PLATES = 9                  # 1 select plate + 8 bit planes (RAM_LSM.md: 256 words x 8 bits)
ROM_PLATES = 16                 # 16 sense groups of 256 word cores (ROM.md R5)
