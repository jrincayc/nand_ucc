# Core materials from 1890s stock

Question (Joshua): what can the cores be made of, and how, if ferrite is hard?

## Summary

1. **Most cores in this design are not ferrite.** The book's logic cores (the 0.32 uWb,
   0.21 At, Gs 0.5075 cores in every circuit so far) are tape-wound ultrathin
   4-79 molybdenum permalloy: tape about 1/4 mil thick, 22 wraps, 16 mm mean path
   (Meyerhoff appendix, Burroughs core types 231-001/002). Ferrite only enters through the
   coincident-current plane (MEMORY_PLANE.md), and the book itself says metal
   tape is "the best compromise for most applications" except memories.
2. **The logic design tolerates a slower and less square core than the book's.**
   Simulated (buffered adder, corner margin, book turns, see table below):
   squareness down to S = 0.8 works with germanium (0.85 with copper oxide);
   a core with twice the switching constant Gs works with germanium at the same turns;
   four times does not, as the adder is tuned now (a redesign of turns was
   not found, not proven impossible).
3. **1890s routes, in order of how hard I think they are:**
   a. NiFe or Mo-permalloy tape, thicker than the book's (about 1/2 to 1 mil),
      cold rolled, hydrogen annealed, field annealed. Uncertain step: rolling
      and keeping squareness at that thickness.
   b. Electroplated nickel-iron on copper wire (plated wire / Twistor). No rolling.
      Plating is 1890s technology; plating an alloy under a magnetic field is
      1950s but needs only a bath, current and a coil.
   c. Sintered ferrite. The chemistry was explored from 1878; a square-loop
      core needs dense, closely controlled firing at 1200 to 1450 C.
   d. (added 2026-12-28) Melt-spun cobalt-based amorphous ribbon, the same family as
      the Metglas 2714A cores in the demo BOM. A crucible, a nozzle and a cooled
      copper wheel, no rolling and no hydrogen furnace. See "Update 2026-12-28" below;
      I now think this is the most 1890-feasible route to thin square-loop tape, but
      nothing here is measured.
4. **A memory that uses the logic-core material works in simulation** (RAM_LSM.md): the
   word-organised (linear-select) memory with the same tape cores gives 0.17 to 0.22 V
   per ONE and 0.012 V per ZERO, and the germanium sense chain accepts it. It needs
   S >= 0.9; a narrow write window at the first design point, wider after a search, and slower tape up to Gs x3 works after a retune (RAM_LSM.md). The remaining risk is creep: experiments/EXPERIMENT_CORE_CREEP.md.

## What the design asks of a core

| property | logic cores | memory plane |
|---|---|---|
| role | about 11,000 (COUNT.md), one per gate/delay | 2048 for 256 bytes |
| flux | 0.32 uWb (book); the sense chain uses smaller | see MEMORY_PLANE.md (S-1 ferrite data) |
| threshold F0 | 0.21 At | |
| Gs | 0.5075 At us | |
| squareness | S = 0.9 assumed | needs close to square for half-select |
| switching | about 6 us at the book's drive | 1.25 us (book table 23.2) |

The book's core: tape 1/4 mil thick by 1/16 inch wide is one "area module" of
0.01 mm2 per wrap; 22 wraps give 0.22 mm2, which at Bs about 1.45 T is
0.32 uWb. (The OCR of the book's thickness is garbled; this reading fits the
area and the 15 kG example.)

## What the simulator says about slower or poorer cores

Buffered full adder (36 cores), corner margin (slow and fast corners), book turns
N1 = 31, N2 = 6, Ni = 8, L = 60 uH; margin 0.5 or more is a pass.
Files: `sim/core_squareness_results.txt`, `core_material_results.txt`,
`core_material3_results.txt` (and `core_material2_results.txt`).
Added to the simulator: `GS_SCALE` in `gate.rs`, commands `coresquare`,
`corematerial`, `corematerial2`, `corematerial3`.

