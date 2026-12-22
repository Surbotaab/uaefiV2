# AdaptiveEFI High-End MCU144 — A2 schematic draft

**Not for manufacturing or vehicle use.** Standalone KiCad project in `highend_mcu144/`. The Adaptive862 R6 design at the repository root is unchanged. Open `highend_mcu144.kicad_pro`. All 17 schematic files are KiCad 8 format (20231120). They were exported and ERC-checked using KiCad CLI 10.0.8 without saving through that editor; native KiCad 8 opening is still to be tested.

## A2 - complete MCU144 terminal inventory

Goal: **make every module terminal available for a deliberate purpose**, not arbitrarily stop at the A1 channel count. The actual 0.7 symbol and footprint each have 122 unique matching terminals, not 144 available I/O. A2's netlist is checked: every one of those 122 terminals is connected to at least one other pin. This is schematic connectivity, NOT a claim of 122 simultaneous vehicle I/O or firmware readiness.

- All 32 dedicated sensor-side input terminals assigned: 7 base digital/frequency, 2 knock (second uses SENS4), 1 internal MAP, 22 external analog (= 16 non-ADC3 and 6 general-purpose ADC3 candidates).
- New J5 34-way connector brings out all nine previously unconnected analog inputs (AUX4, O2S1/2, RES1-3, SENS1-3), 4 candidate additional conditioned digital channels, +5VP and returns. Pins 23-34 currently unused. All 6 extra ADC3 signals need general-purpose ADC3 acquisition in the firmware; shared rusEFI mapping explicitly notes missing general ADC3 support. Verify actual module 0.7 analog mux mapping against firmware, including AUX3/AUX4 symbol vs shared MM176 definitions. Verify terminal signal range, pull-ups and input protection before connecting vehicle sensors.
- All 44 named IGN/INJ/PWM/OUT_IO/IO terminals allocated: 12 ignition, 12 injector, 13 additional low-side, 6 dual-ETB control signals, 1 internal PG_5VP input candidate (DNP link + service header). New LS13 E36/PF15 via one half of VNLD5090TR-E, unused half held low. J4 pin 12 repurposed from ground to LS13; review aggregate current and return paths.
- Two additional digital input circuits HALL4/5 on E2/PB14 and E3/PB15 (SPI2 MISO/MOSI; CAN2 uses its other two pins). Two optional HALL6/7 on UART2 RX/TX, R871/R872 DNP; **cannot operate simultaneously with UART2**. 3.3 V automotive SN74LVC2G17-Q1 buffers, candidate 4.7k pulse-rated series resistor, 4.3 V Zener and negative Schottky clamp, 100 pF filter, 100k pulldown, 10k pullup via reverse-current blocking Schottky. The conditioning is a candidate circuit, not a validated vehicle input: verify thresholds over temperature, current under wiring faults/transients, pulse resistor and diode energy ratings, source/loading/frequency, ESD and power-off behavior before use.
- Default direct digital/frequency inputs = 9 (5 user Hall, Hall crank/cam, flex, VSS), plus 2 VR; optional arrangement 11 digital by repurposing UART2. No frequency/timer performance guarantee until target and bench test.
- USB-C device connector J7, 5.1k CC1/CC2 pull-downs, shared D+/D-, VBUS to module terminal only. Reused original uaEFI footprint C319148; verify VBUS behavior, shield return, USB signal integrity and ESD.
- J6 optional internal 3.3V service header (UART2, I2C, SPI3, SWD, reset, boot, reference, USBID, PG). I2C shared with onboard barometer, SPI3 with EGT. J8/J9 optional individual WBO programming, J10 optional internal status LED header. These raw logic headers are **not** vehicle harness connectors and are DNP by default.
- Four 34-way SUPERSEAL plus one 23-way AMPSEAL = 159 external automotive contact positions (not all used). Provisional pinout; verify housing keys, power contact current, harness return, connector count and enclosure.
- Full 122-terminal table: `pin-allocation-full.csv`, derived from KiCad netlist with per-terminal direct connection and validation status. `pin-allocation.csv` retains high-level channels. Some GPIO fields deliberately left blank where unverified.
- Shared mapping source: https://github.com/rusefi/rusefi/blob/master/firmware/config/boards/hellen_mm176_meta.h ; MCU144 actual module pin names determine hardware; MM176-only pins are not assumed present. Schmitt datasheet: https://www.ti.com/lit/ds/symlink/sn74lvc2g17-q1.pdf .

## Implemented A0/A1 (A2 expands them)

