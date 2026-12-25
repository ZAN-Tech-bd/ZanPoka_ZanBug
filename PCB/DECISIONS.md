# Zan BeeBOT — Decision log

Format: decision · why · rejected · source. "(user)" = you decided. "(Claude)" = my call, open to change.
Requirements: [REQUIREMENTS.md](REQUIREMENTS.md)

## D-001 · Better than Bee-Bot at the lowest cost (user, 2026-12-25)
- **Order of work (user):** features, then component types, then exact models, then PCB.

## D-002 · Motors = N20 12 V 140 RPM with encoder (user, 2026-12-25)
- **Why:** already bought.
- **Checked on paper:** 15 cm in about 1.0–1.4 s on 2S with 43 mm wheels; about 0.1 mm of travel per count; about 10× the
  torque a 0.5 kg robot needs.
- **Cost:** ৳750 each, so ৳1,500 per robot, nearly half the parts cost.
- **Rejected:** geared stepper (Claude's earlier suggestion; slower, and these motors are in hand), plain DC motor on a
  timer (drifts), DC motor with a slotted disc (about 5 mm per count).
- **Not proven:** gearbox slack, stall current and pulse count. See the bench test in REQUIREMENTS section 3.
- **Source:** RoboticsBD listing RBD-2529, read 2026-12-25.

## D-003 · 2S pack, separate from the PCB, on one 3-pin JST-XH (user, 2026-12-25)
- **Claude's reading, please confirm:** the same plug powers the robot, charges and balances, and the charger is on the PCB.
- **Why it fits:** 12 V motors run well on 2S. JST rates XH at 3 A with 22 AWG wire; the limit here is 2.5 A.
- **Pack type (Claude):** pre-wired 2 × 18650, from about ৳270, against ৳1,550 for a 1000 mAh 2S LiPo. Both fit the plug.
- **Watch:** hobby LiPo packs also have a main lead that stays live and must be insulated.
- **Source:** JST XH datasheet; RoboticsBD prices, 2026-12-25.

## D-004 · Audio lives in 16 MB of built-in memory; no SD card (user, 2026-12-25)
- **Why:** updated over Wi-Fi the same way, about ৳250–600 cheaper per robot, nothing to come loose.
- **Limit accepted:** about 19–38 minutes of audio, shared with voice recordings.
- **Rejected:** SD card; built-in memory plus an empty SD socket.

## D-005 · No separate audio decoder chip (Claude, 2026-12-25)
- **Why:** Wi-Fi updates already need a microcontroller that can decode MP3 in firmware.

## D-006 · Updates over Wi-Fi (user); started by an adult, signed, with USB-C rescue (Claude, 2026-12-25)
- **Why:** the radio stays off in normal use, nobody else can load software, and a failed update can be repaired.

## D-007 · Microphone on the first PCB; recordings stay on the robot (user: optional; Claude: details, 2026-12-25)
- **Why:** it is a child's voice. If cost must drop, this block goes first (about ৳244).

## D-008 · No Bluetooth or phone app (Claude, 2026-12-25)
- **Why:** an app has to be built and maintained. A phone browser covers updates.

## D-009 · No driving while charging (Claude, 2026-12-25)
- **Why:** safer for children, and it avoids a more expensive charger. Bee-Bot's guide also says to switch off to charge.

## D-010 · Fixes after an independent read of the requirements (Claude, 2026-12-25)
- **Body:** inside a 140 mm circle. The first draft's 120 mm square would sweep 170 mm when turning, outside the 15 cm cell.
- **Audio updates:** clip by clip with 1 MB kept free. A second full copy of the audio does not fit in 16 MB.
- **Charging:** stays at 0.5 A, but the charger must back off by itself, because it needs about 0.93 A from a 1 A adapter.
- **Speaker:** 4 Ω. An 8 Ω one gives half the power from the same supply.
- **Recording:** a 2 s hold adds no move; a normal press plays the recording and still adds its move.
- **Battery warnings:** measured with the motors stopped, so voltage sag does not trigger them early.
- **Pins:** about 30 signals, up from 26.
- **Program:** erased when switched off, kept through sleep.

## D-011 · Phone app over Bluetooth (user, 2026-12-25)
- **Replaces:** D-008, and the Wi-Fi and phone-browser part of D-006.
- **Does:** scan a mat's QR code, send its audio, add new audio, update firmware, show charging and position with animation.
- **Limit:** position is counted from wheel turns, so lifting the robot makes it wrong until it is put back on the start cell.

## D-012 · A 16 MB flash chip for audio beside the module (user: extra cheap memory; Claude: which, 2026-12-25)
- **Replaces:** the size limit in D-004. Still no SD card.
- **Part:** W25Q128JVSIQ, C97521, Basic, $2.08 at 5, no loading fee, 74,458 in stock.
- **Rejected:** 128 MB chips ($7–8.60 plus loading fee); SD card (Bluetooth is too slow to fill it, and contacts can fail).

## D-013 · No loading fees where avoidable (user, 2026-12-25)
- **Rule:** JLCPCB Economic only, Basic and Preferred first, then Bangladeshi shops and hand-soldering.
- **Why:** each Extended part type costs about $3.09 per order, about ৳76 per robot at 5 robots.
- **Checked:** the whole fee-free list, 351 Basic and 1,235 Preferred parts. See [SOURCING.md](SOURCING.md).

## D-014 · PCB target 80 × 60 mm (user, 2026-12-25)
- The user left the final size to Claude.

## D-015 · App made with Expo (React Native) and TypeScript (Claude, 2026-12-25)
- **Why:** the Guardian app already builds this way on this PC. The Flutter install on D: is missing about 11,000 files; left untouched.

## D-016 · Drawn in KiCad 9 (Claude, 2026-12-25)
- **Why:** it is installed, its files are plain text that scripts can check, and the Tribot board's method can be reused.
- **Rejected:** EasyEDA Pro (needs the editor open and a person clicking at several steps).

## D-017 · Three ways of buying, one paid JLCPCB line (rule: user; split: Claude, 2026-12-25)
- **1. JLCPCB places** every fee-free part, plus one paid part: the charger chip IP2326. It has a hidden pad and 0.5 mm legs,
  so it cannot be soldered well with an iron. Its fee is about $3.09 per order, ৳76 per robot at 5 robots.
- **2. One LCSC parcel shipped with the PCBs:** motor driver, amplifier, protection chip, coils, plugs, slide switches.
- **3. Bangladeshi shops:** the module (৳475), 3.3 V regulator, microphone, temperature bead, speaker, battery.
- **Rejected:** paying the fee for each of 6–7 parts, about ৳460–530 per robot more.

## D-018 · Charger = IP2326, set to 0.5 A and 8.3 V (Claude, 2026-12-25)
- **Why:** charges two cells from 5 V USB, balances them, and slows down by itself on a weak adapter, all in one chip.
- **8.3 V, not 8.4 V:** at 8.4 V its tolerance reaches 4.25 V per cell, where the protection chip may already cut off.
  Costs about 5 % of the charge and makes the cells last longer.
- **Rejected:** ready-made 2S boards (balancing not confirmed, no charge signal for the app); 1-cell chargers.

## D-019 · Pack protection = HY2120-CB + HJ8205, reverse guard, switched middle wire (Claude, 2026-12-25)
- **Why:** PWR-2 and PWR-5 must hold even with a bare pack.
- **Middle-wire switch:** without it, a cut-off pack would keep draining its upper cell through the charger.
- **One transistor pair, not two:** it cannot trip below 2.8 A cold (about 2.4 A hot), above the robot's worst case of 2.3 A.
  Two pairs would only trip at 5.6 A or more, too late for a 3 A plug.
- **Cost of this choice:** a newly fitted pack may need USB plugged in once to wake it (datasheet p.12).
- **Rejected:** 2S protection board (৳125, wider and loose); resettable fuse (every load already limits its own current).

## D-020 · Two supplies: 4.4 V, now 4.1 V, see D-027 (TPS54331) and 3.3 V (ME6211); the power switch only turns off the 4.4 V one (Claude, 2026-12-25)
- **Why 4.4 V:** at 5 V the amplifier needs a 3.5 V signal, more than the microcontroller gives.
- **USB can also feed the 3.3 V supply,** so charging shows on the eyes with the switch off or the pack empty (PWR-8).
- **The small slide switch carries almost no current,** so a ৳11 part is enough.
- **Rejected:** AMS1117 (5 mA idle), XC6206 (200 mA), one supply for both (no display while switched off).

## D-021 · Motor driver = HR8833, locked off while USB is plugged in (Claude, 2026-12-25)
- **Why:** both motors in one chip, 2.7–12 V, its own current limit (0.8 A), $0.36. The lock is one transistor on the USB
  power line, so PWR-7 holds even if the firmware crashes.
- **Rejected:** DRV8833 (same job, dearer); eight separate transistors (no current limit); L298N-type (loses 2–3 V).

## D-022 · Amplifier = NS4168, digital input, about 1.7 W (D-027) (Claude, 2026-12-25)
- **Why:** takes sound digitally, so motor noise cannot get into it. $0.70 against ৳380 for a MAX98357A module.
- **Rejected:** PAM8403 (its maker marks it "not recommended for new design", and it needs an analog input).

## D-023 · Microphone = electret capsule + LMV321 (Claude, 2026-12-25)
- **Why:** about ৳35 in all, against ৳244 for a digital module; digital microphone chips are out of stock at JLCPCB.
- **Risk:** the module's own analog input is noisier. Good enough for a short voice clip, to be judged on the first board.

## D-024 · Module = ESP32-S3-WROOM-1-N8R2; all 36 pins used (Claude, 2026-12-25)
- **Why:** ৳475 locally, 8 MB of its own memory, Bluetooth, native USB. Versions with 8 or 16 MB of extra RAM lose 3 pins.
- **Watch:** no spare pin is left. The two serial pins on test pads are the only reserve.

## D-025 · Chips and buttons on top, plugs underneath, USB and both switches on the rear edge (Claude, 2026-12-25)
- **Why:** JLCPCB Economic places one side only. Plugs underneath point at the battery and motors and keep the top flat.
- **Changes:** BTN-5 said "underneath"; the switches are now on the rear edge, reachable without a tall part below the PCB.

## D-026 · Battery temperature from a wired bead taped to the pack (Claude, 2026-12-25)
- **Why:** the 3-wire plug carries no temperature signal. The bead costs ৳20 and stops charging below 0 °C and above 56 °C.
- **Without a bead:** fit 51 kΩ in place of R12, otherwise the charger will not start.

## D-027 · Amplifier supply lowered from 4.4 V to 4.1 V (Claude, 2026-12-25, after an independent review)
- **Why:** at the worst corner of the part tolerances, 4.4 V needed a 3.27 V signal and the microcontroller may give only 3.23 V.
  At 4.1 V it needs 3.04 V at most. One resistor changes (R22 = 2.4k).
- **Cost:** 1.7 W instead of 2.0 W, a difference of 0.6 dB that nobody will hear.

## D-028 · USB protection chip: pin 5 left open; three small fixes (Claude, 2026-12-25, after the same review)
- **Pin 5 of U10:** on 3.3 V it would hold down the CC pins of a robot with an empty pack, and a 3 A USB-C charger might never
  switch on. On USB power it would lock the motors. Open is safe: the clamp is inside the chip.
- **R16 2.2k instead of 5.1k:** the leakage of D4 can no longer lift USB power far enough to half-lock the motors.
- **U7 pins 3 and 7:** 10k resistors instead of a direct tie to 3.3 V.
- **Not changed, only tested:** reversed pack while USB is plugged in (Q1 warms up, estimate +80 °C). See WIRING-PLAN section 9.
