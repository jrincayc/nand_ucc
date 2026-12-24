import glob, re, collections, math, heapq, sys
sys.path.insert(0, "tools/tape_study")
from measure_lib import huff_bits
numre = re.compile(r'^-?\d+(\.\d+)?$')
lines = []
for f in sorted(glob.glob("plans_x/*.txt")):
    for l in open(f):
        l = l.strip()
        if not l or l.startswith('#'): continue
        lines.append(l.split('#')[0].split())
zig = lambda v: (v << 1) if v >= 0 else ((-v << 1) - 1)
def split3(u): return (u >> 16) & 255, (u >> 8) & 255, u & 255
def run(mode):
    S = collections.defaultdict(bytearray); prev = {}; flagbits = 0
    ops = []; words = collections.Counter(); wl = []
    for t in lines:
        ops.append(t[0]); nums = []; 
        for x in t[1:]:
            if numre.match(x): nums.append(int(round(float(x)*100)))
            else: wl.append(x)
        cand = {}
        cand["raw"] = nums
        p = prev.get(t[0])
        if p is not None: cand["prev"] = [v - (p[i] if i < len(p) else 0) for i, v in enumerate(nums)]
        cand["back2"] = [v - (nums[i-2] if i >= 2 else 0) for i, v in enumerate(nums)]
        if mode == "raw": best = "raw"
        else:
            best = min(cand, key=lambda k: sum(math.log2(abs(v)+1) for v in cand[k]))
            flagbits += 2
        prev[t[0]] = nums
        for v in cand[best]:
            a, b, c = split3(zig(v)); S["hi"].append(a); S["mid"].append(b); S["lo"].append(c)
    tot = 0
    for k, v in S.items(): r = huff_bits(bytes(v)); tot += r[0]+r[1]
    return tot+flagbits, len(wl)
print("numbers, Huffman, raw   :", run("raw"))
print("numbers, Huffman, delta :", run("delta"))
