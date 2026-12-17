# Copper oxide rectifier measurements (first search, 2026-12-16)

All from secondary descriptions of commercial 1930s-50s cells. None are pulse
measurements, and none are for a cell made by our processes.

| quantity | value | source |
|---|---|---|
| forward | about 0.4 A/in2 (0.06 A/cm2) at 0.5 V; 1 A/in2 (0.155 A/cm2) at 0.6 V | Sams, Metallic Rectifiers, 1957 |
| forward resistance | "several ohms" for 1 cm2, 26 C | NBS high-frequency voltage measurement circular |
| reverse | about 2 mA at 10 V (read as per in2) | Sams 1957 |
| reverse resistance | about 11,000 (unit cut off in the extract; taken as ohm for 1 cm2) | NBS |
| capacitance | about 0.02 uF/cm2 (50 kc to 5 Mc) | NBS |
| capacitance, diffused rectifiers in general | 0.01 to 2 uF/in2 | Conti, Metallic Rectifiers and Crystal Diodes, 1958 |
| voltage rating | 2 to 10 V rms per cell | Sams 1957 |
| aging | forward resistance rises about 10% a year idle; stabilises after 6-12 months in use | Sams 1957 (summarised) |
| manufacture | rolled Chilean copper; oxidise near 1000 C about 10 min; anneal, quench; strip black CuO with acid | Sams 1957 |
| heat treatment | slow cooling gives higher reverse breakdown than quenching | Brattain, Rev. Mod. Phys. 23, 203 (1951) |

Links: https://gammaelectronics.xyz/sams_metallic_4.html ,
https://digital.library.unt.edu/ark%3A/67531/metadc100741/m1/13/ ,
https://www.worldradiohistory.com/BOOKSHELF-ARH/Technology/Rider-Books/Rider-Metalic-rectifiers-and-Crystal-Diodes-Conti-1958.pdf

## Rough sizing (estimate made before simulating; see TOLERANCES.md, chain results favour about 0.2 cm2)
A disc of about 0.65 cm2 (9 mm) would carry 0.1 A at 0.15 A/cm2, about 0.6 V,
below the germanium diode's 0.75-0.9 V. Its capacitance at 0.02 uF/cm2 is
0.013 uF: about 13 mA to swing 1 V in 1 us. Reverse resistance about 17 kohm,
above the book's "few thousand ohms" for parallel loops.

## Still needed
Pulse forward behaviour (forward recovery), capacitance against bias, and curves
above 0.2 A/cm2. Conti figs. 3-4 and 3-5 have curves that the text extract did
not give. A disc we oxidise ourselves could differ widely.
