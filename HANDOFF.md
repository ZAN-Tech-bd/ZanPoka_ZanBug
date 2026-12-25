# Handoff, 2026-12-26

Everything needed to go on from another computer. Status and next steps are in [PCB/README.md](PCB/README.md);
this file holds the setup, the reasoning that is written nowhere else, and the open questions.

## Read in this order
1. [PCB/README.md](PCB/README.md): what is done, what is next
2. [PCB/REQUIREMENTS.md](PCB/REQUIREMENTS.md) and [PCB/DECISIONS.md](PCB/DECISIONS.md): what it must do, and why each choice was made
3. [PCB/WIRING-PLAN.md](PCB/WIRING-PLAN.md) and [PCB/PARTS-VERIFICATION.md](PCB/PARTS-VERIFICATION.md): circuit, pins, parts, first power-up
4. [docs/ROBOT-APP-CONTRACT.md](docs/ROBOT-APP-CONTRACT.md) and the [app plan](docs/superpowers/plans/2026-12-25-zan-bot-app.md)

## Set up a new computer

**PCB:** KiCad 9.0.6 and Python 3.12 with `pip install shapely pillow`. If KiCad is not in `D:/KiCad/9.0`, set `KICAD_DIR` to the
folder that holds `bin` and `share`. Then, in `PCB/scripts`:
```
python 90_check.py sch
python 35_placement.py ../kicad/out/placement.png
```
For routing: Java 17 and FreeRouting 2.6.0.

**App:** Node.js and pnpm 12.14.0. In `app`: `pnpm install`, then `pnpm typecheck`. Web build: `pnpm exec expo export --platform web` in `app/mobile`.

