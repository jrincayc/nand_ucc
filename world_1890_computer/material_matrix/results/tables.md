### Core parameters

| core | Bs (T) | F0 (A/m) | Sw used (A/m.us) | S | rho (uOhm.cm) | t (um) | reference core: section (mm2), path (mm), F0 (At), Gs (At.us) |
|---|---|---|---|---|---|---|---|
| 2714A | 0.57 | 13.125 | 31.7 | 0.9 | 142 | 20 | 4.0, 16.0, 0.210, 0.508 |
| Mo-permalloy 4-79 | 0.7 | 13.125 | 31.7 | 0.9 | 57 | 6.35 | 3.3, 16.0, 0.210, 0.508 |
| 50-50 NiFe (Orthonol) 12.7um | 1.5 | 19.5 | 67.2 | 0.9 | 45 | 12.7 | 1.5, 16.0, 0.312, 1.075 |
| 3.5% Si-Fe (Magnesil) 12um | 1.8 | 51.3 | 64.8 | 0.9 | 50 | 12 | 1.3, 16.0, 0.821, 1.037 |
| Mn-Mg-Zn ferrite (NASA 1967) | 0.106 | 60.5 | 39.8 | 0.95 | 0 | 0 | 21.7, 36.6, 2.214, 1.457 |
| Mg-Mn ferrite (memory core) | 0.22 | 150 | 63.7 | 0.95 | 0 | 0 | 10.5, 25.4, 3.811, 1.618 |
| Stock iron 50um (annealed wrought iron) | 2.15 | 123.5 | 6926.5 | 0.6 | 9.7 | 50 | 1.1, 16.0, 1.976, 110.825 |
| Iron foil 12um (best case annealed electrolytic) | 2.15 | 29.5 | 399.0 | 0.75 | 9.7 | 12 | 1.1, 16.0, 0.472, 6.384 |

Basis of each row:

* **2714A**: DEMO ASSUMPTION: F0 and Gs of the book Mo-permalloy core (0.21 At and 0.5075 At.us on 16 mm) as used by the demo; Bs rho from the Metglas bulletin (CORES.md); thickness 20 um is a recollection; not measured for 2714A
* **Mo-permalloy 4-79**: Book core values (Meyerhoff table A.1: F0 0.21 At and Gs 0.5075 At.us on 16 mm; 1/4 mil tape); flux scaled to the demo 4.608 uWb by a larger core
* **50-50 NiFe (Orthonol) 12.7um**: F0 = book 13.1 + (DC Hc 0.1 Oe = 8 A/m minus book DC 1.6 A/m) (CORES.md table); Sw = eddy estimate; squareness assumed
* **3.5% Si-Fe (Magnesil) 12um**: F0 = book 13.1 + (DC Hc 0.5 Oe = 39.8 A/m minus 1.6) (CORES.md table); Sw eddy estimate; squareness assumed (grain-oriented can be high)
* **Mn-Mg-Zn ferrite (NASA 1967)**: NASA NTRS 19670006062 Table IV best composition: Hc 0.76 Oe; Sw 0.50 us.Oe; Br 1010 G; Br/Bm 0.95 (Bm = 1010/0.95 G); laminated-array ferrite
* **Mg-Mn ferrite (memory core)**: Patent US2877183: rectangular Mg-Mn ferrites have Hc about 1.5-3 At/cm (low end used); Sw 0.8 us.Oe and Bs 0.22 T are RECALLED typical values not verified
* **Stock iron 50um (annealed wrought iron)**: Hc 112 A/m for 99.8% ingot iron (arXiv 1103.1069 table) + 11.5 A/m dynamic excess; Bs 2.15 T; rho 9.71 uOhm.cm (NIST); thinnest stock sheet 50 um assumed; squareness ASSUMED (iron has no square loop)
* **Iron foil 12um (best case annealed electrolytic)**: Electrolytic annealed iron Hc 18 A/m (arXiv 1103.1069) + 11.5; 12 um foil is an OPTIMISTIC assumption (rolled or electrodeposited foil); squareness ASSUMED

### Diode parameters

