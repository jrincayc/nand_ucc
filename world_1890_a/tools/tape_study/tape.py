import glob, re, struct, math, collections, heapq, lzma, sys
files = sorted(glob.glob("plans_x/*.txt"))
numre = re.compile(r'^-?\d+(\.\d+)?$')
words = {}; ops = {}
lines = []
nums_all = []
for f in files:
    for l in open(f):
        l = l.split('#')[0].strip() if not l.startswith('#') else ''
        if not l: continue
        t = l.split()
        lines.append(t)
        for x in t[1:]:
            if numre.match(x): nums_all.append(float(x))
print("files", len(files), "lines", len(lines), "numbers", len(nums_all), "max abs", max(abs(x) for x in nums_all))
dec = collections.Counter(len(x.split('.')[1]) if '.' in x else 0 for t in lines for x in t[1:] if numre.match(x))
print("decimals", sorted(dec.items()))
# streams: op byte, count byte, then per arg: type implied by a tag bit folded into a separate stream
S_op = bytearray(); S_cnt = bytearray(); S_word = bytearray(); S_wlo = bytearray(); S_hi = bytearray(); S_mid = bytearray(); S_lo = bytearray(); S_kind = bytearray()
inter = bytearray()   # interleaved single-stream version
SC = 100
for t in lines:
    o = ops.setdefault(t[0], len(ops)); n = len(t)-1; cb = bytes([n]) if n < 255 else bytes([255, n >> 8, n & 255]); S_op.append(o); S_cnt += cb; inter += bytes([o]) + cb
    for x in t[1:]:
        if numre.match(x):
            v = int(round(float(x)*SC)); u = v & 0xffffff
            S_kind.append(0); S_hi.append(u >> 16); S_mid.append((u >> 8) & 255); S_lo.append(u & 255); inter += bytes([0, u >> 16, (u >> 8) & 255, u & 255])
        else:
            w = words.setdefault(x, len(words)); S_kind.append(1); S_word.append(w >> 8); S_wlo.append(w & 255); inter += bytes([1, w >> 8, w & 255])
print("ops", len(ops), "words", len(words))
import pickle; pickle.dump(dict(op=S_op, cnt=S_cnt, word=S_word, wlo=S_wlo, hi=S_hi, mid=S_mid, lo=S_lo, kind=S_kind, inter=bytes(inter)), open("/tmp/streams.pkl", "wb"))
for k, v in dict(op=S_op, cnt=S_cnt, kind=S_kind, word=S_word, wlo=S_wlo, hi=S_hi, mid=S_mid, lo=S_lo, inter=inter).items(): print(k, len(v))
