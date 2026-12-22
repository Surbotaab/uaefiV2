# AdaptiveEFI High-End MCU144 A3 — firmware compatibility audit

**Status: engineering draft, not firmware-qualified. 2026-12-22.** Target: STM32F767ZI on Hellen One mega-mcu144 0.7, EpicEFI. The exact EpicEFI board-specific firmware package / INI / source and a compiled target are not available in this review. Public EpicEFI documentation and underlying Hellen/rusEFI material establish platform capabilities, but cannot establish that the proposed pin assignment is enabled in a particular binary. Do not flash an unrelated existing ECU target or release this hardware on that basis.

## Capability matrix

| A3 hardware | Firmware evidence | Status / required work |
|---|---|---|
| 12 sequential injectors, 12 ignition | EpicEFI platform advertises 12-cylinder sequential control | Platform capability; map all 24 outputs in a dedicated F767 target and test firing order, scheduling, dwell, injector timing, reset and safe enable. No target binary compiled. |
| 13 extra low-side outputs | EpicEFI generic outputs/PWM; Hellen GPIO mapping | Target pin choices, frequency and software vs hardware PWM depend on target. Shared timer periods must be compatible; do not assume 13 independent hardware PWM channels. PD12–15 share TIM4; PC6–9 can share TIM3/TIM8. Verify alternate-function selection. |
| 2 electronic throttles (2 PWM, 2 DIR, 2 DIS; TPS/PPS pairs) | Platform supports dual ETB | Exact two-channel target control and analog mux acquisition required. Independent hardware shutdown, stall and plausibility checks mandatory; do not enable motor supply until proved. |
| 2 knock | EpicEFI developer notes describe MCU144 ADC3 knock mapping | PF7/ADC3 and second PF6/ADC3 candidate. Confirm both ADC3 knock channels, sampling, bias, filtering, calibration and detection. |
| 2 VR, 2 Hall crank/cam, Hall1–5, flex, VSS | Platform supports crank/cam, flex, VSS and digital inputs | Trigger selects VR or Hall per shaft, not both by default. EXTI line clashes below. Hall4/5 should be slow-state inputs. Hall6/7 option replaces UART2. |
| 16 external non-ADC3 analog candidates + 1 internal MAP | Module ADC1/2 + mux; EpicEFI supports analog sensors | Verify the eight muxed inputs, sampling latency, pull-ups, raw limits, scaling and O2S1 population. 16 includes O2S1 conditional; no guarantee of 16 simultaneous independently sampled/configurable values. |
| 6 additional ADC3 analog candidates (RES1–3, SENS1–3) | Shared rusEFI mapping and public EpicEFI developer notes explicitly caution that general-purpose ADC3 acquisition is not supported | **Not supported as general-purpose analog inputs on present evidence.** Retain hardware access as reserve. Add firmware support coordinated with knock, or use external CAN ADC expansion supported by EpicEFI. No new CAN ADC circuitry implemented in A3. |
| 2 WBO 0.5 | Actual F0 WBO firmware mapping checked; EpicEFI supports CAN UEGO | Correct straps implemented for indices 0 and 1. Verify exact WBO firmware flashed, IDs 0x190 / 0x192, bank mapping, missing-data safety and heater behavior. |
| 2 CAN | Module onboard CAN1 + separate CAN2 | Platform supports CAN; confirm separate CAN peripheral configurations, both transceivers, termination and loss behavior. CAN2 alternative SPI2 is mutually exclusive. |
| SPI1 SD and accelerometer | Internal module connections; EpicEFI F4/F7 documentation supports SD persistence | Reserved internally. Verify board SD driver, accelerometer support and concurrent logging. PB3/SWO shared, no concurrent SWO. |
| SPI3 MAX31855 EGT1, expansion header | EpicEFI documentation states up to 8 EGT channels | One local MAX31855 implemented. Up to 7 additional EGTs require compatible external hardware/CAN or additional SPI CS and target driver configuration. Optional single CS2 via PD8; header alone does not create 8 EGT channels. |
| SPI2 optional | F767 AF hardware, not a confirmed EpicEFI SPI2 driver configuration | A3 J15 optional; remove R880–R883 to disconnect default CAN2/Hall4/5 route. Check module VCC pull-ups R103/R105 before fitting. |
| I2C2 | Module LPS22HBTR onboard I2C at 0x5C, 2.2k pull-ups | Default baro driver and external peripheral driver must be confirmed in target. No extra pull-ups. |
| UART2 | F767 PD5/PD6 AF available | Reserve diagnostic/service use; exact EpicEFI port use TBD. DNP Hall6/7 links are exclusive with UART2. |
| USB FS / SWD | EpicEFI firmware flash guidance, STM32 hardware | Device USB, CC Rd, ESD, reverse-current-blocking MCU feed implemented. Verify bootloader/DFU/console, USB-only power and ignition transitions. SWD only; SWO default unavailable with SPI1. |
| PG, BOOT, LED, VIGN, PWR_EN | Module and power-module schematics | Reserved for service/control; do not count as vehicle I/O. PG optional divider or SPI3 CS2, exclusive. Confirm PWR_EN logic and fail-state. |

## Hardware resource conflicts that must be respected

