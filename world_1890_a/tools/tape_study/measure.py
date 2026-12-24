import pickle, heapq, collections, lzma, math
S = pickle.load(open("/tmp/streams.pkl", "rb"))
def huff_bits(b, table=True):
    c = collections.Counter(b)
    if len(c) == 1: return len(b), 0
    h = [(v, i, [k]) for i, (k, v) in enumerate(c.items())]; heapq.heapify(h); L = collections.Counter(); n = len(h)
    while len(h) > 1:
        a = heapq.heappop(h); b2 = heapq.heappop(h)
        for k in a[2]+b2[2]: L[k] += 1
        heapq.heappush(h, (a[0]+b2[0], n, a[2]+b2[2])); n += 1
    data = sum(c[k]*L[k] for k in c); maxl = max(L.values())
    tab = 8*len(c) + 4*maxl          # symbols (8 bit each) + counts per length (est 4 bits)
    return data, tab, maxl
tot = 0; tott = 0
print("order-0 canonical Huffman per stream (bits): data, table, max code length")
for k in ("op", "cnt", "kind", "word", "wlo", "hi", "mid", "lo"):
    r = huff_bits(S[k]); 
    if len(r) == 2: r = (r[0], r[1], 1)
    print(f"{k:5s} {len(S[k]):6d} B raw -> {r[0]:7d} + {r[1]:5d}  maxlen {r[2]}"); tot += r[0]; tott += r[1]
print("total streams Huffman:", tot, "+ tables", tott, "=", tot+tott, "bits =", (tot+tott)//8, "bytes")
d = S["inter"]; print("interleaved raw bytes", len(d), "=", 8*len(d), "bits")
print("interleaved single-table Huffman:", sum(huff_bits(d)[:2]))
def lzss(d, win, minlen=3, maxlen=18, lenbits=4, offbits=None, hufflit=False):
    offbits = offbits or int(math.log2(win)); i = 0; lit = 0; mt = 0; bits = 0; lits = bytearray()
    while i < len(d):
        best = 0; bo = 0
        lo = max(0, i-win)
        for j in range(lo, i):
            k = 0
            while k < maxlen and i+k < len(d) and d[j+k] == d[i+k]: k += 1
            if k > best: best, bo = k, i-j
        if best >= minlen: bits += 1+offbits+lenbits; mt += 1; i += best
        else: lits.append(d[i]); lit += 1; i += 1
    litb = 9*lit if not hufflit else lit+sum(huff_bits(bytes(lits))[:2])
    return bits+litb, lit, mt
import sys
for win, ob in ((256, 8), (1024, 10), (4096, 12)):
    b, l, m = lzss(d, win, offbits=ob); print(f"LZSS window {win}: {b} bits ({b//8} B), {l} literals, {m} matches")
b, l, m = lzss(d, 256, offbits=8, hufflit=True); print(f"LZSS 256 + Huffman literals: {b} bits ({b//8} B)")
x = lzma.compress(d, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9, "dict_size": 4096, "lc": 0, "lp": 0, "pb": 0}])
print("LZMA2 (dict 4K, lc0 pb0) on interleaved:", 8*len(x), "bits")
x = lzma.compress(d, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 9}])
print("LZMA2 default on interleaved:", 8*len(x), "bits")
