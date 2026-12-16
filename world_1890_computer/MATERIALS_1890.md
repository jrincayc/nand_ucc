# Materials and processes for the computer, v0.1 (2026-12-15)

Availability is from a quick web search and general knowledge. "Check" = not verified against a period source.

| Need | 1890 source | Our process | Status |
|---|---|---|---|
| Copper sheet, wire | electrolytic refining was established | roll, draw (wire is stock) | ok; purity suited to Cu2O: check |
| Cu2O diodes | copper | furnace about 1000 C, anneal, strip CuO in acid, soft lead contact | route known from Grondahl (1920s); our tolerances unknown |
| Iron oxide, MnO2, magnesia | rouge/ore; Leclanche cell depolariser; refractory | weigh, mill, calcine, press, fire, cool | chemicals ok; purity and particle size: check |
| Ferrite firing | porcelain kilns, Seger cones (1886), Le Chatelier thermocouple (1886) | controlled atmosphere and cooling | hardest step |
| Nickel, iron for Ni-Fe tape | refined nickel is stock (Mond process patented 1890, industrial later: check) | melt, roll to about 50 um, hydrogen anneal | hydrogen by electrolysis |
| Insulation, capacitors | enamel/silk/cotton, mica, paraffined paper | stock | ok |
| Resistors | iron or nickel-silver wire | wind | ok |
| Clock supply | dynamo practice; Tesla high-frequency alternator (patent 447,921, 1891) | toothed-rotor alternator | frequency to be chosen |
| Paper tape | Wheatstone slip, perforator and transmitter (from the 1860s) | design our own reader and punch | ok |
| Punched cards | Hollerith, 1890 census | design reader and punch | ok, bulkier than tape |

Processes to design and count: oxidation furnace; acid strip and wash; powder mill and balance;
core press and die; kiln with atmosphere control; core tester and sorter; diode tester and sorter;
coil and core winding; wire threading of memory planes; soldering; tape punch and reader.

Testers matter: with loose process control, sorting by measurement may replace accuracy.

## External storage (rough, guesses)
10^6 bits (TECH_GAPS G2) at 8 data holes per row, 10 rows per inch: 125,000 rows, about 320 m of tape;
about 20 minutes to read at 100 rows/s. The same on 288-position cards: about 3,500 cards.
The reader and punch are part types of the replicator and must be counted.
Hack-vN runs code from a 4 KiB ROM, so a tape machine needs a small woven-wire loader, code and
overlays in core RAM, and either a changed memory map or a tape port. Each RAM bit is a core:
4 KiB is 32,768 cores (build time and reliability, not many description bits).
