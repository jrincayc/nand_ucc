# Notes from Meyerhoff (ed.), Digital Applications of Magnetic Devices (1960)

Source: https://archive.org/details/digital_applications_of_magnetic_devices (marked Public Domain Mark;
uploader found no copyright renewal).
These are NOT transcriptions. They come from a summarising reader over the OCR text and have not been
checked against page images. Only parts of the book were sampled. Verify every number before use.

## Organisation
Part I fundamentals (ch 1-7); II parallel magnetic pulse amplifiers (8-13); III delay parallel (14-15);
IV series (16-21); V memories (22-26); VI transistor-magnetic (27-29); VII other (30-31); appendix.

## Parallel amplifiers (ch 8-10)
- Single-diode loop (unconditional transfer) and split-winding loop (conditional; 2 diodes, 2 resistors, choke).
- Driven by CURRENT pulses from high-impedance drivers: example read current 0.100 to 0.125 A, rise 1-2 us.
- Cores: 4-79 Mo-permalloy tape bobbins. Diodes: germanium (1N279 in the example); forward behaviour matters most.
- Example: 8 read turns, 40 input-side turns, 12 uH choke (15%), 5% resistors, 10 ohm balancing.
- Design is worst-case over min/max parameters. Noise factor about 0.1.
- At least two clock phases; logic elements about three; systems up to six. Fan-out needs buffer drivers.

## Series amplifiers (ch 16-21)
- Driven by a VOLTAGE source: example square wave about 707 kc, 650 W, two phases of 35 V p-p, regulation 7%.
  A sine-wave source with feedback is mentioned as an alternative. Control circuits run from 60 cps.
- Control circuits: 10% supply variation; core squareness above 0.93.
- A prototype machine: 2,806 amplifiers, 25,161 diodes, 663 transistors, 12,748 resistors.
  Failures were mostly diodes.

## Cores and diodes (ch 5, 6, appendix)
- Core 231-001/002: 16 mm mean path, about 22 wraps, flux 0.295-0.345 uWb, threshold 0.20-0.22 A-turn,
  switching constant 0.47-0.545 A-turn us, squareness at least 0.90.
- Mo-permalloy: flux -0.056% per C; threshold -0.1 to -0.2% per C.
- Squareness 0.8 or more is called square. 50 Ni-Fe 2 mil tape is eddy-current limited.
- Diodes: low forward transient drop matters more than fast recovery. Appendix diode tables not yet read.