| diode | model | parameters | reverse | capacitance | rating (A) |
|---|---|---|---|---|---|
| Ideal diode (control) | ideal | no forward drop (1 mohm) | 1e+09 ohm | none | 0 |
| Silicon 1N4148 | shockley | n 1.752, Is 2.52e-9 A, Rs 0.568 ohm | 1e+07 ohm per diode | 4 pF per diode | 0.45 |
| Germanium junction (book fig A.9) | bookge | book table: 0.31 V at 1 mA, 0.45 at 10 mA, 0.58 at 37 mA, 0.75 at 83 mA, 0.92 at 165 mA, 1.3 at 0.5 A, 1.6 at 1 A | 1e+07 ohm per diode | 0 pF | 1.0 |
| Germanium point-contact 1N34A | shockley | n 1.5, Is 5e-7 A, Rs 15 ohm | 300000 ohm per diode | 1 pF per diode | 0.2 |
| Cu2O disc 0.2 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 0.2 cm2 | 11000 ohm.cm2 (= 55000 ohm) | 0.02 uF/cm2 (= 4.0 nF) | 0.04 |
| Cu2O disc 0.65 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 0.65 cm2 | 11000 ohm.cm2 (= 16923 ohm) | 0.02 uF/cm2 (= 13.0 nF) | 0.13 |
| Cu2O disc 2 cm2 | cuox | vk 0.43 V, 1.1 ohm.cm2 slope, area 2.0 cm2 | 11000 ohm.cm2 (= 5500 ohm) | 0.02 uF/cm2 (= 40.0 nF) | 0.4 |
| Galena point contact (SIMULATION ONLY) | shockley | n 2, Is 5e-5 A, Rs 40 ohm | 10000 ohm per diode | 1 pF per diode | 0.02 |

Basis of each row:

* **Ideal diode (control)**: Control: no forward drop or leakage; shows what the core alone allows
* **Silicon 1N4148**: SPICE model used by the demo (IS 2.52 nA; N 1.752; RS 0.568 ohm; CJ 4 pF); 0.45 A repetitive rating as recalled in CORES.md (check the datasheet)
* **Germanium junction (book fig A.9)**: Table read from Meyerhoff fig. A.9 (0.31 V at 1 mA to 1.6 V at 1 A); no leakage or capacitance in the source; 1 A rating is the top of the plotted curve
* **Germanium point-contact 1N34A**: Fitted loosely to 1N34A datasheets: VF max 1 V at 5 mA; IR 30 uA at 10 V; Cj 1 pF; IFSR repetitive 200 mA; typical curve not available (fit is a guess within those limits)
* **Cu2O disc 0.2 cm2**: Project fit (MODEL.md/RECTIFIERS.md: Sams 1957 and NBS); rating 0.2 A/cm2 is the continuous-use figure scaled (pulse rating unknown)
* **Cu2O disc 0.65 cm2**: As above for a 0.65 cm2 disc (the project nominal)
* **Cu2O disc 2 cm2**: As above for a 2 cm2 disc: large enough that the loop current stays within the continuous rating scaled from 0.2 A/cm2 (capacitance 40 nF)
* **Galena point contact (SIMULATION ONLY)**: ASSUMED: no measured data found. Forward about 0.2 V at 1 mA and 0.7 V at 10 mA; reverse 10 kohm; rating 20 mA is a guess (contact fuses). Lead compound: no build guidance is given anywhere in this project

### Result matrix (rows: core, columns: diode)

| core | Ideal diode (control) | Silicon 1N4148 | Germanium junction (book fig A.9) | Germanium point-contact 1N34A | Cu2O disc 0.2 cm2 | Cu2O disc 0.65 cm2 | Cu2O disc 2 cm2 | Galena point contact (sim only) |
|---|---|---|---|---|---|---|---|---|
| 2714A | None found | WORKS | WORKS | WORKS | works, over rating (11/12 builds) | works, over rating (11/12 builds) | marginal | works, over rating |
| Mo-permalloy 4-79 | None found | WORKS | WORKS | WORKS | works, over rating (11/12 builds) | works, over rating (11/12 builds) | marginal | works, over rating |
| 50-50 NiFe (Orthonol) 12.7um | None found | WORKS (11/12 builds) | WORKS (11/12 builds) | WORKS | works, over rating | works, over rating | WORKS | rung 0 only (corners) |
| 3.5% Si-Fe (Magnesil) 12um | None found | works, over rating (11/12 builds) | WORKS | works, over rating | works, over rating | works, over rating | works, over rating | works, over rating |
| Mn-Mg-Zn ferrite (NASA 1967) | None found | works, over rating (11/12 builds) | WORKS (11/12 builds) | rung 0 only (corners) | works, over rating | works, over rating | works, over rating | rung 0 only (corners) |
| Mg-Mn ferrite (memory core) | None found | works, over rating (11/12 builds) | works, over rating (11/12 builds) | rung 0 only (corners) | works, over rating | works, over rating (11/12 builds) | works, over rating | rung 0 only (corners) |
| Stock iron 50um (annealed wrought iron) | None found | None found | None found | None found | None found | None found | None found | None found |
| Iron foil 12um (best case annealed electrolytic) | None found | works, over rating | rung 0 only (corners) | rung 0 only (corners) | None found | None found | None found | None found |