- EXTI has one GPIO source per line number. PB14 Hall4 conflicts with PE14 Hall3; PB15 Hall5 with PE15 flex; PB1 Hall crank with PE1 VR cam; PD6 optional Hall6 with PA6 Hall cam. Configure Hall4/5 as polled, slow-level inputs by default. If selecting Hall crank + VR cam in the same configuration, choose a valid timer/input capture routing or alternative trigger wiring; do not assume independent EXTI. Verify the actual EpicEFI trigger framework, including timer versus EXTI use. Physical digital access: nine default Hall/digital/frequency inputs + two VR; optional two additional Hall via UART2. This is not 11 independent fast interrupt inputs.
- Analog mux pairs: PC3 IAT/AT1; PC2 CLT/AT2; PA4 TPS1/2; PA3 PPS1/2; internal MCU mux select PF2. AUX2 uses PC4/PE9, AUX3 PA7/PE11 for shared conditioned channels. AUX4 PC5 may share PB2 (BOOT1) via R131. O2S1 PA0 routing depends on R143/R145 (CAN_WAKEUP versus analog); inspect assembled module. Do not treat these as separate additional GPIO.
- SPI1 is onboard and PB3 SWO shares clock via R106. SPI3 PA15/PC10–12 shared EGT; CS2 PD8 selectable instead of PG. SPI2 PB12–15 is alternate to CAN2 plus Hall4/5. UART8 PE0/PE1 is not available while used for VR.
- USBID PA10 reserved; module D102 is tied to VBUS. Main +5V to MCU +5V_MCU through U881 reverse blocking. Onboard VBUS diode can power VCC from USB with engine power absent. This prevents a direct reverse supply path into the ignition driver 5V rail, not all possible signal-path backfeed. Verify GPIO/switchable rails when USB-only. Module switched V5A/V33_EXT PTCs F100/F101 rated 350 mA nominal; derive derated current budget (including both WBO units, CAN, sensors and conditioning) and power/thermal limits before layout release.
- External fused +12 V WBO heater supplies are not drawn through the ECU 5V supply. ECU provides heater low-side control. Heaters and modules must be safety-tested.

## WBO source-level correction

The F0 module BOM uses STM32F042K6. The public wideband firmware board file `firmware/boards/f0_module/port.cpp` selects CAN index by three-state SEL combinations. A2's LOW/LOW combination actually selects index 2. A3 selects **M11 SEL1 LOW / SEL2 floating = index 0; M12 SEL1 floating / SEL2 HIGH = index 1**. Fit only the indicated jumper pads. Expected CAN IDs 0x190 and 0x192 according to rusEFI WBO protocol; confirm on bus with the actual binary before enabling closed loop or heater.

## Firmware release gate (no production until passed)

1. Obtain current EpicEFI F767/MCU144 target, matching INI and firmware ZIP, ideally board source/compiler access. Confirm supported 12-cylinder fuel/ignition algorithm, all 24 pins and actual allowable pin enumeration in INI. Create a specific target, not a generic unrelated flash image.
2. Audit each entry in `pin-allocation-full.csv`, timer channels, EXTI source choices, DMA, ADC1/2 mux and ADC3 knock; confirm pin-mux conflicts and power-enable/boot state. Verify 13 LS assignments; set required PWM frequencies independently only where hardware/firmware permits.
3. Compile and run engine simulator across intended RPM/load and start/cranking; capture all 12 injector and 12 ignition outputs, check correct order, duty/dwell timing, missed events, reset, brownout, watchdog and shutdown. Test unpowered inputs, IGN short-to-ground/PTC (agreed 12 V reverse fault not designed to survive), injector disable, ETB interlocks and sensor plausibility. Do not use on engine before bench validation.
4. Measure ADC channels, mux latency and crosstalk; test simultaneous knock + logging + CAN. Exercise both VR/Hall trigger options, flex and VSS; prove required frequency inputs can operate together. Test ADC3 expansion only after target support exists.
5. Verify CAN1/2, both independent WBO indices/banks and lost-message fail-state. Check SD read/write/logging with EGT acquisition, USB and I2C barometer. Confirm power/current/thermal budget, including USB-only, cranking, power loss and sensor supply fault. Verify whole design with ERC/DRC and fault tests.

## Evidence and limits

- EpicEFI public wiki (platform; not a compiled target): https://wiki.epicefi.com/
- Public EpicEFI documents, reviewed at repo commit `eef521992a1c917e6740c6e95f88e121a05fae81`:
  - https://github.com/epicEFI/epicefi_ai_docs/blob/main/2026-02-20_stm32-h753-custom-pcb-io-limits.md (GPIO/EXTI/ADC3 restrictions; H7 discussion is not proof of F767 target)
  - https://github.com/epicEFI/epicefi_ai_docs/blob/main/2025-11-19_knock-sensor-mega100-144.md
  - https://github.com/epicEFI/epicefi_ai_docs/blob/main/2025-11-23_wideband-o2-smoothing-and-egt-sensor-count.md
  - https://github.com/epicEFI/epicefi_ai_docs/blob/main/2026-02-27_f4f7-flash-burn-sd-card.md
  - https://github.com/epicEFI/epicefi_ai_docs/blob/main/2026-02-26_uaefi-io-expansion-hardware.md
- Actual module hardware: https://github.com/rusefi/hellen-one/blob/master/modules/mega-mcu144/0.7/mega-mcu144-schematic.pdf ; https://github.com/rusefi/hellen-one/blob/master/modules/power_12and5V/0.3/power_12and5V-schematic.pdf
- Shared platform mapping (MM176 not an exact MCU144 target): https://github.com/rusefi/rusefi/blob/master/firmware/config/boards/hellen_mm176_meta.h
- Actual WBO board source: https://github.com/mck1117/wideband/blob/master/firmware/boards/f0_module/port.cpp ; https://wiki.rusefi.com/WBO/
- MCU reference manual (EXTI, timers, pin multiplexing): https://www.st.com/resource/en/reference_manual/rm0410-stm32f76xxx-and-stm32f77xxx-advanced-armbased-32bit-mcus-stmicroelectronics.pdf
- LM66100: https://www.ti.com/lit/ds/symlink/lm66100.pdf

