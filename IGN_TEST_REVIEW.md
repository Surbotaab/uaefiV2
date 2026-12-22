# Adaptive862 F7 IGN test — revision 5, front-side signal routing and simplified power layout

Engineering prototype, not a vehicle-use release. Isolated from main and the basic F7 branch.

## Layout and circuit
- Same schematic, F7 module (Mega MCU100-F7 rev 0.2, STM32F765VGT6), and 492-part curated BOM as revision 3. Three UCC27524ADR (C185857). Six 50 mA PTC fuses F5–F10 retained. All 39 ignition parts remain on F.Cu.
- ICs aligned on X=106.188 mm (shifted 0.75 mm from the previous layout), at Y=104.48, 116.6, 126.15 mm, all 180 degrees. Input resistors and pull-downs right, output resistors/PTCs/pull-downs left, VDD bypass capacitors local to each IC.
- The new driver signal routing is entirely F.Cu. Original F7 MCU input vias and their upstream routing and connector-side output routing are preserved. Compared with the basic F7 carrier, additional ignition-signal vias 16 -> 0, additional internal ignition-signal trace length 78.25 -> 0 mm. This does not mean the original ECU has no inner-layer signal traces.
- Common digital +5V backbone on In1.Cu, nominal 0.6 mm for the IC group, 0.4 mm supply feed from the existing +5V tap (128.052399,151.765001 mm). Central routing where clear, with short local branches and vias for ENA (pin 1), ENB (pin 8), VDD (pin 6) and the bulk capacitors. No connection to +5VA. Additional +5V vias 7 -> 13; additional top-side +5V traces 68.32 -> 30.89 mm, inner +5V 114.28 -> 95.48 mm. These local power vias are intentional, not signal-layer transitions.
- Local GND vias by each IC and bypass capacitor; original CAN2 reroute retained. Three existing GND stitching vias relocated (same UUIDs, net GND, same size and drill). No other existing track geometries or non-ignition footprint placements changed. Large front logo was already removed in revision 3.

## Verification
- PCB remains KiCad 8 file format (20240108) and schematic unchanged (20231120). Native KiCad 8 is not installed in the verification environment; geometry and electrical checks used KiCad 10.0.8. All tracks, 152 carrier footprint locations/orientations and pad geometry/nets agree with the routed board (original NPTH definitions preserved).
- Zone-filled DRC with original project and custom rules: 0 unconnected items, 0 errors; 252 warnings, identical categories/counts to previous revision (154 library, 54 silk-over-copper, 43 silk overlap, 1 mirrored text). No clearance rules relaxed; ignition outer clearance remains 0.4 mm. Existing warnings are not automatically waived for production.
- Curated JLC CPL still 492 unique designators; updated coordinates and angles of the 39 relocated parts, all other placements unchanged. U80–U82 KiCad angle 180 degrees, JLC CPL 90 degrees due to Hellen One SO8 +270-degree correction. BOM unchanged; CAN2, D415, EGT and connector fixes retained; DNP C123 excluded.

## Before vehicle-use release
- Verify complete merged Gerbers and assembly preview, in particular IC pin 1 and F7 module internals. Carrier DRC does not certify the merged assembly.
- Bench-test intended ignition modules, signal polarity, startup/reset/shutdown, supply transients and driver VDD margin, ground integrity, actual PTC response and resistance/power under fault. PTC protection is not a short-circuit guarantee. These are logic-level drivers, not coil primary drivers.

## KiCad 8 compatibility correction
- Native KiCad 8 rejected three moved ground vias that still contained later-format `capping`, `covering`, `plugging` and `filling` fields. Restored the original KiCad 8 via syntax and preserved their coordinates, nets, drill sizes and diameters. No other PCB fields, schematic, BOM or CPL changed. A separate read-only KiCad 8 CLI placement-export workflow now checks the carrier on subsequent PCB updates.

## Revision 5 — ground plane and shared 5 V improvements
- Following the layout review, the nine driver/decoupling ground pads connect directly to the continuous F.Cu GND pour through thermal reliefs. Removed the 14 dedicated new GND traces (14.40 mm) and 8 new ground vias. Existing GND stitching vias and original ground copper are preserved.
- Three 5 V vias (one per UCC27524ADR) are aligned at X=106.25 mm. The original source-feed via is retained. Removed 9 surplus local 5 V vias; no signal vias introduced. The In1.Cu backbone retains a localized 2 mm offset to clear the existing ground-stitching vias. Top connections use 0.35 mm traces and directly join pins 1, 6 and 8 and both decoupling capacitors for each driver.
- C80, C81 and C83 rotated with +5V pads facing the supply branch. C84 moved above U82, C82 and C85 adjusted for a compact paired layout. U80–U82, all other placements, signal copper, all six PTC fuses, MCU module, schematic and BOM unchanged. CPL updated for these six capacitors only.
- Compared with rev 4, removed 56 net copper objects (including 17 vias), replaced 49.06 mm of local In1.Cu supply routing with 24.28 mm; local top supply routing 30.89 -> 47.62 mm, an intentional tradeoff for one local 5 V via per driver. 
- Refilled zones and inspected nine ground-pad thermal connections. DRC with the original rule file: 0 errors, 0 unconnected items, same existing 252 warnings. All retained copper UUIDs, net assignments, and geometry were compared before/after; only six capacitor placements and intended +5V/GND routes changed. No new PCB syntax keyword paths relative to the native-KiCad-8-verified preceding version. Native compatibility and merged production files are checked by the separate workflows.
