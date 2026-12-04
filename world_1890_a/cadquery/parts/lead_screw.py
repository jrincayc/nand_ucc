from lib.features import *
pitch, major, depth = 4, 20, 2.25
head_l, head_d = 40, 15
thread_l = 520
tail_l, tail_d = 60, 15
z_tail = head_l+thread_l

part = (cyl(head_d, head_l)
        .union(trap_thread(major, pitch, depth, thread_l).translate((0, 0, head_l)))
        .union(cyl(tail_d, tail_l, (0, 0, z_tail))
               .cut(box(tail_d/2-2, -2.5, z_tail+20, 3, 5, 25))))
