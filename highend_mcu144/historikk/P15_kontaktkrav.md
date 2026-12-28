# P15 connector requirements — 2026-12-28

Status: design decision / candidate review. P14 CAD, netlist and purchasing BOM remain unchanged.

Owner requirements:
- No Molex connectors on the Premium ECU.
- All external ECU connectors vertical.
- Prefer a sealed, direct-PCB-mount USB-C receptacle fastened to the enclosure, eliminating the internal USB cable. Maintain one USB device port.
- Maintain the optional internal 12 V / dual CAN display connection (J18) with a non-Molex equivalent.

## J7 — USB

P14 has one J7 USB-C device connector (XKB U262-161N-4BVC11, C319148), right-angle SMT. No separate cable header.

Candidate A: GT Contact GT61C300-10(S), stainless steel 316, silicone O-ring, front nut, straight DIP PCB termination, IP68 specified, -40 to +85 °C. Manufacturer drawing rev. 02: D-shaped Ø16.0 mm panel opening, 14.9 mm flat dimension, panel thickness 0.8–6.0 mm, 5/8-27 UNS thread, 24 through-hole contacts 1.27 mm pitch. Confirm actual stack, pinout, supply, enclosure load path, cap and normal USB-C plug accessibility.
- https://www.gtcontact.com/ec99/rwd1685/item.asp?pid=gt61c300-10(s)
- https://ftp.rwd1685.hiwinner.tw/pdf/GT61C300-10_S_02.pdf

Candidate B: Amphenol MUSBRM5C1M0, vertical through-hole with metric flange mounting, IP67, -40 to +105 °C. Alternative flange fastening, not a circular jam nut. Standard USB-C plug compatibility, gasket, cap and mechanical drawing to be checked.
- https://www.amphenol-cs.com/product/musbrm5c1m0.html

Keep one USB 2.0 electrical interface; retain separate CC1/CC2 Rd resistors, VBUS reverse isolation, ESD protection, and differential routing with continuous ground reference. Verify USB-C plug orientation, C-to-C and A-to-C operation and USB power sequencing. An optional cable-header variant can be considered only with mutually exclusive assembly and appropriate CC handling; no parallel USB ports.

## J18 — display connector

Replace optional Molex Micro-Fit 43045-0612 with a non-Molex locking vertical connector. TE Micro MATE-N-LOK 3-794630-6 (2x3, 3 mm pitch) plus 794617-6 crimp receptacle housing is an internal, unsealed candidate. Verify terminal choice, derated current, footprint/retention and mating orientation. Do not assume pad compatibility, map by net. Preserve fused display 12 V, GND, CAN1H/L and CAN2H/L. No extra CAN termination. External 5 V converter for 7-inch display remains required.
- https://www.te.com/en/product-3-794630-6.html
- https://www.te.com/en/product-794617-6.html

J4 P14 uses TE 776231-1 (35-position vertical AMPSEAL); 776163-1 is right-angle. Retain vertical orientation.

No fabrication release authorized by this note.
