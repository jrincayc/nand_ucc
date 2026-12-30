#!/usr/bin/env python3
"""Tape copy workload (v2, overlapped reader feed, 2026-12-30): reads rows from the tape reader port and punches them on the tape punch port (TAPE_MACHINE.md).
Usage: python3 make_tapecopy.py OUTDIR   (writes rom.bin; the device model is in isa_additions/export_tape.py)
Port map: 0x0FE0 R = data of the row under the read fingers, W = punch data latch.
          0x0FE1 R = status: bit0 reader ready, bit1 punch ready, bit2 reader tape out;  W = control: bit0 strike, bit1 punch feed, bit2 reader feed."""
import os, re, sys, subprocess
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, '../../..'))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
code = '''start:
top:                         // both channels idle? (the reader feed of the last row ran during the punch)
    @PS
    D=M
    @4
    D=D&A
    @done
    D;JNE                    // reader out of tape
wb:
    @PS
    D=M
    @3
    D=D&A
    @3
    D=D-A
    @wb
    D;JNE                    // wait until reader row aligned and punch home
    @PD
    D=M                      // the row under the fingers
    @PD
    M=D                      // straight into the punch latch (no temporary)
    @5
    D=A
    @PS
    M=D                      // strike (bit0) and reader feed (bit2) together: the reader moves to the next row during the punch
    @2
    D=A                      // two instructions of gap: ready drops 2 ticks after a command
pw:
    @PS
    D=M
    @2
    D=D&A
    @pw
    D;JEQ                    // wait for the punch armature to be back home
    @6
    D=A
    @PS
    M=D                      // punch feed (bit1); bit2 stays high, so no second reader feed edge
    @PS
    M=0                      // release; the feed pulses are running (they are edge started)
    @top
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
