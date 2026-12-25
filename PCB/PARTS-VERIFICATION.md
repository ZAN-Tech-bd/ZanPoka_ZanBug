# PARTS-VERIFICATION.md — what was read, and where

> Every number here was read in the datasheet page named beside it (PDFs in [datasheets](datasheets/), named by LCSC code).
> Symbols and footprints are built from this file. Prices and stock: 2026-12-25, for 5 robots, ৳123 = $1.
> **How it is bought:** `JLC free` = placed by JLCPCB, no loading fee · `JLC fee` = placed by JLCPCB, about $3.09 per order ·
> `LCSC` = same parcel as the PCBs, soldered by hand · `BD` = Bangladeshi shop, soldered by hand.

## Main parts

| Ref | Job | Part | Code | Bought | Price | Footprint (KiCad 9 unless noted) |
|---|---|---|---|---|---|---|
| U1 | Cell protection | HY2120-CB | C116509 | LCSC | $0.248 | SOT-23-6, HandSoldering version |
| Q3 | Protection switches | HJ8205 | C20069150 | JLC free | $0.037 | SOT-23-6 |
| Q1, Q6 | Reverse guard, 3.3 V switch | AO3401A | C15127 | JLC free | $0.079 | SOT-23 |
| Q2, Q4 | Middle-wire switch, motor lock | 2N7002 | C8545 | JLC free | $0.015 | SOT-23 |
| D5, D6 | Clamps on the cell wires | BAT54W | C7502705 | JLC free | $0.008 | SOD-123 |
| Q5 | Reads the charge light | MMBT3904 | C20526 | JLC free | $0.010 | SOT-23 |
| U2 | 2S charger, 5 V in | IP2326 | C2832094 | **JLC fee** | $0.51 | QFN-24 4×4, pad 2.5 mm |
| U3 | 4.1 V supply | TPS54331DR | C9865 | JLC free | $0.28 | SOIC-8 |
| U4 | 3.3 V supply | ME6211C33M5G-N | C82942 | BD ৳10 or LCSC $0.054 | | SOT-23-5, HandSoldering version |
| U5 | Speaker amplifier | NS4168 | C910588 | LCSC | $0.703 | SOIC-8, pad 2.41×3.3, own copy with a solder hole |
| U6 | Two motor drivers | HR8833MTER | C128666 | LCSC | $0.361 | eTSSOP-16, own footprint with a solder hole |
| U7 | Audio memory, 16 MB | W25Q128JVSIQ | C97521 | JLC free | $2.09 | SOIC-8 5.3 mm |
| U8 | Microcontroller | ESP32-S3-WROOM-1-N8R2 | C2913204 | BD ৳475 | | ESP32-S3-WROOM-1 |
| U9 | Microphone amplifier | LMV321IDBVR | C7972 | JLC free | $0.113 | SOT-23-5 |
| U10 | USB spark protection | SRV05-4A | C20615829 | JLC free | $0.048 | SOT-23-6 |
| L1 | Charger coil 2.2 µH | SMMS0630-2R2M | C128686 | BD ৳9.52 or LCSC $0.090 | | stock KiCad L_Changjiang_FXL0630 |
| L2 | Supply coil 10 µH | SMMS0630-100M | C128692 | LCSC | $0.089 | stock KiCad L_Changjiang_FXL0630 |
| J5 | USB-C | HRO TYPE-C-31-M-12 | C165948 | your stock, or BD ৳11 (TYPE-C-018, same holes) | | USB_C HRO M-12 |
| S1–S7 | Buttons | TS-1187A-B-A-B | C318884 | JLC free | $0.020 | XKB TS-1187A |
| SW1, SW2 | Slide switches | MSK12C02 | C22435661 | LCSC (20 pcs) or BD ৳11 | $0.028 | Shouhan MSK12C02 |
| MK1 | Microphone | electret capsule, 2 legs | TechShopBD | BD ৳20 | | 2 holes 2.54 mm |
| RT1 | Battery temperature | 100 kΩ bead, B3950 | BDTronics | BD ৳20 | | 2 holes 2.54 mm |
| J1–J4, J6 | Plugs | JST-XH 3, 6, 6, 2, 4 pins | any | BD about ৳6–10 | | JST XH vertical |

Resistors and small capacitors are all JLC free, 0603 unless noted; exact codes are in the parts list the schematic is built from.

## Cards

