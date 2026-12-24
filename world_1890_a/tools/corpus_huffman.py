"""Description size of the lathe/arm/car design if the only compressor is canonical Huffman (what a small computer can decode with a few bytes of RAM, like rndp_r6/hack/huff.asm).
Run from world_1890_a/:  python3 tools/corpus_huffman.py [--lzma]      (--lzma adds the LZMA2 column of corpus_bits.py for comparison; --json FILE saves the numbers)

Three codings per kind of file, one Huffman table per kind (the table is paid for once per kind and counted):
  byte   order-0 Huffman over the bytes of the concatenated files.
  token  order-0 Huffman over tokens: identifiers, runs of white space, and single other characters. The table also has to spell every token, which is counted
         (spelling coded with the kind's own byte Huffman code plus a terminator).
  plan   (checkable plans only) structured tape: op code, word arguments as dictionary symbols, numbers in 0.01 mm units as zig-zag deltas against the previous line of
         the same op (or 2 back in the line, or raw: 2 bits per line choose) split into three byte fields, each Huffman coded. Counts and argument types are implied
         by the op where the plans agree, else paid for. Comments are not on the tape.
Code lengths are limited to 15 (the R6 decoder's hcnt table has 15 entries) by halving the weights until the longest code fits; the cost uses the real counts.
Table cost per Huffman table: spelling of each symbol in canonical order (8 bits per byte symbol, or the token's spelling) plus 5 bits per code length 1..15 for the counts.
"""
import glob, os, re, sys, heapq, collections, math, json

TOOLING = {"swing", "check", "view", "wire_astar", "wire_report", "wire_route"}
SETS = {
 "part geometry (cadquery/parts)": glob.glob("cadquery/parts/*.py"),
 "specifications (spec)": glob.glob("spec/*.txt"),
 "process plans, terse (plans)": glob.glob("plans/*.txt"),
 "process plans, checkable (plans_x)": glob.glob("plans_x/*.txt"),
 "assembly scripts (cadquery/*.py)": [f for f in glob.glob("cadquery/*.py") if os.path.basename(f)[:-3] not in TOOLING and not os.path.basename(f).startswith(("report_", "figs_"))],
 "checking and viewing tools": [f for f in glob.glob("cadquery/*.py") if os.path.basename(f)[:-3] in TOOLING],
 "shared libraries (cadquery/lib)": glob.glob("cadquery/lib/*.py"),
 "wire schedule (wires.txt)": ["wires.txt"],
}
MAXLEN = 15

