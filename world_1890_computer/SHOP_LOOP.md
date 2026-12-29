# Mock shop controller: instructions per command (2026-12-29)

Why: SHOP_COMPUTER_NEEDS.md estimated 200 instructions per command ("not measured") and concluded that one computer for nine units needs about 180 instr/s, while nine small computers need about 20 each. This measures the interpreter part.

## What was built (`workloads/shop/make_shop.py`, `isa_additions/export_shop.py`)
A Hack-vN assembly program that reads a per-unit tape from ROM and issues commands to memory-mapped module registers (the arm window 0x0FF0 to 0x0FFF stands in for the module interface). Ops: MOVE (axis, 16-bit count: writes count low, count high and a start pulse, then updates a 16-bit position with the K4 sign-test carry and polls a done byte), SET (output latch), TOOL (turret select and pulse), PROBE (command and contact poll), END. Mix per 30-op tape: 50 % MOVE, 25 % SET, 8 % TOOL, 17 % PROBE (random, seed 1). `NU=1` is one computer for one unit (option B). `NU=9` is one computer for nine units, round robin, with a context switch after every command (option A): save and restore of tape pointer and position (4 bytes) through a unit block table.
Checked: the reference CPU model and the gate netlist agree, the arm log (including the final position bytes, so the carry logic is tested) equals a Python model, and netlist_sim passes both at mem 17 (4,678 cores, in-tick CPU, `NS_RAM=256`; RAM used 15 B and 100 B). Data: `netlist_sim/data/SHOP1.prog.txt`, `SHOP9.prog.txt`.
Not modelled: input contacts and done flags are RAM bytes preset to "ready" (polls succeed on the first read; waiting time is idle time, not instructions); outputs go to the arm window; no error handling, no homing procedures, no touch searches, a tape in ROM not read from a tape reader.

## Results
| | commands | instructions | ticks | instr per command | ticks per instruction |
|---|---|---|---|---|---|
| NU = 1 (B) | 30 | 2,204 | 6,069 | **73** (includes about 40 of start-up) | 2.75 |
| NU = 9 (A, switch every command) | 270 | 45,785 | 126,431 | **170** (the switch costs about 97) | 2.76 |

Capacity of the in-tick R5 CPU (T = 50, 28 us per level): 714 ticks/s, **259 instr/s**.
Command rate from SHOP_COMPUTER_NEEDS.md: one command per unit per 10 s (20 mm at 2 mm/s).

| case | instr per command | needed (instr/s) | share of 259 |
|---|---|---|---|
| B, one unit, interpreter only | 73 | 7 | 3 % |
| A, nine units, interpreter only | 170 | 153 | 59 % |
| B, plus tuned Huffman decode of the command (3 symbols at 134 instr each) | 477 | 48 | 18 % |
| A, plus tuned Huffman decode | 573 | 516 | **199 %** |
Decoder cost from K5fast: 80,712 instr for 600 symbols = 134 per symbol (K5, the R6 routine: 420 per symbol). A MOVE is an op symbol plus two 12-bit numbers; 3 symbols per command is a guess (the TAPE_CODING.md tokens may differ, and the numbers may be delta coded).

## What it says
1. The interpreter alone is 73 instructions per command, about a third of the 200 guessed, and the single-unit computer needs about 7 instr/s. The context switch of one computer serving nine units more than doubles it (170), and is the part a better design (per-unit register banks, run several commands per visit, or hardware per-unit tape pointers) could remove.
2. **The 180 instr/s in SHOP_COMPUTER_NEEDS.md applies only to option A (one computer for nine units).** Measured, option A needs 153 instr/s with an uncompressed tape: 59 % of the in-tick CPU (259 instr/s), so it holds with 41 % margin and the faster CPU is needed. Each computer of option B needs 7 to 48 instr/s and would run happily on the slower, smaller MDR CPU (about 230 instr/s there is far more than needed).
3. **A Huffman-coded tape breaks option A**: decoding costs more than interpreting. 516 instr/s needed against 259 available. Options for A: an uncompressed tape (more tape: 266 kbit of plans is about 5 to 6 times larger raw, about 1.5 Mbit, 500 m of tape at the 320 m per Mbit in COMPUTER_MATERIALS_1890.md), a hardware tape decoder, decoding ahead of time into RAM (it only needs one block), or a clock at least 2 times faster.
4. This is a mock: homing, probing and touch search loops, error handling and the tape reader were left out and would add instructions. Use the numbers as a floor.

## Direction chosen 2026-12-29: more than one computer (option B)
Joshua leans towards several computers, one per unit or per small group of units, not one for the whole shop. Consequences from the measurements above:
* Each computer needs 7 instr/s (uncompressed tape) to about 48 (Huffman tape) against 259 available, so speed is not binding for B and the 180 instr/s figure no longer sizes the CPU.
* That changes the earlier MDR decision for B: the MDR CPU (3,853 cores, about 230 instr/s) saves about 1,061 cores per computer, 9 computers about 9,500 cores, and still runs 5 to 30 times faster than needed. For the shop computers the MDR is the better base; the in-tick CPU stays the reference for any single fast computer (for example the replicator's own controller, or if option A returns). Not yet re-run: ROM size per unit and the R5 read budget at T = 30 (fits, 4 levels spare).
* The remaining open sizing questions are in SHOP_COMPUTER_NEEDS.md section 5: a cell-sized CPU may be a third of Hack-vN, the common ROM core repeated nine times, per-unit counters (the largest shared cost, 13,000 to 17,000 cores in total).