**Squareness S** (reversible flux fraction (1-S)/(1+S) of Phi_s), best margin over N0 = 22, 26, 29, 34:

| S | germanium | copper oxide (0.2 cm2) |
|---|---|---|
| 0.95 | 0.83 | 0.82 |
| 0.90 | 0.77 | 0.67 |
| 0.85 | 0.70 | 0.51 |
| 0.80 | 0.60 | fails (grid) |
| 0.70 | fails | fails |
| 0.60 | fails | fails |

Copper oxide margins at 0.80 and below may be recoverable by a finer drive and
turns search; the grid has only four drive values.

**Switching constant Gs** (a thicker tape switches slower; Gs x k with the phase k times longer, drive N0 swept):

| Gs | germanium | copper oxide |
|---|---|---|
| x1 | 0.77 (N0 26) | 0.67 (N0 26) |
| x2 | 0.82 (N0 40), phase 14 or 28 us | 0.01 at best: fails |
| x4 | fails at every drive and phase tried (N0 26 to 200, 14 and 56 us) | fails |
| x8 | fails | fails |

Why x4 fails: the emf of a core switching slowly falls as 1/k, and the diode
drop does not. Scaling all turns by k did not rescue it (`core_material2_results.txt`),
but that was one particular scaling, and N1/N2/Ni/L were not searched. So the
honest statement is: the present adder design reaches about 2x the book's Gs.

How thick is that? The book gives switching times of 5 to 25 us for 1-mil
50-50 NiFe and 1 to 5 us for the thin Mo-permalloy (Ts in ch. 14), about 5x.
If Gs scales with tape thickness (eddy-current limited wall motion; an
assumption, not a measurement) then x2 is about 1/2 mil. The earlier guess of
50 to 100 um tape in BRAINSTORM.md (2 to 4 mil) is probably too thick for
this gate design.

## Route a: metal tape

* **Alloys.** 50-50 NiFe (Deltamax, Orthonol) and 4-79 Mo-permalloy. Nickel-iron
  alloys were made and studied in 1889 to 1890 (Hopkinson, samples from the
  Steel Company of Scotland, 25 % nickel); invar (36 %) in 1896. Mo was melted
  in an electric furnace in 1893 (Moissan, 92 to 96 % pure) and by aluminothermic
  reduction in 1898 (Goldschmidt), used in steel from 1894. So both alloys can be
  made from 1890s materials, if the 1975 rule allows the later recipes.
  Purity matters for magnetic quality; I have not found what level the 4 % Mo needs.
* **Rolling.** Hot roll, then cold roll with anneals. A modern 50-50 square-loop
  tape needs a high final cold reduction (patents quote more than 90 to 95 %) and a hydrogen anneal near
  1100 to 1200 C. That anneal needs a furnace with a hydrogen atmosphere
  (hydrogen by electrolysis) and a field on the tape. An old patent
  on rolling foil (US 294,725, 1880s) and watch hairspring work show that strip
  rolling to tens of micrometres was practised, but not for a hard alloy at 13 to 25 um.
  A cluster (small work roll, large backing rolls) mill is a machine-shop job.
* **Texture risk.** A 1956 study found that commercial 50-50 tapes below 1 mil
  had lost the cube texture that makes the loop square (Spachner and Rostoker).
  That argues for 1 mil or thicker for 50-50, and for checking Mo-permalloy
  separately. Our simulation's S = 0.8 limit is the number to check against.
* **Wrapping.** Tape on a bobbin with an oxide slurry between wraps, spot welded,
  then annealed (book ch. 3.4). A 1 mil tape of the same 1/16 inch width needs
  about 6 wraps instead of 22 for the same flux, so fewer wraps.
* **Squareness measurement.** A B-H test with a coil and a ballistic or integrating
  galvanometer is 1890s equipment. A core can be tested before winding.