- Hellen One mega-mcu144 rev 0.7 (STM32F767ZI); hierarchical blocks follow the original uaEFI drawing style.
- 12 smart-coil/ignition logic outputs, 6 TC4427AVOA713 (C624944), with original 1 kΩ inputs, 100 kΩ pull-downs, 10 Ω series output resistors, PTCs, 1 kΩ output pull-downs and local decoupling. NC on pins 1/8. Preserve the agreed output fault assumptions; characterize ground-short protection.
- 12 injector low-side outputs, 6 dual VNLD5090TR-E (C222209), plus 13 additional low-side outputs on 7 more VNLD5090TR-E. Six additional LS channels allocated to module PWM pins; six to general GPIO. Thirteen optional DNP freewheel diodes to a dedicated externally fused actuator +12 V rail: verify load/diode sizing and PWM strategy before population.
- Dual TLE9201SG electronic throttle bridges, each with a separate externally fused motor supply, three control signals and existing DIS pull-up. Verify independent hardware safety cutoff, stall current, thermal and firmware fail-safe behavior.
- Two WBO 0.5 modules on CAN1; proposed select straps 00 / 01. **Both LSU 4.9 heaters receive H+ from an external fused relay supply (sensor pin 4); ECU controls H- (sensor pin 3) via J2 pins 17/22.** The WBO module symbol's E5 text is LSU_H+ but the module is a low-side heater regulator. Verify harness/sensor variant. Module logic remains powered via the switched +5VA rail as on 862; verify load budget before release.
- Two MAX9924 differential VR conditioning modules (crank/cam), Hall crank/cam, three auxiliary Hall inputs, flex and VSS. Two knock preamps: PF7/ADC3 and candidate PF6/ADC3, verify exact dual-channel firmware support and reference/bias.
- Two TPS, two PPS, IAT, CLT, two auxiliary temperature inputs, external MAP1/3 and additional analog inputs. Original onboard 4 bar MAP and MAX31855 EGT circuits, CAN1/2. Remaining MCU analog mux, sensor input protection/conditioning and diagnostic interfaces must be confirmed, not every labeled input is independently usable.
- Connector pinout proposal: J1/J2/J3/J5 each 34-way TE SUPERSEAL 1.0, J4 23-way TE AMPSEAL 776087-1 for power/ETB, 159 positions total. Mechanical envelope and keying remain open; power/current/contact derating and grouping subject to review. This is not a final harness pinout.

## Validation and remaining work

KiCad netlist export succeeded. Verified the MCU-to-driver and driver-to-connector connectivity of all 12 IGN, 12 INJ, 13 LS and two ETB blocks, and WBO CAN1/heater nets, VR, knock, MAP and EGT. ERC reports 5 power-pin-not-driven errors (+5V, GND, +5VA, +3.3VA, +3.3V; passive module source pins and unfinished power entry) and 4 isolated-pin-label warnings (unused WBO select pull-up/down terminals). No ERC severities waived. Do not interpret as an electrically released design. No PCB, DRC, compiled firmware or production workflow/exports yet.

Next:
1. Check EpicEFI target for 12-cylinder scheduling, GPIO/timer alternate functions, ADC mux/ADC3 acquisition, WBO addressing, CAN, and safe boot/reset/brownout states. The pin allocation is a hardware proposal, not a firmware guarantee.
2. Complete protected main/ignition power entry (reverse polarity, load dump, current limits and power supervision), regulator budgets including both WBO modules and sensors, CAN termination, ground/return paths, ETB shutdown, USB/debug and new candidate digital interfaces. Verify sensor conditioning. Confirm PG_5VP connection. Confirm EGT compensation and thermocouple connector.
3. Finalize contact current allocation, harness and connector keying/enclosure. Select assembly part numbers and establish stackup and current/thermal budgets.
4. Then place and orient footprints for short direct surface signal traces, intentional inner-layer supply distribution, uninterrupted return planes and local decoupling. Keep ignition PTCs. Separate heat sources from WBO analog/EGT sections.
5. Native KiCad 8 opening, ERC/DRC, firmware bench, fault and thermal tests prior to production.

## Sources

Baseline Adaptive862 F7 IGN test commit `a12a6a5a2380feaf3ad0ea9cf507041c0a9c382a`.
- https://github.com/rusefi/hellen-one/tree/master/modules/mega-mcu144/0.7
- https://github.com/andreika-git/hellen-one/tree/master/modules/wbo/0.5
- https://github.com/andreika-git/hellen-one/tree/master/modules/power_12and5V/0.3
- https://wiki.rusefi.com/WBO/
- https://github.com/rusefi/rusefi/blob/master/firmware/config/boards/hellen_mm176_meta.h (common pin mapping for signals actually present on MCU144)
- https://www.st.com/resource/en/datasheet/vnld5090-e.pdf
- https://www.te.com/en/product-2-6447232-3.html
- https://www.te.com/en/product-776087-1.html

Original module symbols/footprints are copied for editing only; production data and upstream licensing remain with Hellen One. Existing 34-way footprint from rusefi/kicad6-libraries at `43430c093a4e6fc62be78df0cb0da276e60de42d`; 23-way footprint from KiCad footprints. Component availability not rechecked.
