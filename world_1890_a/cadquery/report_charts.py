"""Charts for the lathe and arm report (README step 124). Numbers are from ESTIMATE.md (python3 tools/corpus_bits.py)."""
import sys, os
sys.dont_write_bytecode = True
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK, MUTED, A, B, C = "#222222", "#777777", "#2a6f97", "#d98c2b", "#8a8a8a"
plt.rcParams.update({"font.size": 12, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

# 1. bits by kind of file
kinds = [("Assembly scripts (26 files)", 265352), ("Geometry scripts (242 part types)", 296320), ("Checkable process plans (292)", 249032),
         ("Terse process plans (259)", 98928), ("Specifications (256)", 96768), ("Checking and viewing tools (6)", 69520),
         ("Libraries (3)", 15200), ("Wire schedule (1)", 6744)]
kinds.sort(key=lambda k: k[1])
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
cols = [B if "Terse" in k else A for k, _ in kinds]
ax.barh([k for k, _ in kinds], [v/1000 for _, v in kinds], color=cols)
for i, (k, v) in enumerate(kinds): ax.text(v/1000+4, i, f"{v/1000:,.0f} kbit", va="center", color=INK)
ax.set_xlabel("raw LZMA2 bits (thousands)"); ax.set_xlim(0, 360)
ax.set_title("What the lathe, arm and car cost, by kind of file", loc="left", color=INK, fontsize=13)
ax.text(1.0, 0.02, "orange: replaced by the checkable plans in the total", transform=ax.transAxes, ha="right", color=MUTED, fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "bits_by_kind.png")); plt.close(fig)

# 2. per part type: fable assumption vs measured
labels = ["Geometry", "Process plan", "Assembly", "Everything"]
fable = [1000, 1170, 0, 3400]
terse = [1224, 380, 1100, 2820]
check = [1224, 1030, 1100, 3440]
import numpy as np
x = np.arange(len(labels)); w = 0.27
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
b1 = ax.bar(x-w, fable, w, label="assumed (least_s_fable.md)", color=C)
b2 = ax.bar(x, terse, w, label="measured, terse plans", color=B)
b3 = ax.bar(x+w, check, w, label="measured, checkable plans", color=A)
for bars in (b1, b2, b3):
    for r in bars:
        ax.text(r.get_x()+r.get_width()/2, r.get_height()+40, f"{int(r.get_height()):,}" if r.get_height() else "none", ha="center", fontsize=10, color=INK)
ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylabel("bits per part type"); ax.set_ylim(0, 4100)
ax.set_title("Per-part-type information: the estimate against the measurement", loc="left", fontsize=13, color=INK)
ax.legend(frameon=False, loc="upper left", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "per_type.png")); plt.close(fig)

# 3. scaling with part-type count
types = ["242 types\n(lathe cell, measured)", "600 types\n(whole replicator, projected)", "2,400 types\n(if 4x more)"]
lo = [1.0, 2.4, 9.0]; hi = [1.3, 3.1, 12.0]
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
ax.bar(types, [h-l for l, h in zip(lo, hi)], bottom=lo, color=A, width=0.5)
for i, (l, h) in enumerate(zip(lo, hi)): ax.text(i, h+0.25, f"{l:g} to {h:g} Mbit", ha="center", color=INK)
ax.axhline(2.0, color=B, lw=2); ax.text(1.5, 1.4, "fable central: 2 Mbit (line)", color=B, ha="center")
ax.axhspan(0.5, 10, color=B, alpha=0.08); ax.text(0.5, 6.0, "fable range 0.5 to 10 Mbit (shaded)", color=B, fontsize=10, ha="center")
ax.set_ylabel("total information, Mbit"); ax.set_ylim(0, 13.5)
ax.set_title("Scaling the measured cost per type to a whole replicator", loc="left", fontsize=13, color=INK)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "scaling.png")); plt.close(fig)
# 4. Huffman only against LZMA2 (tools/corpus_huffman.py, today's files)
tiers = ["Minimal\n(terse plans)", "With checkable\nplans", "With specifications\nas well"]
byteh = [7178, 9972, 10811]; best = [5343, 6092, 6677]; lz = [3135, 3776, 4178]
x = np.arange(3); w = 0.27
fig, ax = plt.subplots(figsize=(9, 4.6), dpi=150)
for off, vals, lab, col in ((-w, byteh, "byte Huffman", C), (0, best, "best Huffman per kind", A), (w, lz, "LZMA2 (same files)", B)):
    bars = ax.bar(x+off, vals, w, label=lab, color=col)
    for r in bars: ax.text(r.get_x()+r.get_width()/2, r.get_height()+120, f"{int(r.get_height()):,}", ha="center", fontsize=10, color=INK)
ax.set_xticks(x); ax.set_xticklabels(tiers); ax.set_ylabel("bits per part type"); ax.set_ylim(0, 12500)
ax.set_title("What a small computer can decode: Huffman only, against LZMA2", loc="left", fontsize=13, color=INK)
ax.legend(frameon=False, loc="upper left", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "huffman.png")); plt.close(fig)
print("ok")
