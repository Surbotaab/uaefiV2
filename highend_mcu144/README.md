# AdaptiveEFI High-End MCU144 — A0 schematic draft

**Not for manufacturing or vehicle use.** Independent KiCad project in `highend_mcu144/` on the high-end branch. The Adaptive862 R6 production files at the repository root have not been changed.

Open `highend_mcu144.kicad_pro`. The project uses KiCad 8 schematic format (20231120) and copies the channel-circuit drawing style and original circuit values from the Adaptive862 F7 IGN test branch at commit `a12a6a5a2380feaf3ad0ea9cf507041c0a9c382a`. Exported and ERC-checked with KiCad CLI 10.0.8 without saving through that editor; native KiCad 8 opening has not been tested here.

## Implemented in A0

* Real Hellen One mega-mcu144 rev 0.7 symbol and footprint (STM32F767ZI, LQFP144).
* Two IGN6-derived sheets: six TC4427AVOA713 dual noninverting 5 V drivers (LCSC C624944); twelve 1 kΩ input series resistors, 100 kΩ input pulldowns, 10 Ω output series resistors, 50 mA PTCs and 1 kΩ output pulldowns. Per-chip 100 nF and 10 µF decoupling. Pins 1/8 NC.
* Two INJ6-derived sheets: six dual VNLD5090TR-E (LCSC C222209), twelve separate outputs and input pulldowns. Updated the actual symbol and value, not just BOM override.
* Two real WBO 0.5 symbols, shared CAN1 and separate LSU signals; proposed select straps 00 / 01. Actual firmware index/polarity and power budget have to be confirmed before release.
* CAN2 module and initial 12/5 V power-module interconnections; source supply input protection is intentionally incomplete.
* Three actual 34-position TE SUPERSEAL 1.0 headers (2-6447232-3), 102 pins. **Provisional** pinout grouped by injector/power, ignition/WBO/CAN, sensor. No fixed enclosure or connector orientation chosen.

## Validation (A0)

KiCad netlist export succeeded. All 12 IGN, 12 INJ, 12 output connector pins per group and WBO CAN connections were checked. ERC with a fresh project configuration and installed default libraries: 2 power-pin-not-driven errors (+5 V and GND, because source module pins are passive and power-entry design is incomplete), 123 isolated-pin-label warnings (reserved and pending signals); do not waive them. A fresh project file is used rather than importing machine-specific paths or ERC severity overrides from the 862 project. No DRC, PCB, compiled firmware or manufacturing exports exist yet.

## Next engineering steps

1. Verify EpicEFI board target, GPIO alternate functions, full 12-cylinder scheduling, boot/reset safety, WBO module select addressing and exact ADC mux/ADC3 support. The MCU144 symbol exposes alternate inputs sharing channels; do not count all 24 analog-labelled terminals as independently usable without this check.
2. Complete power entry and protection, 5 V regulator plus dual-WBO load budget, CAN termination / grounding, VR and Hall conditioning, knock and dual ETB, flex etc. Finalize available low-side output channels and diagnostic requirements. No raw GPIO is connected to the pending external LS/ETB pins.
3. Complete pinout once the total I/O and contact current budget is known; increase connector count if needed. Select keyed connector variants and verify exact assembly part numbers. LSU heater supply/return and sensor pinout require verification.
4. Only then place components and route. Keep ignition driver logic and output blocks on the same outer layer as practicable; 5 V distribution on an inner layer, short local branches and local decoupling/GND returns. Preserve PTCs; characterize ground-short behaviour and agreed fault modes. Optimize routing by placement and orientation, not by via count alone.
5. Validate in native KiCad 8, ERC/DRC, firmware bench and fault tests before a dedicated manufacturing workflow / BOM / CPL.

## Sources

- https://github.com/rusefi/hellen-one/tree/master/modules/mega-mcu144/0.7
- https://github.com/andreika-git/hellen-one/tree/master/modules/wbo/0.5
- https://github.com/andreika-git/hellen-one/tree/master/modules/power_12and5V/0.3
- https://github.com/rusefi/rusefi/blob/master/firmware/config/boards/hellen_mm176_meta.h (shared mappings; only the signals that actually appear on the MCU144 module are used)
- https://www.st.com/resource/en/datasheet/vnld5090-e.pdf
- https://www.te.com/en/product-2-6447232-3.html

Module symbol/footprint copies are provided for editing only; original module production data and upstream licensing remain with Hellen One. Existing local connector footprint is taken from rusefi/kicad6-libraries at `43430c093a4e6fc62be78df0cb0da276e60de42d`. 
