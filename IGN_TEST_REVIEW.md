# Adaptive862 F7 IGN test — front-side layout, revision 3 (original design rules)

Engineering prototype, not a vehicle-use release. This branch is isolated from main / the basic F7 branch.

## Layout and circuit
- Based on the KiCad 8 layout supplied by Per Arne. IC1 position is preserved precisely as U80 (105.438,104.48 mm, 180 degrees, F.Cu); U81 and U82 share the same X and orientation.
- 3 UCC27524ADR, C185857. The F7 MCU module remains Mega MCU100-F7 revision 0.2 (STM32F765VGT6); no F4 module copied from the supplied board.
- Pin groups follow the user's physical arrangement: INB/OUTB odd channels, INA/OUTA even channels. 1 kΩ series on each MCU input, 100 kΩ pulldown after series; 10 Ω series on each output, existing 50 mA PTC retained and moved into the output group, 1 kΩ pulldown after PTC. 100 nF at each VDD, 10 µF local bulk capacitor. All 39 ignition parts including the six existing fuses are on F.Cu.
- Digital +5V supplied via 0.4 mm In1.Cu route, source tap at (128.052399,151.765001 mm); no connection to +5VA. Bulk capacitor supply taps and local GND stitching vias. 100 nF local traces close to VDD.
- Preserved original connector-side traces, trimmed ignition output traces locally, and retained the original F7 input-via connections. Imported CAN2 rerouting and relocated five GND stitching vias from the supplied board while retaining GND net assignments. The large front-side logo directly under the new components was removed; the other front and back graphics remain.

## Local verification
- The supplied unfinished user PCB (with old F4 module) showed 41 unconnected items, 5 dangling tracks and 5 dangling vias after zone refill. It had no copper clearance errors.
- Converted PCB and schematic use original KiCad 8 file formats (20240108 and 20231120); checked using available KiCad 10.0.8, not a native KiCad 8 executable.
- New layout adds 236 traces and 31 vias to the trimmed carrier (before: 763 new traces and 45 vias in first draft). CAN2 reroute is separate. All three ICs remain in the aligned front layout. The connector-side pull-down R97 is placed nearer its original connector trace, and F9/R96 relocated for clearance.
- PCB and schematic netlist agree for all 39 ignition parts. All parts on front; board footprint and copper geometry is identical between routed and legacy-format copy.
- Carrier DRC using the original uaefi.kicad_dru (0.4 mm outer-layer IGN clearance, 0.15 mm on inner layers) after CLI zone refill: zero unconnected items, clearance errors, hole clearance errors and dangling tracks/vias. The first CI run revealed the previously missing custom rule file; the clearance-aware layout and filled zones now pass that rule locally without changing any rules. Ignition sheet ERC: no reported violations. Existing 54 silk-over-copper / 43 silk-overlap / mirrored text and local library-link warnings remain; no added silk issues compared with original carrier.
- JLC curated BOM and CPL: 492 unique designators (459 from R4 plus 33 new); six existing fuses have their new coordinates. Preserve R4 CAN2, D415, EGT and connector corrections, and exclude DNP C123. Workflow verifies part codes and every expected placement against the merged output before generating the matched test package.

## Prototype verification before road use
- Check the assembled F7 output pin mapping and polarity, power-up/reset/shutdown, brownout, and +5V transient response. TI specifies 4.5 V minimum operating VDD for UCC27524A. EN is tied high, and MCU buffer configuration needs test.
- Check each intended ignition module input load; the 50 mA PTC was retained as an initial protection measure, not a short-circuit guarantee. Verify PTC trip behavior and series-resistor power with real loads. This is a logic-level driver, not a coil primary driver.
- Check complete merged Gerbers, component rotations and solder mask in JLC's assembly preview. Module-internal copper is outside the carrier DRC model; a successful merge is not equivalent to full electrical sign-off.

## JLC rotation normalization
The frame export uses KiCad angles of 180 degrees for U80–U82. Hellen One's `kicad/footprints.csv` maps their SOIC footprint to `SO8`; its `bin/jlc_kicad_tools/cpl_rotations_db.csv` applies 270 degrees to `^SO[1-9]`. Therefore the merged JLC CPL uses 90 degrees, not 180. The curated CPL now matches that convention. Only these three rows changed; check pin 1 of C185857 in JLC's assembly preview before ordering. No schematic/PCB changes were required.
