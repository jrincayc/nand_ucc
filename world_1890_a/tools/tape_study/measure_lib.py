import heapq, collections
def huff_bits(b, table=True):
    c = collections.Counter(b)
    if len(c) == 1: return len(b), 0, 1
    h = [(v, i, [k]) for i, (k, v) in enumerate(c.items())]; heapq.heapify(h); L = collections.Counter(); n = len(h)
    while len(h) > 1:
        a = heapq.heappop(h); b2 = heapq.heappop(h)
        for k in a[2]+b2[2]: L[k] += 1
        heapq.heappush(h, (a[0]+b2[0], n, a[2]+b2[2])); n += 1
    data = sum(c[k]*L[k] for k in c); maxl = max(L.values())
    tab = 8*len(c) + 4*maxl          # symbols (8 bit each) + counts per length (est 4 bits)
    return data, tab, maxl