## Route b: plated wire

* Bell (1957) and others: a thin NiFe film plated on a wire, with a magnetic field
  during deposition to set an easy direction. A NASA note describes 5 mil
  beryllium-copper wire plated with about 1 um of 81 Ni - 19 Fe, with outputs of 15 to 50 mV
  destructive and 3 to 10 mV nondestructive. The book's Twistor table
  (ch. 26) lists tape (1/4 mil Mo-permalloy, 4 mil wide, helix) and
  electrodeposited 70/30 NiFe on #44 wire with 0.6 us switching.
* 1890s status: nickel plating was commercial (the later Watts bath is 1916);
  codeposition of Ni and Fe to a given ratio is a bath-control problem
  (iron deposits preferentially; the bath carries far more nickel than the deposit).
  Be-Cu wire is later than 1890; hard-drawn copper or phosphor bronze is the
  stand-in, which may change the plating and the stress.
* This route makes memory, not logic: a plated wire is a long storage line,
  not a tape-wound ring. Its outputs (mV) are in the same range as the plane's, so a sense chain would still be needed.

## Route c: ferrite

* **History.** A magnetic oxide from MO plus Fe2O3 (M = Mg, Mn, Zn, Ni, Cu) was
  reported in 1878 (List); Weiss measured magnetite in 1896; Hilpert in 1909 noted
  ferrites' resistivity; Kato and Takei patented ferrite in 1930.
* **Raw materials in 1890.** Iron oxide (roasted copperas, rouge), manganese dioxide
  (pyrolusite), magnesia (calcined magnesite), zinc white, nickel oxide. All stock.
* **Process.** Mix, calcine, mill, press with a binder in a steel die (machine shop),
  sinter. Square loop cores need dense, low-porosity ceramic; one 1960s
  patent gives sintering at 1200 to 1450 C depending on composition, with slow
  cooling (order 200 C per hour) in a protective atmosphere. Porcelain kilns
  of the time reached these temperatures; Seger cones and a Le Chatelier
  pyrometer measure them (MATERIALS_1890.md).
* **Risk.** Composition, firing profile and atmosphere set the loop shape, and
  the Mg-Mn and Li ferrites were tuned over the 1950s. Yield of useful cores
  from a first kiln is unknown. MEMORY_PLANE.md already assumes four times the
  delta noise of the S-1 core.
* **Size.** Cores need not be 1.3 mm. Larger cores press easily, need more drive
  current, and give more signal.

## Roles and a first plan

| role | first choice | fallback |
|---|---|---|
| logic cores | 1/2 to 1 mil NiFe or Mo-perm tape cores, slower clock | thicker tape with a redesign of turns |
| ROM | diode matrix (ROM.md), or wired cores (any core material) | tape |
| RAM, 256 bytes | word-organised metal-core memory (RAM_LSM.md) | ferrite plane, plated wire |
| clock | unchanged (CLOCK.md) | |

RAM: the word-organised metal-core memory has now been simulated (RAM_LSM.md). It works at the
book's tape and spreads with our own logic-type cores and gives 0.17 to 0.22 V per ONE
(the plane gives 0.073 V worst case), but it needs S >= 0.9 and a write drive within a
narrow window (under +-15 %). So the first choice for 256 bytes is the metal-core LSM; the ferrite plane is the fallback.

## Update 2026-12-28: what the as-built demo needs, and a fourth route

### Limits from the as-built rung 2 simulation

Rung 2 (11 cores, 5 x 1N4148 per loop, ideal clock, 20 random builds at book spreads;
files `sim/rung2_highthreshold_scan.txt`, `sim/rung2_thick_tape_scan.txt`):

