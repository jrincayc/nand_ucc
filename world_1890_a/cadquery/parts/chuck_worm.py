from lib.features import *
# axis z; single start, module 2; square key socket in one end
od, depth, pitch, thread_l = 20, 4.4, 6.2832, 30
journal_d, journal_l, socket = 10, 14, 5
part = (cyl(journal_d, journal_l)
        .union(trap_thread(od, pitch, depth, thread_l).translate((0, 0, journal_l)))
        .union(cyl(journal_d, journal_l, (0, 0, journal_l+thread_l)))
        .cut(box(-socket/2, -socket/2, 0, socket, socket, 10)))