### Best design found for each pair that is not "None found"

| core | diode | status | diodes per loop | N1/N2/Ni | loop L (uH), Rt (ohm) | clock (At) | N0 at 0.4 A | core size z, phase (us) | R0 / R1 builds ok | worst ONE, ZERO (R0 / R1) | peak loop A (rating) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2714A | Silicon 1N4148 | WORKS | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.06 | 0.231 (0.45) |
| 2714A | Germanium junction (book fig A.9) | WORKS | 5 | 12/2/3 | 70, 2.7 | 5.040 | 13 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.450 (1) |
| 2714A | Germanium point-contact 1N34A | WORKS | 1 | 24/4/6 | 280, 10.8 | 3.780 | 10 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.73, 0.12 | 0.167 (0.2) |
| 2714A | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.82, 1.00 | 0.228 (0.04) |
| 2714A | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.66, 1.00 | 0.473 (0.13) |
| 2714A | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 5 | 96/16/24 | 4480, 172.8 | 12.600 | 32 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.62, 0.24 | 0.061 (0.02) |
| Mo-permalloy 4-79 | Silicon 1N4148 | WORKS | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.06 | 0.231 (0.45) |
| Mo-permalloy 4-79 | Germanium junction (book fig A.9) | WORKS | 5 | 12/2/3 | 70, 2.7 | 5.040 | 13 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.450 (1) |
| Mo-permalloy 4-79 | Germanium point-contact 1N34A | WORKS | 1 | 24/4/6 | 280, 10.8 | 3.780 | 10 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.73, 0.12 | 0.167 (0.2) |
| Mo-permalloy 4-79 | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 9.240 | 24 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.82, 1.00 | 0.228 (0.04) |
| Mo-permalloy 4-79 | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.01 / 0.66, 1.00 | 0.473 (0.13) |
| Mo-permalloy 4-79 | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 5 | 96/16/24 | 4480, 172.8 | 12.600 | 32 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.62, 0.24 | 0.061 (0.02) |
| 50-50 NiFe (Orthonol) 12.7um | Silicon 1N4148 | WORKS | 5 | 96/16/24 | 4480, 172.8 | 4.368 | 11 | 1, 56 | 12/12 , 11/12 | 1.00, 0.00 / 0.86, 1.00 | 0.048 (0.45) |
| 50-50 NiFe (Orthonol) 12.7um | Germanium junction (book fig A.9) | WORKS | 3 | 12/2/3 | 70, 2.7 | 5.616 | 15 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.94, 1.00 | 0.495 (1) |
| 50-50 NiFe (Orthonol) 12.7um | Germanium point-contact 1N34A | WORKS | 5 | 96/16/24 | 1508, 58.15 | 3.432 | 9 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.86, 0.21 | 0.037 (0.2) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 94.23, 3.635 | 7.488 | 19 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.03 | 0.330 (0.04) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 9.984 | 25 | 1, 14 | 12/12 , 12/12 | 1.00, 0.02 / 1.00, 0.42 | 0.817 (0.13) |
| 50-50 NiFe (Orthonol) 12.7um | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 24/4/6 | 280, 10.8 | 13.728 | 35 | 1, 14 | corners only |  | 0.396 (0.02) |
| 3.5% Si-Fe (Magnesil) 12um | Silicon 1N4148 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 11.491 | 29 | 2, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.82, 1.00 | 1.009 (0.45) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium junction (book fig A.9) | WORKS | 5 | 24/4/6 | 35.81, 1.381 | 14.774 | 37 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.655 (1) |
| 3.5% Si-Fe (Magnesil) 12um | Germanium point-contact 1N34A | WORKS OVER RATING | 5 | 24/4/6 | 280, 10.8 | 68.947 | 173 | 2, 14 | 12/12 , 12/12 | 1.00, 0.00 / 0.70, 0.21 | 0.913 (0.2) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 143.2, 5.525 | 9.029 | 23 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.02 | 0.197 (0.04) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 35.81, 1.381 | 14.774 | 37 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.02 | 0.658 (0.13) |
| 3.5% Si-Fe (Magnesil) 12um | Galena point contact (SIMULATION ONLY) | WORKS OVER RATING | 1 | 24/4/6 | 280, 10.8 | 49.248 | 124 | 2, 56 | 12/12 , 12/12 | 1.00, 0.00 / 0.65, 0.24 | 0.933 (0.02) |
| Mn-Mg-Zn ferrite (NASA 1967) | Silicon 1N4148 | WORKS OVER RATING | 5 | 24/4/6 | 26.56, 1.024 | 39.855 | 100 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.774 (0.45) |
| Mn-Mg-Zn ferrite (NASA 1967) | Germanium junction (book fig A.9) | WORKS | 3 | 24/4/6 | 18.77, 0.7241 | 21.919 | 55 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 0.965 (1) |
| Mn-Mg-Zn ferrite (NASA 1967) | Germanium point-contact 1N34A | R0 ONLY (corners) | 1 | 24/4/6 | 26.56, 1.024 | 70.854 | 178 | 1, 14 | corners only |  | 2.000 (0.2) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 75.1, 2.897 | 21.919 | 55 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 0.485 (0.04) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 26.56, 1.024 | 30.999 | 78 | 1, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.374 (0.13) |
| Mn-Mg-Zn ferrite (NASA 1967) | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 24/4/6 | 26.56, 1.024 | 132.851 | 333 | 1, 14 | corners only |  | 2.000 (0.02) |
| Mg-Mn ferrite (memory core) | Silicon 1N4148 | WORKS OVER RATING | 5 | 24/4/6 | 15.43, 0.5951 | 41.916 | 105 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.822 (0.45) |
| Mg-Mn ferrite (memory core) | Germanium junction (book fig A.9) | WORKS OVER RATING | 5 | 24/4/6 | 15.43, 0.5951 | 41.916 | 105 | 1, 14 | 12/12 , 11/12 | 1.00, 0.00 / 1.00, 1.00 | 1.822 (1) |
| Mg-Mn ferrite (memory core) | Germanium point-contact 1N34A | R0 ONLY (corners) | 1 | 24/4/6 | 15.43, 0.5951 | 91.454 | 229 | 1, 14 | corners only |  | 2.000 (0.2) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.2 cm2 | WORKS OVER RATING | 5 | 48/8/12 | 43.65, 1.684 | 37.723 | 95 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 0.94, 0.03 | 0.829 (0.04) |
| Mg-Mn ferrite (memory core) | Cu2O disc 0.65 cm2 | WORKS OVER RATING | 2 | 24/4/6 | 10.91, 0.4209 | 29.639 | 75 | 0.5, 14 | 12/12 , 11/12 | 1.00, 0.00 / 0.63, 1.00 | 1.343 (0.13) |
| Mg-Mn ferrite (memory core) | Galena point contact (SIMULATION ONLY) | R0 ONLY (corners) | 1 | 48/8/12 | 61.72, 2.38 | 121.938 | 305 | 1, 14 | corners only |  | 2.000 (0.02) |
| Iron foil 12um (best case annealed electrolytic) | Silicon 1N4148 | WORKS OVER RATING | 3 | 24/4/6 | 62.29, 2.403 | 15.104 | 38 | 0.5, 56 | 12/12 , 12/12 | 1.00, 0.02 / 0.99, 0.09 | 0.667 (0.45) |
| Iron foil 12um (best case annealed electrolytic) | Germanium junction (book fig A.9) | R0 ONLY (corners) | 5 | 12/2/3 | 70, 2.7 | 28.320 | 71 | 2, 14 | corners only |  | 1.700 (1) |
| Iron foil 12um (best case annealed electrolytic) | Germanium point-contact 1N34A | R0 ONLY (corners) | 2 | 24/4/6 | 280, 10.8 | 15.104 | 38 | 2, 56 | corners only |  | 0.657 (0.2) |
| 2714A | Cu2O disc 2 cm2 | MARGINAL | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 10/12 | 1.00, 0.00 / 0.62, 1.00 | 0.485 (0.4) |
| Mo-permalloy 4-79 | Cu2O disc 2 cm2 | MARGINAL | 3 | 12/2/3 | 70, 2.7 | 12.600 | 32 | 0.5, 14 | 12/12 , 10/12 | 1.00, 0.00 / 0.62, 1.00 | 0.485 (0.4) |
| 50-50 NiFe (Orthonol) 12.7um | Cu2O disc 2 cm2 | WORKS | 1 | 12/2/3 | 70, 2.7 | 4.368 | 11 | 1, 56 | 12/12 , 12/12 | 1.00, 0.01 / 0.97, 0.14 | 0.387 (0.4) |
| 3.5% Si-Fe (Magnesil) 12um | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 12/2/3 | 70, 2.7 | 11.491 | 29 | 2, 56 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.05 | 1.023 (0.4) |
| Mn-Mg-Zn ferrite (NASA 1967) | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 18.77, 0.7241 | 28.182 | 71 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.266 (0.4) |
| Mg-Mn ferrite (memory core) | Cu2O disc 2 cm2 | WORKS OVER RATING | 5 | 24/4/6 | 10.91, 0.4209 | 37.723 | 95 | 0.5, 14 | 12/12 , 12/12 | 1.00, 0.00 / 1.00, 0.00 | 1.673 (0.4) |
