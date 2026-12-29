"""Build MATERIAL_MATRIX.md from doc_template.md and results/tables.md."""
import re
t = open('results/tables.md').read()
def sect(a, b=None):
    i = t.index(a); j = t.index(b) if b else len(t); return t[i:j].strip()
safety = "**Safety and scope.** Galena (PbS) is a lead compound. It is in the matrix as a simulation-only parameter set; this project gives no contact, handling or build guidance for it, and its schematics are only the same circuit diagrams as for the other diodes. Experiments with lead compounds are not proposed. Cu2O dust is toxic when inhaled (experiments/SAFETY.md)."
findings = """## Findings

* **Demo parts confirmed.** 2714A (or the book Mo-permalloy) with silicon, germanium junction or 1N34A diodes: both rungs pass every random build, in designs with the demo's turns (or 2x turns with a half-size core), and within the diode rating for silicon and germanium.
* **Zero-drop diode fails with every core.** The logic needs the forward drop to block ZERO noise; the control row shows it is a requirement, not a nuisance.
* **Cu2O works only above my assumed current rating** (0.2 A/cm2 scaled; pulse rating unknown), except Orthonol with the 2 cm2 disc. Typical builds need 0.2 to 0.5 A in the loops, so disc area (about 2 cm2 or more) and its pulse rating are the open question, not logic margin. 11 of 12 builds is the usual outcome for rung 1 with small discs.
* **Ferrite works in simulation only after the loop inductance is matched to the core energy.** With the demo's 70 uH x s^2 both ferrites showed "None found"; with energy-matched L and R they work with silicon, germanium junction and Cu2O, mostly above the diode rating (large threshold means large loop current or many turns). They need big cores (NASA ferrite about 22 mm2 section, path 37 mm) and the threshold values are literature numbers I could not check against pulse data.
* **Si-Fe and Orthonol** (12 um tape) work, again mostly over rating; both rely on tape that CORES.md already flags as hard to make.
* **Stock iron (50 um): None found with every diode.** Eddy-current switching constant about 6,900 A/m.us (200x the book core) and squareness 0.6. Even best-case 12 um iron foil gives only one marginal pass (silicon, over rating) and rung-0-only results.
* **Galena** (assumed parameters, rating 20 mA) works in simulation only with 96 turns on the output winding (about 0.06 A, three times its assumed rating) and a 56 us phase. Treat it as: not practical, and the parameters are guesses.
* **"None found" is limited to the searched space** (see method); the ferrite case shows an unsearched variable (loop L) can flip a cell."""
d = open('doc_template.md').read()
d = d.replace('{{SAFETY}}', safety).replace('{{FINDINGS}}', findings)
d = d.replace('{{CORE_PARAMS}}', sect('### Core parameters', '### Diode parameters'))
d = d.replace('{{DIODE_PARAMS}}', sect('### Diode parameters', '### Result matrix'))
d = d.replace('{{RESULT_MATRIX}}', sect('### Result matrix', '### Best design'))
d = d.replace('{{DESIGNS}}', sect('### Best design'))
open('MATERIAL_MATRIX.md', 'w').write(d)
