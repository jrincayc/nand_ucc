#!/usr/bin/env python3
"""Build the huff workload (K5): canonical-Huffman decode (rndp_r6/hack/huff.asm, unchanged) of a stream into the arm log.
Usage: python3 make_huff.py OUTDIR   (needs ../../../y/tools/asm.py; HACK_AB=13 so that ROM_BASE = 0x1000 as in K1-K4)."""
import os, re, sys, random, collections, heapq, subprocess
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, '../../..'))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
NSYM = int(os.environ.get('NSYM', 600))
# ---- data: a skewed stream (geometric-ish over 40 symbols), like delta-coded tape tokens
rng = random.Random(5)
alpha = list(range(1, 41)); rng.shuffle(alpha)
w = [0.78 ** i for i in range(40)]
bs = [rng.choices(alpha, w)[0] for _ in range(NSYM)]
c = collections.Counter(bs)
h = [(v, k, [k]) for k, v in c.items()]; heapq.heapify(h); L = collections.Counter(); n = 1000
while len(h) > 1:
    a = heapq.heappop(h); b = heapq.heappop(h)
    for k in a[2] + b[2]: L[k] += 1
    heapq.heappush(h, (a[0] + b[0], n, a[2] + b[2])); n += 1
ml = max(L.values()); assert ml <= 15
cnt = [0] * (ml + 1)
for s, l in L.items(): cnt[l] += 1
syms = sorted(L, key=lambda s: (L[s], s))
codes = {}; code = 0
for ln in range(1, ml + 1):
    for s in syms:
        if L[s] == ln: codes[s] = (code, ln); code += 1
    code <<= 1
bits = []
for b in bs:
    cd, ln = codes[b]; bits += [(cd >> (ln - 1 - k)) & 1 for k in range(ln)]
while len(bits) % 8: bits.append(0)
stream = bytes(int(''.join(map(str, bits[k:k + 8])), 2) for k in range(0, len(bits), 8))
data = 'stream:\n' + ''.join('    .byte ' + ', '.join(map(str, stream[k:k + 16])) + '\n' for k in range(0, len(stream), 16))
data += 'hcnt:\n    .byte ' + ', '.join(map(str, cnt[1:])) + '\n'
data += 'hsym:\n' + ''.join('    .byte ' + ', '.join(map(str, syms[k:k + 16])) + '\n' for k in range(0, len(syms), 16))
# ---- code pieces
src = open(os.path.join(root, 'r2c/src/builder_c.asm')).read()
rdb = src[src.index('rdb:'):src.index('RET add16') + len('RET add16')]
driver = f'''start:
    SET16 PD, stream
    SET HM, 1
    SET HN, 0
    SET AUH, 0
    SET16 CNT, {NSYM + 2}        // the low/high countdown below ends 2 early
loop:
    CALL rds
    @ARM_BASE
    M=D                      // log the decoded symbol on arm register 0
    @CNT
    M=M-1                    // low byte of the counter
    D=M
    @loop_hi
    D;JNE
    @CNT+1
    D=M
    @done
    D;JEQ
    @CNT+1
    M=M-1
    @CNT
    M=-1
    @loop
    0;JMP
loop_hi:
    @loop
    0;JMP
done:
    @done
    0;JMP
'''
fast_driver = f'''start:
    SET16 PD, stream
    SET HN, 0
    SET16 CNT, {NSYM + 2}
    @hi(hsym)
    D=A
    @SP+1
    M=D                      // high byte of the symbol pointer: constant (hsym and hcnt share one 256-byte page)
    @CP+1
    M=D
loop:
    @lo(hsym)
    D=A
    @HI
    M=D                      // HI = low byte of &hsym[idx]
    @lo(hcnt)
    D=A
    @CP
    M=D                      // CP = pointer to the count for length 1
    @HD
    M=0                      // d = 0
bit:
    @HN
    D=M
    @have
    D;JNE
    @PD                      // refill: next stream byte
    AP
    D=M
    @HB
    M=D
    @PD
    M=M+1
    D=M
    @nc
    D;JNE
    @PD+1
    M=M+1
nc:
    @8
    D=A
    @HN
    M=D
have:
    @HN
    M=M-1
    @HD                      // d = 2d
    D=M
    M=D+M
    @HB                      // bit = top bit of HB; HB = 2 HB
    D=M
    M=D+M
    @nob
    D;JGE
    @HD
    M=M+1                    // d += bit
nob:
    @CP
    AP
    D=M                      // D = count[len]
    @HD
    D=M-D                    // d - count
    @fnd
    D;JLT                    // d < count: found
    @HD
    M=D                      // d -= count
    @CP
    AP
    D=M
    @HI
    M=D+M                    // idx += count
    @CP
    M=M+1                    // next length
    @bit
    0;JMP
fnd:
    @HI
    D=M
    @HD
    D=D+M
    @SP
    M=D                      // low byte of &hsym[idx + d]
    AP
    D=M                      // D = symbol
    @ARM_BASE
    M=D
    @CNT
    M=M-1
    D=M
    @lp2
    D;JNE
    @CNT+1
    D=M
    @done
    D;JEQ
    @CNT+1
    M=M-1
    @CNT
    M=-1
lp2:
    @loop
    0;JMP
done:
    @done
    0;JMP
'''
FAST = os.environ.get('DECODER') == 'fast'
def build(varmap):
    eq = ''.join(f'.equ {k}, {v}\n' for k, v in varmap.items())
    if FAST:
        tabs = 'hcnt:\n    .byte ' + ', '.join(map(str, cnt[1:])) + '\n.org ROM_BASE+0x110\nhsym:\n' + ''.join('    .byte ' + ', '.join(map(str, syms[k:k + 16])) + '\n' for k in range(0, len(syms), 16))
        parts = [eq, open(os.path.join(here, 'macros.asm')).read(), '.org ROM_BASE\n', fast_driver, '.org ROM_BASE+0x100\n', tabs, '.org ROM_BASE+0x200\nstream:\n' + data[data.index('\n') + 1:data.index('hcnt:')]]
    else:
        parts = [eq, open(os.path.join(here, 'macros.asm')).read(), '.org ROM_BASE\n', driver, open(os.path.join(here, 'huff.asm')).read(), rdb, '\n', data]
    return '\n'.join(parts)
asm = os.path.join(root, 'y/tools/asm.py')
varmap = {}; nextaddr = 0
two = {'PD', 'CP', 'SP', 'CNT'}
for it in range(80):
    path = os.path.join(out, 'huff_work.asm'); open(path, 'w').write(build(varmap))
    r = subprocess.run([sys.executable, asm, '-o', out, path], capture_output=True, text=True, env=dict(os.environ, HACK_AB='13'))
    if r.returncode == 0: break
    m = re.search(r"undefined symbol '?(\w+)'?|unknown symbol '?(\w+)'?|undefined: (\w+)", r.stdout + r.stderr)
    if not m:
        print(r.stdout, r.stderr); sys.exit(1)
    name = next(g for g in m.groups() if g)
    sz = 2 if (name in two or name.startswith('RA_')) else 1
    varmap[name] = nextaddr; nextaddr += sz
else:
    sys.exit('no convergence')
print('RAM variables', nextaddr, 'bytes:', varmap)
rom = open(os.path.join(out, 'rom.bin'), 'rb').read()
print('ROM bytes', len(rom), 'stream bytes', len(stream), 'symbols', NSYM, 'distinct', len(c), 'maxlen', ml)
open(os.path.join(out, 'expected.txt'), 'w').write(' '.join(map(str, bs)))