| change from the book core | result |
|---|---|
| threshold F0 x1 and x3 (clock retuned to 34 and 110 units) | 20 of 20 builds correct |
| threshold x5 (1.05 At), clock 250 units = 28 At, L 20 to 30 uH | 19 to 20 of 20, but the logic loops carry 1.8 to 2.0 A |
| threshold x8 | fails or marginal (5/20 at L 30, 17 to 19/20 at L 20, slow corner ONE 0.09) |
| threshold x12 and x16 | 0 of 20 |
| switching constant Gs x2 (clock 34, L 40) | 20 of 20 |
| Gs x3 | 20 of 20 but slow-corner ONE only 0.59 |
| Gs x5 | 17 of 20 |
| Gs x10 | 0 of 20 (also at threshold x3 with clock 110) |

Phase length (14 or 40 us) changed nothing, as in the earlier retune scan. The
practical ceiling is set by the diodes, not the logic: the 1N4148 repetitive peak
rating I recall (about 0.45 A, check the datasheet) is exceeded at the x5 point, and I did
not record the loop current at x3. So the working target is **threshold up to about
x3 (0.6 At) and Gs up to about x2 to x3 of the book core**, which matches the earlier
buffered-adder result (Gs x2 works, x4 does not).

In material terms, for the book's 16 mm mean path: F0 0.21 At is 13 A/m (0.165 Oe)
and Gs 0.5075 At us is 31.7 A/m us (0.40 Oe us). The limits are then about 0.5 Oe
dynamic threshold and 0.8 to 1.2 Oe us. A smaller core lowers the At figures in
proportion to its path.

### Candidate alloys against those limits

DC coercive force, Bs and resistivity from a core-material table (Magnetics-style
data, jlab.org copy). DC Hc is only a guide: the book core has DC Hc about 0.02 Oe but a
dynamic F0 of 0.165 Oe at microsecond speeds, so the dynamic threshold of every
candidate has to be measured. The last two columns use the classical eddy-current
estimate Gs(H) about Bs t^2 / (8 rho), an upper bound on the thickness t that stays
within Gs x2 and x3. It is an estimate: for the book's own 1/4 mil Mo-permalloy it gives
6 A/m us against the book's 31.7, so thin tape is wall-limited, not eddy-limited, and
the real allowed thickness is lower than shown. CORES.md's earlier 1/2 mil for x2 is the
more cautious figure.

| alloy | DC Hc (Oe) | Bs (kG) | rho (uOhm cm) | t for Gs x2 (um) | t for Gs x3 (um) |
|---|---|---|---|---|---|
| Mo-permalloy 4-79 | 0.02 | 7 | 57 | 20 | 25 |
| Orthonol, 45 to 50 % Ni | 0.1 | 15 | 45 | 12 | 15 |
| 3.5 % Si-Fe (Magnesil) | 0.4 to 0.6 | 18 | 50 | 12 | 14.5 |
| Supermendur | 0.15 to 0.35 | 22 | 25 | 7.6 | 9.3 |
| Co-based amorphous (2714A) | not in table | 5.7 | 142 | about 35 | about 43 |

Reading it: silicon iron and Supermendur would need 8 to 15 um tape and have the
highest coercive force, so they are out. Orthonol needs 12 to 15 um tape with a sharp
cube texture, which CORES.md already flags as the weak step (texture loss below 1 mil).
Mo-permalloy tolerates the thickest tape but needs the cleanest melt and the hydrogen
anneal. The amorphous ribbon at a typical 2714A gauge near 20 um (my recollection;
check the bulletin) gives about 20 A/m us, inside the x2 limit. That fits the fact that
the demo design was tuned on these cores.

### Route d: melt-spun cobalt-based ribbon

* **What it is.** A jet of molten alloy lands on a fast cooled copper wheel and freezes
  into ribbon at around 10^4 to 10^6 K/s. First proposed by Pond in patents of
  1958 to 1961; the amorphous alloys themselves date from Duwez's splat quenching in 1960.
  That is inside the 1975 rule. The Metglas 2714A bulletin lists Bs 0.57 T, Curie
  point 225 C and resistivity 142 uOhm cm, and the same ribbon is sold as "MagAmp square
  loop core", so square-loop use is the product's purpose.
