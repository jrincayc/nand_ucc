# Wire-only RAM bit plane (2026-12-30)

Question (Joshua): core RAM is usually held up by its wires alone; does the plate cost energy, and can the RAM plane be drawn without one?
Drawing: `cad/mem/out/ram_wire_only.svg` (generator `cad/mem/ram_wire_only.py`, standard-library Python). Schematic of the support only; **not simulated, not built.**

## What is the same
Everything electrical: 256 memory cores per bit plane, 4 wires through each (word thread 1 turn, sense 1 turn, information A and B), 8 bit planes plus the select plane, 14 mm pitch, same wire lengths (sense and information serpentines about 3.6 m each).

## What changes
* **Stitching.** Sense and the two information wires go up through a core's hole, over the case top, down through the 7 mm gap to the next core, under the case, and up through the next hole. Each core is encircled once (one turn), so the winding is the same as in the plate design, and the stitches themselves hold the core in x and y. Information B is stitched the opposite way (down through the hole) for the opposing winding.
* **Spacers.** The word thread is taut between the top and bottom frame bars; a paper or glass sleeve of 11.5 mm (14 mm pitch minus the 2.5 mm case) between cores fixes z. A column is a string of beads in tension; a touch of shellac at each stitch locks it.
* **Frame.** Four insulating bars (sealed hardwood, vulcanite or slate) at the plane edge carry the row-end posts that the serpentines turn around and are tensioned on. The nearest metal-free material to any core is 7 mm or more away, so the question of loss in a plate does not arise; the frame is far from the flux.

## Open (nothing here is tested)
* Lateral stiffness: rows are held only by their own stitches and the word columns; sag between rows and hum under vibration are not estimated. Shellac at each stitch (1,792 stitched points per plane over three wires) is a hand job.
* Sense and information bundles run side by side for 3.6 m: coupling is the same as in the plate design (not changed), but spacing is now set by stitching, not by channels; the plate had 2 mm channels.
* The select plate (core with 10 + 10 + 5 + 8 = 33 turns) hangs on its own windings in principle, but its drive and bias lines are bulky; keep a plate or a frame with posts there.
* Handling of 256 word threads across 9 planes: the stack is built by stringing cores onto the 256 word threads plane by plane, which is probably harder than dropping cases into pockets; compare with the plate in a hand-threading trial.
* For the CPU, memsel and memout the argument is weaker (12 to 95 turns per core and five loops each; 4,873 cores): they stay on plates as a placement jig unless the windings can carry them.