### U1 HY2120-CB — over-charge, over-discharge, over-current (DS V15)
- Pins (p.7): 1 OD, 2 OC, 3 CS, 4 VC, 5 VDD, 6 VSS.
- Limits (p.6): over-charge **4.28 ±0.025 V**, release 4.08; over-discharge **2.90 ±0.08 V**, release 3.00; over-current
  **200 ±30 mV**; charge over-current −210 mV. Type A: goes to sleep after over-discharge, wakes when a charger is plugged in.
- Absolute maximum VDD–VSS 10 V (p.8). Current 5–9 µA working, 0.1 µA asleep (p.9).
- Circuit (p.10): 330 Ω to VDD and to VC, 0.1 µF each to VSS, 2 kΩ to CS.
- **Trap (p.12):** a newly fitted pack may not switch on until a charger is plugged in once, or until the load is above
  about 450 kΩ (p.14). So: switch off before changing the pack.

### Q3 HJ8205 (DS rev 12)
- Pins (p.1): 1 S1, 2 D, 3 S2, 4 G2, 5 D, 6 G1. 20 V, ±12 V gate, 30 mΩ max at 4 V gate, 4.3 A.
- Trip current = 170…230 mV ÷ (2 × 30 mΩ) = **2.8 A at the very lowest**, about 4.5 A typical. Robot worst case 2.3 A.

### Q1, Q6 AO3401A (DS rev 3.1, p.1)
- Pins: 1 G, 2 S, 3 D. −30 V, ±12 V gate, 4 A, 60 mΩ max at −4.5 V. Loss at 2.3 A = 0.32 W.

### U2 IP2326 (DS V1.11, Chinese)
- Pins (p.2): 1 DM, 2 DP, 3 VSET, 4 NTC, 5 BAT_STAT, 6 LED, 7 TIME_SET, 8 VIN_UVSET, 9 VIN_OVSET, 10 CON_SEL, 11 ISET,
  12 EN, 13 VIN, 14 BST, 15–17 LX, 18 PGND, 19–20 VSYS, 21–22 VOUT, 23 VBATM, 24 VBAT_GND, pad GND.
- Supply 4.5–8.5 V working, 25 V absolute (p.3). Uses 0.7–1 µA from the battery with no USB (p.4).
- **Full voltage: 120 kΩ on VSET → 8.3 V (8.2–8.4)** (p.4). Left open it is 8.4 V (8.3–8.5), and 8.5 V is 4.25 V per cell,
  too close to the 4.255 V where U1 may cut off. Costs about 5 % of the charge.
- Charge current: ISET = 90000 ÷ 0.5 A = **180 kΩ** (p.10–11), ±10 %.
- Time limit: 120 kΩ → 12 h (p.12). Open CON_SEL → 2 cells (p.2).
- Slows down by itself when the USB voltage falls to 4.65 V (VIN_UVSET open, p.4, p.10).
- **EN must be tied high** (p.14: "high = work, ground = stop"); high is 1.4 V to VIN (p.5).
- LED pin drives the light from the pin to ground, 5 mA max (p.5, p.14): on = charging, off = full, blinking = fault (p.13).
- Temperature (p.13): 20 µA into 100 kΩ bead ∥ 82 kΩ. Our B3950 bead gives stop below 0 °C, half current above 46 °C,
  stop above 56 °C. **No bead fitted = no charging** (reads as too cold).
- Balancing (p.10): slows the fuller cell from 4.1 V until the other one also reaches 4.1 V. Resistor above 100 Ω, below
  40 mA: 120 Ω 1206 → 35 mA, 0.15 W.
- **DM and DP stay open.** Wired up, the chip asks the adapter for up to 7 V (p.9) and would clash with the ESP32's own USB.
- Pin 24 goes to board ground, not to the pack: the pack's minus can sit 8 V below board ground when U1 cuts off.
- Coil 2.2 µH (p.15). Our peak current is about 1.9 A; the chosen coil takes over 10 A.

### U3 TPS54331DR (SLVS839B)
- Pins (p.4): 1 BOOT, 2 VIN, 3 EN, 4 SS, 5 VSENSE, 6 COMP, 7 GND, 8 PH. 3.5–28 V in, 80 mΩ switch, 570 kHz.
- EN: 5 V absolute maximum (p.2), floats on, off below 1.25 V (p.3). **The slide switch shorts it to ground.** Off current 1–4 µA.
- Output = 0.8 × (1 + 10k/2.4k) = **4.13 V** (3.93–4.35 with the 0.772–0.828 V reference of p.3 and 1 % resistors).
- Coil 10 µH → 0.37 A ripple; allowed range 6.8–47 µH (p.12).
- Loop (p.13–14) for 3 × 22 µF (about 54 µF real): 33 kΩ + 1 nF, 47 pF → about 21 kHz, phase margin about 66°.
- Slow start 10 nF → 4 ms (p.8).