* **Equipment, all machine-shop or furnace work.** A crucible with a small nozzle
  (graphite or fired ceramic; the modern ones use quartz), gas pressure to push the melt
  (compressed air or another gas), a copper wheel about 200 mm across turned at about
  30 revolutions per second (a published laboratory run used exactly that; surface speed
  about 19 m/s) and water cooling, plus a furnace able to melt about 1100 to 1300 C
  alloys. Rolling is not needed at all, and no hydrogen furnace at 1100 C is needed.
* **Materials.** Cobalt, iron, nickel, molybdenum, boron and silicon. Cobalt, nickel,
  iron and silicon were commercial or easy in the 1890s; molybdenum (Moissan 1893,
  Goldschmidt 1898) and boron (Moissan 1892, about 95 %) arrive only at the very end of the
  period and in small amounts. A patent on the zero-magnetostriction family claims Co
  58 to 70, Fe 2 to 7.5, Ni 0 to 8 atomic percent with 23 to 26 percent boron plus
  silicon. I did not find how narrow the zero-magnetostriction window is in Fe, which
  decides whether hand-made batches would work.
* **Unknowns.** Ribbon width (jets from a round nozzle give narrow ribbon, wider ribbon
  needs a slot nozzle at a controlled gap; the demo core is 5.4 mm tall), thickness
  uniformity, whether it needs an inert atmosphere or a gas shroud, and the field anneal
  that sets the loop (I know only that commercial ribbons are field annealed). Spread from
  core to core of hand-cast ribbon is unknown.
* **Safety, to be written up before anyone tries it.** Molten metal at over 1000 C
  thrown from a nozzle at a spinning wheel (splash, ribbon whip, wheel failure), cobalt
  and nickel dust and fume (SAFETY.md lists cobalt dust at 0.1 mg/m3; nickel compounds are
  carcinogens), boron compounds, furnace and crucible hazards, and a heavy balanced wheel
  at about 1,800 rpm. It is a shop project for someone with casting experience, not a
  bench experiment.

### Ranking

1. **Melt-spun Co-based ribbon (route d).** Fewest hard steps, closest to the cores the
   demo uses, so the demo results transfer. Risk: composition control and casting skill.
2. **Mo-permalloy or Orthonol tape (route a).** Needs rolling to 12 to 25 um with over 90 %
   cold reduction and a hydrogen anneal; hydrogen is a hazard in SAFETY.md.
3. **Ferrite (route c).** Chemistry is 1890s stock, but I could not find coercive force
   data for square-loop memory ferrites except one patent for fast cores quoting at
   least 6 Oe. At 6 Oe a 16 mm path needs about 7.6 At, many times the x3 limit, so
   ferrite means smaller cores or a redesign. Not estimated further.
4. **Plated wire (route b).** Memory only, as before.

### What would decide it

Measure the dynamic threshold (at 14 us), Gs and squareness of the creep-rig reference
core, then of any home-made tape wound on the same bobbin geometry. That is the existing
creep rig plus one more core under test, so no new equipment is needed for the
measurement side.

## What is not known