def lengths(freq, maxlen=MAXLEN):
    """Huffman code lengths {sym: len}, limited to maxlen by halving weights."""
    f = dict(freq)
    if len(f) == 1: return {k: 1 for k in f}
    while True:
        h = [(v, i, [k]) for i, (k, v) in enumerate(f.items())]; heapq.heapify(h); L = collections.Counter(); n = len(h)
        while len(h) > 1:
            a = heapq.heappop(h); b = heapq.heappop(h)
            for k in a[2]+b[2]: L[k] += 1
            heapq.heappush(h, (a[0]+b[0], n, a[2]+b[2])); n += 1
        if max(L.values()) <= maxlen: return dict(L)
        f = {k: (v+1)//2 for k, v in f.items()}

def huff(seq, spell=None):
    """seq: list of symbols. Returns (data_bits, table_bits, nsyms, maxlen). spell(sym) -> bits to spell one symbol in the table (default 8)."""
    c = collections.Counter(seq)
    if not c: return 0, 0, 0, 0
    L = lengths(c)
    data = sum(c[k]*L[k] for k in c)
    table = sum((spell(k) if spell else 8) for k in c) + 5*MAXLEN
    return data, table, len(c), max(L.values())

def read(files): return b"".join(open(f, "rb").read() for f in sorted(files))

def byte_cost(b):
    d, t, n, m = huff(list(b)); return d, t

TOK = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|[ \t]+|\n|.", re.S)
def token_cost(b):
    text = b.decode("utf-8", "replace"); toks = TOK.findall(text)
    # spelling cost of a token: the kind's byte Huffman lengths plus a terminator weighted by the number of distinct tokens
    cb = collections.Counter(text.encode("utf-8")); distinct = set(toks); cb[256] = len(distinct)
    Lb = lengths(cb)
    spell = lambda tk: sum(Lb[x] for x in tk.encode("utf-8")) + Lb[256]
    d, t, n, m = huff(toks, spell); return d, t

numre = re.compile(r"^-?\d+(\.\d+)?$")
def plan_cost(files):
    lines = []
    for f in sorted(files):
        for l in open(f):
            l = l.split("#")[0].strip()
            if l: lines.append(l.split())
    zig = lambda v: (v << 1) if v >= 0 else ((-v << 1) - 1)
    ops = [t[0] for t in lines]
    arity = collections.defaultdict(set); kinds = collections.defaultdict(set)
    for t in lines:
        arity[t[0]].add(len(t)-1)
        for i, x in enumerate(t[1:]): kinds[(t[0], i)].add(bool(numre.match(x)))
    cnt_syms = [len(t)-1 for t in lines if len(arity[t[0]]) > 1]
    flagbits = sum(1 for t in lines for i, x in enumerate(t[1:]) if len(kinds[(t[0], i)]) > 1)
    words = [x for t in lines for x in t[1:] if not numre.match(x)]
    S = {k: [] for k in ("hi", "mid", "lo")}; prev = {}; sel = 0
    for t in lines:
        nums = [int(round(float(x)*100)) for x in t[1:] if numre.match(x)]
        if not nums: continue
        cand = {"raw": nums, "back2": [v-(nums[i-2] if i >= 2 else 0) for i, v in enumerate(nums)]}
        p = prev.get(t[0])
        if p is not None: cand["prev"] = [v-(p[i] if i < len(p) else 0) for i, v in enumerate(nums)]
        best = min(cand, key=lambda k: sum(math.log2(abs(v)+1) for v in cand[k])); sel += 2; prev[t[0]] = nums
        for v in cand[best]:
            u = zig(v); S["hi"].append(u >> 16); S["mid"].append((u >> 8) & 255); S["lo"].append(u & 255)
    cw = collections.Counter("".join(words).encode()); cw[256] = len(set(words)); Lw = lengths(cw)
    spell = lambda w: sum(Lw[x] for x in w.encode()) + Lw[256]
    parts = {}
    parts["ops"] = sum(huff(ops)[:2])
    parts["counts (variable-arity ops)"] = sum(huff(cnt_syms)[:2]) if cnt_syms else 0
    parts["type flags"] = flagbits
    parts["word arguments + dictionary spelling"] = sum(huff(words, spell)[:2])
    parts["numbers (3 byte fields) + line flags"] = sum(sum(huff(v)[:2]) for v in S.values()) + sel
    return sum(parts.values()), parts, dict(lines=len(lines), numbers=sum(len(v) for v in S["lo":]) if False else len(S["lo"]), words=len(words), distinct_words=len(set(words)))

def main():
    want_lzma = "--lzma" in sys.argv
    if want_lzma:
        import lzma
        F = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME}]
        lz = lambda b: 8*len(lzma.compress(b, format=lzma.FORMAT_RAW, filters=F))
    rows = []; res = {}
    for k, files in SETS.items():
        b = read(files); raw = 8*len(b)
        bc = sum(byte_cost(b)); tc = sum(token_cost(b))
        row = dict(kind=k, files=len(files), raw=raw, byte=bc, token=tc)
        if "checkable" in k:
            pc, parts, info = plan_cost(files); row["plan"] = pc; row["plan_parts"] = parts; row["plan_info"] = info
        if want_lzma: row["lzma"] = lz(b)
        rows.append(row)
    hdr = "| Kind | files | raw bits | byte Huffman | token Huffman | structured plan |" + (" LZMA2 |" if want_lzma else "")
    print(hdr); print("|---|---|---|---|---|---|" + ("---|" if want_lzma else ""))
    for r in rows:
        pl = f"{r['plan']:,}" if "plan" in r else ""
        print(f"| {r['kind']} | {r['files']} | {r['raw']:,} | {r['byte']:,} | {r['token']:,} | {pl} |" + (f" {r['lzma']:,} |" if want_lzma else ""))
    def best(r): return min(r["byte"], r["token"], r.get("plan", 1e18))
    tot = lambda f: sum(f(r) for r in rows if "terse" not in r["kind"])
    byte_t, tok_t = tot(lambda r: r["byte"]), tot(lambda r: r["token"]); best_t = tot(best)
    print()
    print(f"Sum without the terse plans (the checkable plans replace them): byte {byte_t:,}   token {tok_t:,}   best per kind {best_t:,}" + (f"   LZMA2 {tot(lambda r: r['lzma']):,}" if want_lzma else ""))
    # one table for everything
    allf = [f for k, v in SETS.items() if "terse" not in k for f in v]
    ball = read(allf); one_b = sum(byte_cost(ball)); one_t = sum(token_cost(ball))
    print(f"Everything as one stream with one table: byte {one_b:,}   token {one_t:,}")
    n_types = len(SETS["part geometry (cadquery/parts)"]); print(f"Part types: {n_types}")
    for name, v in (("byte", byte_t), ("token", tok_t), ("best per kind", best_t)):
        print(f"  {name}: {v/n_types:,.0f} bits per part type; {v/1e6:.2f} Mbit for {n_types} types; x600/{n_types}: {v*600/n_types/1e6:.2f} Mbit; x2400/{n_types}: {v*2400/n_types/1e6:.2f} Mbit")
    # the three summary rows of ESTIMATE.md, recomputed on today's files
    R = {r["kind"].split(" (")[0]: r for r in rows}
    geo, spec, terse, chk, asm, tools, lib, wires = (R[k] for k in ("part geometry", "specifications", "process plans, terse", "process plans, checkable", "assembly scripts", "checking and viewing tools", "shared libraries", "wire schedule"))
    def tier(name, parts):
        out = {}
        for col in ("byte", "token", "best") + (("lzma",) if want_lzma else ()):
            s = 0
            for r in parts:
                s += best(r) if col == "best" else r[col]
            out[col] = s
        print(f"| {name} | " + " | ".join(f"{out[c]:,} ({out[c]/n_types:,.0f}/type)" for c in out) + " |")
    print("\n| Tier (ESTIMATE.md rows, today's files) | byte | token | best per kind |" + (" LZMA2 |" if want_lzma else ""))
    print("|---|---|---|---|" + ("---|" if want_lzma else ""))
    tier("minimal: geometry, terse plans, assembly, libraries, wires", [geo, terse, asm, lib, wires])
    tier("with checkable plans instead of terse", [geo, chk, asm, lib, wires])
    tier("with specifications as well", [geo, chk, asm, lib, wires, spec])
    for r in rows:
        if "plan_parts" in r:
            print("\nStructured tape for the checkable plans:", r["plan_info"])
            for k, v in r["plan_parts"].items(): print(f"  {k}: {v:,}")
    if "--json" in sys.argv:
        json.dump(rows, open(sys.argv[sys.argv.index("--json")+1], "w"), indent=1)

if __name__ == "__main__": main()