### U4 ME6211C33M5G-N (DS V14)
- Pins (p.4): 1 VIN, 2 VSS, 3 CE, 4 NC, 5 VOUT. VIN absolute maximum 6.5 V (p.5). Uses 40 µA, drops 0.1–0.28 V at 100 mA.
- Chosen over AMS1117 (5 mA idle, breaks PWR-10) and XC6206 (200 mA, too small).

### U5 NS4168 (DS V1.2, Chinese)
- Pins (p.2): 1 CTRL, 2 LRCLK, 3 BCLK, 4 SDATA, 5 VoN, 6 VDD, 7 GND, 8 VoP, pad GND. Supply 3–5.5 V.
- 2.5 W into 4 Ω at 5 V, 10 % distortion; 0.2 % at 1 W; 85 dB signal to noise (p.4). At our 4.13 V: about **1.7 W**.
- Digital "high" must be above 0.7 × supply (p.4). At 5 V that is 3.5 V, more than an ESP32 gives. **At 4.13 V it is 2.9 V, 3.04 V
  at worst**, inside the limit. This is why the supply is 4.1 V and not 5 V.
- CTRL (p.8): below 0.4 V = off (1 µA), above 1.5 V = on, right channel.
- Reduces its own volume when the sound would clip (p.8).
- Body 4.9 × 3.9 mm, ground pad 2.41 × 3.30 mm (p.10): same as KiCad's SOIC-8-1EP EP2.41x3.3.
- Supply capacitors: 1 µF close by, plus a large one; p.9 names 100 µF, we use 22 µF beside the 4.1 V supply's own 66 µF.

### U6 HR8833MTER (DS V1.2, Chinese)
- Pins (p.15): 1 nSLEEP, 2 AOUT1, 3 AISEN, 4 AOUT2, 5 BOUT2, 6 BISEN, 7 BOUT1, 8 nFAULT, 9 BIN1, 10 BIN2, 11 VCP, 12 VM,
  13 GND, 14 VINT, 15 AIN2, 16 AIN1, pad GND. 2.7–12 V.
- Capacitors (p.15): VM 10 µF, VINT 2.2 µF, VCP to VM 10 nF.
- Current limit = 0.2 V ÷ R (p.13), 0.16–0.24 V. Four 1 Ω in parallel = 0.25 Ω → **0.8 A** (0.64–0.96).
- nSLEEP has 500 kΩ to ground inside (p.10): motors stay off until the firmware asks.
- Body 5.0 × 4.4 mm, pad 3.0 × 2.3 mm, pitch 0.65 mm (p.18).

### U7 W25Q128JVSIQ
- 1 CS, 2 DO, 3 WP, 4 GND, 5 DI, 6 CLK, 7 HOLD, 8 VCC. 3.3 V. Same type as in D-012.
- Pins 3 and 7 are data pins on this version ("QE" fixed at 1, p.17): 10k to 3.3 V each, not a direct tie.

### U10 SRV05-4A
- 1, 3, 4, 6 protected lines, 2 ground, 5 common point of the upper diodes. The clamp sits between 5 and 2 (p.1), so 5 may stay open.

### U8 ESP32-S3-WROOM-1-N8R2
- 36 usable pins. Only the R8 and R16 versions lose pins 35–37 (footnote to the pin table).
- Level at reset: IO0 must be high; IO45 and IO46 low; IO3 free.

### U9 LMV321IDBVR
- Pins (p.3): 1 IN+, 2 GND, 3 IN−, 4 OUT, 5 VCC. 1 MHz, 170 µA, 2.7–5.5 V.
- Gain 1 MΩ ÷ (6.8 kΩ + 2.2 kΩ of R45) = 111, usable to about 7 kHz.

### L1, L2 SMMS0630 (p.2, p.11)
- Body 7.1 × 6.6 × 3.0 mm; pads 2.35 × 3.5 mm, 3.7 mm apart. 10 µH keeps 8 µH at 3.6 A.

### J5 USB-C
- TYPE-C-018 drawing (C2927038): shell holes 8.65 × 4.20 mm, pegs 5.78 mm apart. Same as the HRO M-12 footprint.

### SW1, SW2 MSK12C02
- Middle leg is the common one. Legs at −2.25, −0.75, +2.25 mm; pegs 3.0 mm apart.

## Not proven yet
- Any local shop's stock: read from web pages only.
- Sound quality of the capsule microphone through the ESP32's own input. Test on the first board.
- Which plug your motors have. J2 and J3 also take bare wires.
