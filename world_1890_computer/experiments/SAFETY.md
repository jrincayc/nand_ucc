# Safety for the experiments and for building the computer

Read this before doing any experiment in this directory, and again before planning to build more than a few of anything.
I am an AI model, not an industrial hygienist: the numbers below are from the sources cited, and the product's safety data
sheet (SDS) and your local rules override anything here.

## The key idea: one-off dose versus daily dose
A single experiment and a production line differ by a factor of hundreds in exposure, and the standards are written for the
second. OSHA's lead standard (29 CFR 1910.1025) sets 50 micrograms of lead per cubic metre of air as an 8-hour average and
30 as the level that triggers monitoring and medical surveillance; the limit is lowered for shifts longer than 8 hours
(400 divided by hours worked). It also says lead enters the body by breathing and by swallowing, not through the skin. So the
route to worry about is hands to mouth and dust you breathe, and the exposure that matters adds up over weeks. A person who
handles lead once and eats with unwashed hands will probably not notice anything. Someone doing it daily can be seriously harmed,
and children and pregnant people in the same house are the most sensitive. The rule for this project: **an experiment should be
designed so that the hazard is absent, not so that the dose is small.** Building the computers (many cores, many discs, hundreds
of metres of wire, years of it) is a job, and needs the hierarchy below.

Hierarchy of controls, in order of preference: eliminate the hazard; substitute something safer; contain it (ventilation, wet
methods, enclosure); administrative rules (separate areas, washing, no food); protective equipment last.

## Hazards in this project
| Hazard | Where it appears | Experiment level | Production level |
|---|---|---|---|
| Lead and lead compounds (galena PbS, lead foil, lead solder, lead sheet, lead shot) | contacts in EXPERIMENT_COPPER_OXIDE.md (as first written), galena detector option in ../ROM.md, ../RECTIFIERS.md, solder | Do not use. Substitute tin foil, brass, graphite or silver paint contacts. Do not buy or crush galena. Use lead-free solder. | Lead standard applies: air monitoring, medical monitoring, no food, wash and change before leaving. Prefer to design lead out. |
| Hot copper at 800-1000 C | making Cu2O discs | Burns and fire, see below | Furnace or oven with controlled air, not a flame |
| Copper(I) oxide dust and scale | sanding or flaking discs | Harmful if inhaled or swallowed, and serious eye damage (see the SDS section below). Wet-sand only, goggles, dust mask, nitrile gloves, no dry sanding | Local exhaust; limit about 1 mg per cubic metre for the oxide dust (SDS), 0.1 mg per cubic metre for copper fume (OSHA) |
| Cleaning acid and salt, copper acetate and chloride solutions | vinegar-and-salt cleaning | Spent solution contains dissolved copper, which is very toxic to aquatic life: collect it in a labelled jar, do not pour it down a drain or onto soil, do not mix with bleach or hydrogen peroxide, keep food utensils separate | Waste handled per local rules |
| Propane or other torch | heating discs | Burns, fire, carbon monoxide: outdoors, fuel off when not in use | Fixed furnace with ventilation |
| Mains and stored energy | power supplies, any transformer | Use a low-voltage supply (5 V). Never open a mains supply or an old capacitor | Qualified electrician, lockout |
| Inductive spikes, MOSFET and Arduino | EXPERIMENT_CORE_CREEP.md | Flyback diode across every winding, fused supply, series resistor, no more than 0.2 A into a disc | Same |
| Surplus parts | old magnetic amplifiers, transformers, capacitors | Old oil-filled or potted parts may contain PCBs, and older capacitors may be oil-filled: do not cut them open, do not burn them, do not take them apart indoors | Not used |
| Burning off enamel or insulation | stripping wire ends | Scrape or sand the enamel, or use a hot soldering iron with ventilation; do not burn wire in an open flame indoors (fumes) | Mechanical stripping |
| Magnetic alloy dust and fume (nickel, cobalt and others in core alloys) | making or grinding cores | Not needed: buy cores | Nickel is a recognised carcinogen as dust and fume, and cobalt has a low limit (OSHA table Z-1 lists 0.1 mg per cubic metre for cobalt metal, dust and fume): wet methods, extraction |
| Hydrogen annealing | making Permalloy and other square-loop alloys | Do not attempt | Fire and explosion hazard at furnace temperatures: a trained operator, gas detection, purge procedure |
| Selenium, cadmium, mercury (selenium rectifiers, some solders, old switches) | ../RECTIFIERS.md options, relays | Do not use | Each has its own OSHA standard or limit; check the SDS and the standard before ever considering it |
| Machines (winding machine, lathe, press) | winding machines, shop | Guards on all rotating parts, no gloves near rotating shafts, tie hair, stop before adjusting | Machine guarding rules |

