#!/usr/bin/env python3
"""Mock shop controller (SHOP_COMPUTER_NEEDS.md): a tape interpreter that issues commands to axis modules.
Usage: python3 make_shop.py OUTDIR   env NU=9 (units, round robin with context switch; NU=1 no switch), NOPS=30 (ops per unit tape), SEED=1
Writes OUTDIR/rom.bin and OUTDIR/expected.txt ("reg value" arm log, then final POS of unit 0)."""
import os, re, sys, random, subprocess
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, '../../..'))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
NU = int(os.environ.get('NU', 9)); NOPS = int(os.environ.get('NOPS', 30)); rng = random.Random(int(os.environ.get('SEED', 1)))
# ---- tapes: op 1 MOVE a lo hi, 2 SET o v, 3 TOOL n, 4 PROBE a, 0 END
tapes = []
for u in range(NU):
    t = []
    for _ in range(NOPS):
        r = rng.random()
        if r < .5: t.append((1, rng.randrange(4), rng.randrange(128), rng.randrange(256)))
        elif r < .75: t.append((2, rng.randrange(4), rng.randrange(256)))
        elif r < .83: t.append((3, rng.randrange(8)))
        else: t.append((4, rng.randrange(4)))
    tapes.append(t)
# ---- expected arm log from a Python model of the same semantics
log = []; posl = [0] * NU; posh = [0] * NU
for rd in range(NOPS):
    for u in range(NU):
        op = tapes[u][rd]
        if op[0] == 1:
            a, lo, hi = op[1:]; b = 0xF0 + 4 * a - 0xF0
            log += [(4 * a, lo), (4 * a + 1, hi), (4 * a + 2, 1)]
            s = posl[u] + lo; posl[u] = s & 255; posh[u] = (posh[u] + hi + (s >> 8)) & 255
        elif op[0] == 2: log.append((op[1], op[2]))
        elif op[0] == 3: log += [(12, op[1]), (13, 1)]
        elif op[0] == 4: log.append((14 - 0, 0x80 | op[1]))
log += [(14, posl[0]), (15, posh[0])]
open(os.path.join(out, 'expected.txt'), 'w').write(' '.join(f'{r} {v}' for r, v in log) + '\n')
# ---- assembly
sw = NU > 1
def fetch(): return "    @TP\n    AP\n    D=M\n    @T0\n    M=D\n    INC16 TP\n    @T0\n    D=M\n"
code = f'''start:
    SET16 OUTP, 0x0FF0
    SET16 UB, UBLK
    SET16 TP, tape0
    SET POSL, 0
    SET POSH, 0
    SET DONE, 1
'''
if sw:
    for u in range(1, NU):
        code += f"    SET16 TMP, tape{u}\n    @TMP\n    D=M\n    @UBLK+{4*u}\n    M=D\n    @TMP+1\n    D=M\n    @UBLK+{4*u+1}\n    M=D\n    @UBLK+{4*u+2}\n    M=0\n    @UBLK+{4*u+3}\n    M=0\n"
code += '''next:
    @TP
    AP
    D=M                      // opcode
    @op_end
    D;JEQ
    @OPC
    M=D
    INC16 TP
    @OPC
    D=M
    D=D-1
    @op_move
    D;JEQ
    D=D-1
    @op_set
    D;JEQ
    D=D-1
    @op_tool
    D;JEQ
    GOTO op_probe
op_move:
''' + fetch() + '''    DBL
    DBL
    @240
    D=D+A
    @OUTP
    M=D                      // OUTP low = 0xF0 + 4a
''' + fetch() + '''    @T1
    M=D                      // lo
    @OUTP
    AP
    M=D
    @OUTP
    M=M+1
''' + fetch() + '''    @T3
    M=D                      // hi
    @OUTP
    AP
    M=D
    @OUTP
    M=M+1
    @1
    D=A
    @OUTP
    AP
    M=D                      // start
    @POSL                    // position += count (K4 sign-test carry; lo < 128)
    D=M
    @T2
    M=D
    @T1
    D=M
    @POSL
    M=D+M
    @T2
    D=M
    @pcn
    D;JGE
    @POSL
    D=M
    @pcn
    D;JLT
    @POSH
    M=M+1
pcn:
    @T3
    D=M
    @POSH
    M=D+M
mvw:
    @DONE
    D=M
    @cmd_done
    D;JNE
    @mvw
    0;JMP
op_set:
''' + fetch() + '''    @240
    D=D|A
    @OUTP
    M=D
''' + fetch() + '''    @OUTP
    AP
    M=D
    GOTO cmd_done
op_tool:
''' + fetch() + '''    @ARM_BASE+12
    M=D
    @1
    D=A
    @ARM_BASE+13
    M=D
    GOTO cmd_done
op_probe:
''' + fetch() + '''    @128
    D=D|A
    @ARM_BASE+14
    M=D
pw:
    @DONE
    D=M
    @cmd_done
    D;JNE
    @pw
    0;JMP
op_end:
    @POSL
    D=M
    @ARM_BASE+14
    M=D
    @POSH
    D=M
    @ARM_BASE+15
    M=D
halt:
    @halt
    0;JMP
cmd_done:
'''
if sw:
    code += '''    LD TP
    @UB
    AP
    M=D
    INC16 UB
    LD TP+1
    @UB
    AP
    M=D
    INC16 UB
    LD POSL
    @UB
    AP
    M=D
    INC16 UB
    LD POSH
    @UB
    AP
    M=D
    INC16 UB
''' + f'''    @UB
    D=M
    @{0x40 + 4*NU}
    D=D-A
    @sw_ok
    D;JNE
    SET16 UB, UBLK
sw_ok:
''' + '''    @UB
    AP
    D=M
    @TP
    M=D
    INC16 UB
    @UB
    AP
    D=M
    @TP+1
    M=D
    INC16 UB
    @UB
    AP
    D=M
    @POSL
    M=D
    INC16 UB
    @UB
    AP
    D=M
    @POSH
    M=D
    INC16 UB
    @4
    D=A
    @UB
    M=M-D
'''
code += '    GOTO next\n'
tabs = ''
for u, t in enumerate(tapes):
    tabs += f'tape{u}:\n'
    for op in t:
        tabs += '    .byte ' + ', '.join(map(str, op)) + '\n'
    tabs += '    .byte 0\n'
def build(varmap):
    eq = ''.join(f'.equ {k}, {v}\n' for k, v in varmap.items()) + '.equ UBLK, 0x40\n'
    return '\n'.join([eq, open(os.path.join(here, '../huff/macros.asm')).read(), '.org ROM_BASE\n', code, tabs])
asm = os.path.join(root, 'y/tools/asm.py'); varmap = {}; nextaddr = 0
two = {"TP", "UB", "OUTP", "TMP"}
for it in range(80):
    path = os.path.join(out, 'shop_work.asm'); open(path, 'w').write(build(varmap))
    r = subprocess.run([sys.executable, asm, '-o', out, path], capture_output=True, text=True, env=dict(os.environ, HACK_AB='13'))
    if r.returncode == 0: break
    m = re.search(r"undefined symbol '?(\w+)'?|unknown symbol '?(\w+)'?|undefined: (\w+)", r.stdout + r.stderr)
    if not m: print(r.stdout, r.stderr); sys.exit(1)
    name = next(g for g in m.groups() if g)
    sz = 2 if name in two else 1
    varmap[name] = nextaddr; nextaddr += sz
else: sys.exit('too many iterations')
print('assembled; vars', varmap, 'RAM bytes', nextaddr, 'ROM bytes', len(open(os.path.join(out, 'rom.bin'), 'rb').read()))
