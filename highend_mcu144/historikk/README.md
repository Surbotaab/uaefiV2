# AdaptiveEFI High-End MCU144 — A3 schematic draft

**Not for manufacturing or vehicle use.** Standalone KiCad project in `highend_mcu144/`; Adaptive862 R6 at repository root is unchanged. Open `highend_mcu144.kicad_pro`. All 19 schematic sheets use KiCad 8 schema version 20231120, including new symbols and older-format custom footprints. CLI 10.0.8 was used for parsing, netlist, ERC and PDF export without saving the design in that editor. Native KiCad 8 opening still to be tested.

## A3 — interfaces and firmware audit

- All 122 physical MCU144 0.7 terminals deliberately allocated; netlist verifies every one connects to at least one other pin. Do not equate this with 122 independent I/O.
- New USB / MCU power sheet: USB-C device, 5.1k CC resistors, TI ESD parts, VBUS isolation test link, LM66100 reverse-current blocker between main +5V and +5V_MCU. Module VBUS diode can power the MCU from USB. This prevents direct supply backfeed; qualify indirect signal paths and USB-only behavior.
- New SPI/I2C/UART/SWD sheet: SPI3 EGT1 and optional expansion CS2 (PD8); I2C2 with onboard barometer; UART2 (alternative Hall6/7); Cortex SWD header; optional SPI2, exclusive with CAN2/Hall4/5. SPI1 internal SD/accelerometer; SWO shares SPI1 SCK so is not enabled by default. All service headers DNP, raw 3.3V logic, not vehicle connectors.
- PG optional DNP voltage divider to PD8; mutually exclusive with SPI3 CS2. Do not fit both. USBID reserved.
- **Corrected actual WBO firmware strap addressing:** LOW/floating and floating/HIGH give index 0/1, not LOW/LOW. Expected separate CAN IDs 0x190 and 0x192.
- 22 external analog hardware candidates: 16 non-ADC3 (includes conditional O2S1 and four mux pairs), six ADC3 general-purpose reserve pins. Current public firmware evidence does NOT support six extra general ADC3 inputs. CAN ADC expansion is a potential alternative, not integrated in A3.
- 9 default digital/frequency physical inputs plus 2 VR and 2 optional Hall. Some are alternative triggers or slow inputs; EXTI conflicts prohibit treating every input as simultaneous independent fast capture.
- `pin-allocation-full.csv` records all 122 actual module terminals, nets, GPIO where verified, connector/alternate use and status. `pin-allocation.csv` is functional overview. `firmware-compatibility.md` records source-based audit, resource conflicts, and exact target validation gates. No exact EpicEFI F767 target/INI or binary compiled yet. Platform support is not board qualification.

## Implemented A0/A1 (A2 expands them)

- Hellen One mega-mcu144 rev 0.7 (STM32F767ZI); hierarchical blocks follow the original uaEFI drawing style.
- 12 smart-coil/ignition logic outputs, 6 TC4427AVOA713 (C624944), with original 1 kΩ inputs, 100 kΩ pull-downs, 10 Ω series output resistors, PTCs, 1 kΩ output pull-downs and local decoupling. NC on pins 1/8. Preserve the agreed output fault assumptions; characterize ground-short protection.
- 12 injector low-side outputs, 6 dual VNLD5090TR-E (C222209), plus 13 additional low-side outputs on 7 more VNLD5090TR-E. Six additional LS channels allocated to module PWM pins; six to general GPIO. Thirteen optional DNP freewheel diodes to a dedicated externally fused actuator +12 V rail: verify load/diode sizing and PWM strategy before population.
- Dual TLE9201SG electronic throttle bridges, each with a separate externally fused motor supply, three control signals and existing DIS pull-up. Verify independent hardware safety cutoff, stall current, thermal and firmware fail-safe behavior.
- Two WBO 0.5 modules on CAN1; A3 corrected select straps LOW/floating and floating/HIGH (indices 0 and 1). **Both LSU 4.9 heaters receive H+ from an external fused relay supply (sensor pin 4); ECU controls H- (sensor pin 3) via J2 pins 17/22.** The WBO module symbol's E5 text is LSU_H+ but the module is a low-side heater regulator. Verify harness/sensor variant. Module logic remains powered via the switched +5VA rail as on 862; verify load budget before release.
- Two MAX9924 differential VR conditioning modules (crank/cam), Hall crank/cam, three auxiliary Hall inputs, flex and VSS. Two knock preamps: PF7/ADC3 and candidate PF6/ADC3, verify exact dual-channel firmware support and reference/bias.
- Two TPS, two PPS, IAT, CLT, two auxiliary temperature inputs, external MAP1/3 and additional analog inputs. Original onboard 4 bar MAP and MAX31855 EGT circuits, CAN1/2. Remaining MCU analog mux, sensor input protection/conditioning and diagnostic interfaces must be confirmed, not every labeled input is independently usable.
- Connector pinout proposal: J1/J2/J3/J5 each 34-way TE SUPERSEAL 1.0, J4 23-way TE AMPSEAL 776087-1 for power/ETB, 159 positions total. Mechanical envelope and keying remain open; power/current/contact derating and grouping subject to review. This is not a final harness pinout.

## Validation and remaining work

KiCad netlist export succeeds; ERC gives **5 power-pin-not-driven errors, 0 warnings** (passive module supply pins / unfinished power entry: +5V, GND, +5VA, +3.3VA, +3.3V). No new ERC severities waived; original project ignores global-label-single-use, four-way junction, SPICE model, footprint filter checks. A3 fixes the four A2 WBO isolation warnings. No PCB, DRC, production output or firmware compile yet. Existing power/injector/ignition circuits need bench validation.

Before placement, resolve exact EpicEFI target, ADC3 strategy, timer/EXTI and mux conflicts, and finish power entry, supply/return current budget, fault handling, ETB shutdown, USB power and connector current/housing design. Then prioritize logical placement/orientation, short surface traces, intentional inner-layer power distribution, solid return planes, local decoupling, and separation of heat sources from WBO/EGT. Keep ignition PTCs. Native KiCad 8, ERC/DRC, bench, fault and thermal qualification before manufacturing.

## Source and history
Base Adaptive862 F7 IGN test commit `a12a6a5a2380feaf3ad0ea9cf507041c0a9c382a`; A2 `855c377860a95579c481120ea9051c8affc33ce3`. See firmware audit for primary source links. Original module symbols/footprints retained with upstream licensing; 34-way footprint from rusefi/kicad6-libraries at `43430c093a4e6fc62be78df0cb0da276e60de42d`; 23-way and ESD footprint geometry from KiCad footprints. Component availability not rechecked.