## Step-by-step hygiene for the copper oxide experiment
1. Separate a hot area (outdoors or at an open window, on brick, steel plate or concrete) from a clean area (a table with the meters), and keep food and drink out of both. See figures/cuox_bench_setup.svg.
2. Safety glasses on before the torch is lit. Gloves for hot work (leather), tongs for anything hot, long hair tied back, no loose sleeves. Hot copper looks cool well before it is: treat it as hot until it has been cooled in water or has sat about ten minutes.
3. Quench in a pail with the face turned away: steam can scald. The quench water now holds oxide flakes: treat it as waste (step 8).
4. Wet-sand the scale, do not dry-sand. Wear goggles (not just glasses: the oxide is rated as causing serious eye damage), a dust mask rated for fine dust (for example N95 or FFP2) and nitrile gloves. Wipe the bench with a damp cloth and put the cloth in a bag.
5. Clamp the contact material: tin foil, a brass screw tip, or pencil graphite (graphite is carbon, not lead).
6. Wash hands with soap and water before eating, drinking, or touching your face or phone, and clean the bench.
7. Keep the tools used for this separate from kitchen tools.
8. Waste: sanding water, quench water, cleaning solution, flakes and the used cloth go into a closed, labelled container and are taken to your local hazardous-waste collection. They do not go down the drain, the toilet or the garden (the SDS lists copper(I) oxide as very toxic to aquatic life with long-lasting effects).
9. If dust gets in the eyes, rinse with water for at least 15 minutes and get medical attention; if you breathe a lot of dust, go to fresh air and get medical help if you have symptoms.

## Copper(I) oxide data (supplier SDS, Fisher Scientific, product AA4018906)
This is for the reagent powder; sanded dust from a homemade disc should be treated the same way. Classification: signal word Danger;
acute oral toxicity category 4 and acute inhalation toxicity (dusts) category 4 ("harmful if swallowed or inhaled"); serious eye damage
category 1; very toxic to aquatic life with long-lasting effects. Rat data: oral LD50 928-2000 mg/kg, dermal LD50 above 2000 mg/kg,
inhalation LC50 3.69 and 2.92 mg/L over 4 hours. The SDS gives an exposure value of 1 mg per cubic metre (TWA) and IDLH 100 mg per cubic
metre; it does not say which agency each belongs to, so check the source before quoting them. The numbers show that the dust is the
hazard (inhalation and eyes), more than touching a disc: skin contact is low-toxicity. The disposal rule is the part I got wrong
before: it must not go to drains or sewers.

## About my earlier text
EXPERIMENT_COPPER_OXIDE.md originally suggested a lead disc as one option and gave a single sentence of safety advice. That was
inadequate: lead does not belong in the experiment because other contact materials answer the same question. The safety section there
now points here. The galena and lead results in ../ROM.md are simulation only; nobody should handle galena for this project without
the controls above.

## Hazards of the 1890s process itself (information, not instructions)
The old industry that made rectifiers, wire, cores and varnishes had occupational diseases that are now well understood: lead
poisoning in solder, glaze, battery and sheet work; silicosis; solvent and varnish fumes; mercury; arsenic from some pigments and
alloys; and mechanical injury. Replicating the process as written means replicating the exposures. The computer design should be
judged on that axis too: a part that needs no lead, no cadmium, no selenium and no hydrogen furnace is cheaper to build safely.

## Bench electronics (core creep rig and demo rungs 0-2)
Low voltage, but not harmless:
- **Inductive kick.** Every winding that is pulsed (creep rig set/reset winding, the clock strings) needs a flyback diode across it, or the MOSFET that switches it will be destroyed and the spike can reach 100 V or more.
- **The clock rail of the demo is about 100 V DC (60 V minimum if the core threshold is near the model's, 100 V to cover up to 3x)** (compliance for the 0.34 A pulse into a string of cores). Treat it as live: enclosed, fused, discharge the capacitors before touching, no bare terminals. The 9 V write supply and the 5 V logic are not a shock hazard but a 9 V battery or a bench supply can melt thin enamelled wire and burn skin when shorted: fuse them.
- **Fuse the supplies** (500 mA fast fuse on the 9 V and 5 V lines, 2 A on the clock rail) and set a bench-supply current limit before the first power-up.
- **Enamelled wire.** Do not burn the enamel off over a bare skin or in a closed room; scrape it or use a solder pot with extraction. Solder with ventilation, lead-free solder.
- **Surplus cores.** Do not open oil-filled or potted parts. The Metglas cores listed in BOM.md are modern and lead-free; their cases are not a hazard unless cut or ground (amorphous cobalt ribbon dust: treat like cobalt, OSHA 0.1 mg/m3).
- **Clock driver resistors** dissipate up to 3 W each at 5 kHz (20 W at the full clock rate): mount them clear of the cores, leads and the board, on standoffs, and let the demo run at 1 to 5 kHz unless you have heat sinks. Use metal-oxide or metal-film, not wirewound (inductance). The 100 V rail cap holds about 5 mJ at 10 uF: discharge it through a bleeder before touching.
- **Hot components.** A string of 7 cores carrying 0.34 A pulses stays cool at the intended duty (14 us pulses, a few kHz at most); the 2.7 ohm and 22 ohm resistors do not exceed 0.1 W at that duty. Check by touch after the first minute, before leaving it running.

## Sources
- OSHA, Lead, 29 CFR 1910.1025 (general industry): PEL 50 micrograms per cubic metre, action level 30, hours adjustment, routes of entry (Appendix A).
- OSHA, Table Z-1 limits for air contaminants, 29 CFR 1910.1000 (cobalt 0.1 mg per cubic metre).
- Fisher Scientific SDS for copper(I) oxide, product AA4018906 (hazard classes, LD50 and LC50, handling, disposal); the dust hazard was pointed out by Joshua.
- NIOSH, copper fume: OSHA limit 0.1 mg per cubic metre as an 8-hour average.