* Gs as a function of tape thickness for the alloys we could make.
* Whether our rolled tape reaches S = 0.8.
* Whether a redesigned adder works at 4x the book's Gs.
* Core-to-core spread of a hand-made batch (the book's spreads are factory).
* Any ferrite property: the plane numbers are the book's S-1 data.

Sources:
- [Meyerhoff, Digital Applications of Magnetic Devices, 1960](https://archive.org/details/digital_applications_of_magnetic_devices), ch. 3, 14, 17, 24 to 26
- [Square loop Mn ferrite patent US3054752](https://patents.google.com/patent/US3054752)
- [Sintering range, atmosphere, cooling rate: US3055832](https://patentimages.storage.googleapis.com/c5/7b/cb/d284beeab423a0/US3055832.pdf)
- [Lithium ferrite, density for square loop: US4238342](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/4238342)
- [Ferrite milestone, 1930 to 1945, ETHW](https://ethw.org/Milestones%3ADevelopment_of_Ferrite_Materials_and_Their_Applications%2C_1930-1945)
- [Historical development of ferrite technologies (List 1878, Weiss 1896, Hilpert 1909)](https://sts.kahaku.go.jp/diversity/document/system/pdf/051.pdf)
- [Loss of texture in 50-50 NiFe tapes, 1956](https://onemine.org/documents/technical-notes-on-the-loss-of-texture-in-tapes-of-a-50-pct-ni-50-pct-fe-alloy)
- [Square-loop Mo-NiFe tape, US2783170](https://patents.google.com/patent/US2783170A/en)
- [Cold reduction over 90 % for ordered texture, US2145712](https://patents.google.com/patent/US2145712A/en)
- [Hopkinson, magnetic properties of nickel-iron alloys, 1889](https://makingscience.royalsociety.org/items/pp_15_4/)
- [Guillaume, Nobel lecture on invar](https://www.nobelprize.org/uploads/2018/06/guillaume-lecture.pdf)
- [Molybdenum history (Moissan 1893, armour 1894)](https://www.techniques-ingenieur.fr/en/resources/article/ti554/molybdenum-and-alloys-m2374)
- [Pack rolling of foil, US294725](https://patents.google.com/patent/US294725)
- [Saturable core material table (Bs, DC Hc, resistivity), jlab copy](https://wiki.jlab.org/ciswiki/images/6/60/Saturationironalloys.pdf)
- [Metglas 2714A technical bulletin](https://metglas.com/wp-content/uploads/2016/12/2714A-Technical-Bulletin.pdf)
- [Metglas 2714A datasheet note: MagAmp square loop core](https://metglas.com/wp-content/uploads/2016/12/2714A-Material-safety-Data-Sheet.pdf)
- [Melt spinning (Pond 1958 to 1961; Duwez 1960)](https://en.wikipedia.org/wiki/Melt_spinning)
- [Melt spinning with a 200 mm copper wheel at 30 Hz, US10987728](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10987728)
- [Zero-magnetostriction Co-Fe-Ni-Mo-B-Si glassy alloys, CA1222647](https://brevets-patents.ic.gc.ca/opic-cipo/cpd/eng/patent/1222647/summary.html)
- [Fast ferrite memory cores with Hc at least 6 Oe, US3293184](https://patents.google.com/patent/US3293184A/enFirst)
- [Plated-wire memory](https://en.wikipedia.org/wiki/Plated-wire_memory)
- [NASA note on multilayer plated wire](https://ntrs.nasa.gov/api/citations/19680000205/downloads/19680000205.pdf)
- [Plated wire with field applied during plating, US3569946](https://patentimages.storage.googleapis.com/0b/e7/d8/be2598ca7c6a7d/US3569946.pdf)
- [Retrospective on nickel plating (Watts bath 1916)](https://pfonline.com/articles/a-retrospective-view-of-nickel-plating)

## Update 2026-12-28 (later): the weak-ONE problem is not a material limit
In the whole-CPU analog run (netlist_sim/ANALOG.md) an inhibit/NOT core outputs only 0.56-0.83 of full flux. Making the core ideal in squareness (0.99 instead of 0.9), lengthening the phase to 30 us,
or raising the clock from 34 to 45 units did not change it (0.56 for NOT in all three), so a better core material does not remove it. (The cause was later found to be wiring, two inhibit windings in one loop, and fixed: ANALOG.md, last section.) Core spread still matters for the margins of the other cores
(headroom about 1.0-1.3x the book spreads, TOLERANCES.md), so sorting cores (x0.5) is still wanted. The material ranking above is unchanged.