**Not in this repository:** the datasheet PDFs ([links](PCB/datasheets/README.md)).
Claude Code's `pcb-*` skills and global settings live in the user's `~/.claude` folder; copy them if wanted.
Routing helper scripts can be borrowed from the Tribot project
([zan-tribot-rc-lfr-soccer-kit](https://github.com/ZAN-Tech-bd/zan-tribot-rc-lfr-soccer-kit), `PCB/scripts`): `12_export_dsn_workaround.py`
(removes footprint arcs before the FreeRouting export), `07_check_critical_nets.py`, `11_check_polygon_closure.py`, `58_library_pad_audit.py`, `route_utils.py`.

## What the user decided
- Better than Bee-Bot at the lowest cost; first batch 5 robots; price target still open.
- N20 12 V 140 RPM encoder motors, already bought. 2S pack, easy to change, on one 3-pin JST-XH.
- Loud, clear Bangla and English sound; voice recording; built-in memory plus a cheap extra chip, no SD card.
- PCB about 80 × 60 mm, final size left to Claude.
- JLCPCB Economic, Basic or Preferred parts; whatever costs a loading fee is searched in Bangladeshi shops first.
- App over Bluetooth: scan the mat's QR code, load its audio, add own audio, update firmware, show charging and position with
  animation for children. Independent agents build it.

## PCB: rules for the layout
- Ground on both layers, the bottom as whole as possible; solid on small pads, thermal relief on hand-soldered holes; stitching vias
  about every 3.8 mm. Ground stubs with vias first, before any signal.
- Widths: battery path 2.0–2.5 mm, motors 1.0–1.5 mm, power 0.8–1.5 mm, signals 0.25–0.35 mm. Only 45° corners.
- Vias: 0.3/0.6 mm carries about 1 A, 0.5/1.0 mm about 2 A; use one more than the current needs. 3 × 3 under U2's pad. Rings at least 0.18 mm.
- No vias except ground, and no bare copper, under the USB socket's metal shell. No foreign net inside the 4.1 V supply block.
- Draw power as fixed wide tracks, not areas, so FreeRouting goes around them; then route signals; then pour ground.
- Print lines at least 0.15 mm; title, revision and date on the board.
- Hand-soldered surface parts (U1, U4, U8, J5, SW1, SW2, L1, L2) get no solder paste: remove it at export from a temporary copy.
- After every rule edit, run the check on a board that must fail. One wrong rule name silently switches all own rules off.
- `import pcbnew` takes about 36 s on the first computer. Do what you can in plain Python.
- Two KiCad commands on one project fight over a lock file; `90_check.py` exports from a copy for that reason.

### Routing ideas that go with the placement
- **Battery:** trunk at x 77.2–79.4 along the right edge, from Q1 forward to C13 and back to the charger; branch left at y 32.3–34.5 to U6.
  Charger strip x 72.1–73.3, y 34.4–43.4. R1's track to U2 pin 23 at x 71.8.
- **Motors:** outputs at y ≈ 42.65 (A) and 43.9 (B, to the far pin 6). Sense tracks go inward under U6 at y ≈ 39.9, VCP at y ≈ 36.65.
  Battery neck to U6 1.2 mm wide at y 32.3–33.5. nSLEEP via near (36.8, 41.2).
- **USB:** VBUS leaves J5 at y ≈ 50.85, then a 1.5 mm trunk at y ≈ 54.6 to L1. A masked track at y ≈ 53.8 joins J5's two VBUS pads.
- **3.3 V to the module:** 0.8 mm on the bottom at y ≈ 8.8 from x 23.7 to 5.3, two vias at each end. EN track down x ≈ 2.4.
- **Eyes:** supply along y ≈ 1.3. **Speaker:** SPK_P at y ≈ 18.9, SPK_N at y ≈ 23.1.
- These were worked out before the last small moves of parts. Check them against `placement.png`.

## PCB: reasoning behind small things
- IO0 is also the memory's chip select; R52 pulls it high, so the module starts normally. IO45 and IO46 are pulled low. IO3 as strap is harmless.
- R39–R41 (330 Ω) limit the current into an unpowered amplifier.
- C31 is only 100 nF, so switching Q6 on does not dip 3.3 V. C22 is there because the switch line is long.
- U1 should release by itself about 3 s after a pack is fitted if the switched-off load is under 18.7 µA; otherwise plug USB in once.
  Touching TP9 (BATN) to TP6 (GND) wakes it by hand.
- HR8833 needs 2.2 V on nSLEEP and gets about 2.95 V.
- J6 can also drive WS2812 eyes instead of plain LEDs.
- D6 with a reversed pack: about 0.45 V at 27 mA, slightly past U2's limit; accepted for that double fault.
- The independent review did not read the datasheets of the 2N7002, B5819W and red LEDs, nor test U1 with a reversed pack or U2 without a pack.

## App: things already learned
- Works so far: install, type check, web build. No feature exists; `client.ts`, `sim.ts`, `api.ts` and `stage/index.tsx` are stubs with fixed names.
- **Android build failed** after 32 minutes: ninja 1.10.2 from CMake 3.22.1 cannot make a 271-character path. Untested fix: after
  `expo prebuild`, set `cmake.dir` to CMake 3.31.6 in `mobile/android/local.properties`, build only `arm64-v8a`, and keep the project path short.
- **react-native-ble-manager 14.1.0** (very new): always pass `maxByteSize`, or it splits packets at 20 bytes. A write without response
  resolves when queued, not when received, so rely on `ack` and `win`. `createBond(id)` without a code shows Android's code dialog.
- **Recording** as `.aac`, mono, 64 kbps, `outputFormat 'aac_adts'`: never tried on a phone.
- expo-camera includes Google ML Kit under Google's own terms. Check which location permission ends up in the Android manifest.

## Prices and shops (2026-12-25, look up again before buying; ৳123 = $1)
- Module ৳475 and L1 ৳9.52 (25 in stock) at SMDPicker. USB-C ৳11, slide switch ৳11, temperature bead ৳20, electret ৳15–20,
  XH plugs ৳5.80–10, ball caster ৳65, 3 W 4 Ω speakers ৳230–285 a pair, motor ৳750 (RoboticsBD RBD-2529).
- JLCPCB: setup $8.18, stencil $1.53, loading fee about $3.09 per paid part type (only U2 here).
- LCSC: $3 handling under $15; slide switches sold from 20. Cheaper XH plugs: C51940188, C51940134, C54110159.
  A parcel can be [combined with the JLCPCB order](https://www.lcsc.com/faqs/ordering-quotation/combine-lcsc-jlcpcb-orders).

## Claude's defaults the user has not confirmed
- USB and both switches on the rear edge, plugs underneath.
- LED eyes on the board; amplifier supply 4.1 V; charging to 8.3 V.
- App name "Zan Bot", package `com.zantech.zanbot`.

## Open questions for the user
1. How many motors were bought, and is the wire order red, black, yellow, green, blue, white?
2. Are at least 5 USB-C sockets TYPE-C-31-M-12 left from the GNSS project?
3. What will the body look like, and where may the switches sit?
4. Where will the lesson packs be hosted? The QR code needs that address.

## Known limits
- Position is counted from the wheels: lifting the robot makes it wrong until it is corrected in the app.
- The module has no spare pin; only the two serial test pads.
- Tested on hardware so far: nothing. The motor bench test in the requirements comes before any order.
