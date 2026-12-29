#!/usr/bin/env python3
"""Tape copy workload: reads rows from the tape reader port and punches them on the tape punch port (TAPE_MACHINE.md).
Usage: python3 make_tapecopy.py OUTDIR   (writes rom.bin; the device model is in isa_additions/export_tape.py)
Port map: 0x0FE0 R = data of the row under the read fingers, W = punch data latch.
          0x0FE1 R = status: bit0 reader ready, bit1 punch ready, bit2 reader tape out;  W = control: bit0 strike, bit1 punch feed, bit2 reader feed."""
import os, re, sys, subprocess
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, '../../..'))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
code = '''start:
loop:
rw:                          // wait for reader ready, or tape out
    @PS
    D=M
    @4
    D=D&A
    @done
    D;JNE
    @PS
    D=M
    @1
    D=D&A
    @rw
    D;JEQ
    @PD
    D=M                      // the row under the fingers
    @B
    M=D
pw0:                         // wait for punch ready
    @PS
    D=M
    @2
    D=D&A
    @pw0
    D;JEQ
    @B
    D=M
    @PD
    M=D                      // data latch
    @1
    D=A
    @PS
    M=D                      // strike
pw1:                         // wait for the armature to leave home (ready goes low)
    @PS
    D=M
    @2
    D=D&A
    @pw1
    D;JNE
pw2:                         // and come back (ready high)
    @PS
    D=M
    @2
    D=D&A
    @pw2
    D;JEQ
    @6
    D=A
    @PS
    M=D                      // punch feed and reader feed together (both bits), strike low
pf1:                         // ready low once the feeds start
    @PS
    D=M
    @3
    D=D&A
    @3
    D=D-A
    @pf1
    D;JEQ
pf2:
    @PS
    D=M
    @3
    D=D&A
    @3
    D=D-A
    @pf2
    D;JNE
    @PS
    M=0                      // release the feeds
    @loop
    0;JMP
done:
    @done
    0;JMP
'''
def build(varmap):
    eq = ''.join(f'.equ {k}, {v}\n' for k, v in varmap.items()) + '.equ PD, 0x0FE0\n.equ PS, 0x0FE1\n'
    return '\n'.join([eq, open(os.path.join(here, '../huff/macros.asm')).read(), '.org ROM_BASE\n', code])
asm = os.path.join(root, 'y/tools/asm.py'); varmap = {}; nextaddr = 0
for it in range(40):
    path = os.path.join(out, 'tc_work.asm'); open(path, 'w').write(build(varmap))
    r = subprocess.run([sys.executable, asm, '-o', out, path], capture_output=True, text=True, env=dict(os.environ, HACK_AB='13'))
    if r.returncode == 0: break
    m = re.search(r"undefined symbol '?(\w+)'?|unknown symbol '?(\w+)'?|undefined: (\w+)", r.stdout + r.stderr)
    if not m: print(r.stdout, r.stderr); sys.exit(1)
    varmap[next(g for g in m.groups() if g)] = nextaddr; nextaddr += 1
print('assembled; vars', varmap, 'ROM bytes', len(open(os.path.join(out, 'rom.bin'), 'rb').read()))
