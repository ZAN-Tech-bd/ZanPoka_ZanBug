# REQUIREMENTS.md — Zan BeeBOT (working name)

> Source of truth for *what the robot and its PCB must do*. No part is chosen until this is approved.
> Status: draft 4 · 2026-12-25 · the user approved draft 2 for 5 robots. Draft 3 added the app, Bluetooth, extra memory, smaller PCB and no loading fees (D-011 to D-015). Draft 4 only adjusts details to the chosen parts (D-016 to D-026). **My own choices are marked [default] and not yet checked by the user**
> Marks: **[user]** = you said it · **[default]** = my number or call, change it freely · **[open]** = not known yet
> Decisions and reasons: [DECISIONS.md](DECISIONS.md)

## 0 · What it is and why

A small floor robot that teaches young children to plan steps. The child presses arrow buttons, then GO, and the robot
drives the sequence on a 15 cm grid. No screen. Reference product: TTS Bee-Bot (made for ages 4–7, suitable from 3).

**Goal [user]:** better than Bee-Bot, at the lowest cost we can manage.

**Better means:**
- It speaks (Bangla and English **[default]**), where Bee-Bot only plays back recordings.
- It gets new firmware and new audio from a phone app over Bluetooth.
- Scanning a mat's QR code loads that mat's lesson, and the app shows the robot moving on the mat.
- It takes a standard battery pack that an adult can change.
- It can set a challenge ("go to ক") and check the answer, because it tracks its own position.

**Not in this version [default]:** Wi-Fi features, iPhone app, screen, SD card, camera, line following, detecting other robots.

**It has failed if:** it drifts off the grid, a child can reach the battery, speech is unclear in a classroom, or an
interrupted update leaves it dead.

## 1 · Global constraints

| ID | Constraint | Value | Mark |
|---|---|---|---|
| G-1 | Supply | 2S Li-ion or LiPo pack, 6.0–8.4 V, separate from the PCB | [user] |
| G-2 | Battery connection | One 3-pin JST-XH. It carries running, charging and balancing current | [user] plug · [default] shared use |
| G-3 | Pack current | ≤ 2.5 A at any time. JST rates XH at 3 A with 22 AWG wire, so the pack lead is 22 AWG. Worst case at 6.4 V: motors 1.6 A + speaker 0.55 A + electronics about 0.1 A = 2.3 A. Radio is Bluetooth only | [default] |
| G-4 | PCB | 2 layers, target 80 × 60 mm. May grow if the parts do not fit, but stays inside the MEC-1 circle | [user] target, Claude decides |
| G-5 | Assembly | JLCPCB Economic only, top side. Basic and Preferred parts wherever they can do the job. A part that would cost a loading fee is first searched in Bangladeshi shops and soldered by hand | [user] |
| G-6 | Cost | As low as possible. Estimate ৳3,100–3,450 per robot, parts only. Target price | [user] · [open Q2] |
| G-7 | Quantity | First batch 5 robots, so 10 motors needed. Motors in hand not known | [user] · [open Q1] |
| G-8 | Use | Indoors, dry, flat floor or mat, 10–40 °C; charging 10–40 °C | [default] |
| G-9 | Look and name | Our own name, shape and colours. Bee-Bot is a TTS brand | [default] |

## 2 · Requirements by block

### RQ-BTN — Buttons and switches
| ID | Must | Mark | Verify |
|---|---|---|---|
| BTN-1 | 7 buttons: forward, back, left, right, pause, clear, GO | [default] | Press each one |
| BTN-2 | One short press = one command. Beep and eye flash within 100 ms | [default] | 50 fast presses, 50 commands stored |
| BTN-3 | Holding GO + clear for 5 s opens Bluetooth pairing for 2 minutes. It neither runs nor clears the program | [default] | Try it; no other pair triggers it |
| BTN-4 | Any button wakes the robot from sleep | [default] | Sleep, press each one |
| BTN-5 | Two slide switches on the rear edge: power, sound on/off | [default] | Use both |

### RQ-MOV — Movement
| ID | Must | Mark | Verify |
|---|---|---|---|
| MOV-1 | Forward/back = 15 cm, left/right = 90° on the spot, pause = 1 s | [default] | Ruler and protractor |
| MOV-2 | Motors: 2 × N20 12 V 140 RPM with encoder, already bought | [user] | — |
| MOV-3 | (forward 2, right) × 4 returns within 20 mm and 4° of the start, on a flat mat | [default] | 10 runs, all pass |
| MOV-4 | One 15 cm step takes ≤ 1.5 s at any battery level from 6.4 to 8.4 V, always at the same speed | [default] | Time it at both ends |
| MOV-5 | Blocked wheel: motors off within 0.5 s, then an error sound | [default] | Hold a wheel |
| MOV-6 | Motor current is limited in hardware to about 0.8 A each | [default] | Measure stalled |
| MOV-7 | Per-robot calibration (step length, turn angle, left/right balance) survives power-off and updates | [default] | Calibrate, update, re-run MOV-3 |

Listed motor data (RoboticsBD RBD-2529, not yet measured): 200:1 gearbox, 3 pulses per motor turn, 110 RPM rated,
1.2 kg·cm rated, 3 mm D shaft, encoder supply 3.3–5 V. Wires: red and white = motor, **black = encoder positive**,
**blue = encoder ground**, yellow and green = signals. Planned wheels: 43 mm.

### RQ-PRG — Programs
| ID | Must | Mark | Verify |
|---|---|---|---|
| PRG-1 | Stores 200 commands. Sleep keeps them; the clear button or switching off erases them | [default] | Store 200, sleep, run |
| PRG-2 | New presses add to the stored program; GO runs it from the start; GO during a run stops it | [default] | Try each case |
| PRG-3 | Tracks grid cell and direction by counting wheel turns, no extra hardware. Every mat has a marked start cell and direction. Lifting the robot makes its position wrong until it is put back on start or corrected in the app | [default] | Demo with one mat |

### RQ-AUD — Speaker and sound
| ID | Must | Mark | Verify |
|---|---|---|---|
| AUD-1 | Loud, clear speaker with an amplifier | [user] | AUD-2 |
| AUD-2 | Speech is understood from 3 m in a working classroom; ≥ 75 dB(A) at 1 m | [default] | Sound meter, 5 listeners |
| AUD-3 | 4 Ω speaker rated about 3 W in a sealed chamber in the body, driven with about 1.7 W. An 8 Ω one gives half the power from the same supply | [default] | Body design check |
| AUD-4 | The microcontroller decodes MP3 itself; no decoder chip | [default] | Play during driving, no gaps |
| AUD-5 | 3 volume levels and mute. No click or hiss when silent | [default] | Listen at 10 cm |

### RQ-MIC — Voice recording
| ID | Must | Mark | Verify |
|---|---|---|---|
| MIC-1 | Microphone on the first PCB. If cost must drop, this block goes first | [user] optional | — |
| MIC-2 | Hold a direction button 2 s to record up to 10 s; the hold adds no move. A normal press then plays the recording instead of the beep and still adds its move | [default] | Record and play all four |
| MIC-3 | Recordings stay on the robot. The app has no command to read them. An adult can erase them all | [default] | Check the contract; erase |

### RQ-MEM — Memory
| ID | Must | Mark | Verify |
|---|---|---|---|
| MEM-1 | Extra, cheap memory for audio: a 16 MB flash chip on the PCB beside the module's own memory. No SD card | [user] extra memory · [default] which | — |
| MEM-2 | Module memory (8 MB or more) holds two firmware copies of up to 3 MB each. The 16 MB chip holds about 33 min at 64 kbps with 1 MB kept free, shared by several mats and the recordings. The app reloads a mat when needed | [default] | Fill it and play back |

### RQ-OTA — Updates from the app
| ID | Must | Mark | Verify |
|---|---|---|---|
| OTA-1 | Firmware and audio are both sent by the phone app over Bluetooth | [user] | Update both |
| OTA-2 | Only a paired phone can send anything, and pairing needs the buttons on the robot (BTN-3). A 5-minute lesson (2.4 MB) takes about 25–50 s at an assumed 50–100 KB/s, not yet measured | [default] | Try an unpaired phone; time a transfer |
| OTA-3 | Only updates signed by us are accepted | [default] | Offer an unsigned one |
| OTA-4 | Power loss at any moment leaves a working robot. Each audio clip is checked before it replaces the old one, and the update resumes later | [default] | Pull power 10 times mid-update |
| OTA-5 | USB-C can also load firmware, for the factory and for rescue | [default] | Load a blank board |

### RQ-APP — Phone app
| ID | Must | Mark | Verify |
|---|---|---|---|
| APP-1 | App for teachers. Android first, iPhone later from the same code | [user] app · [default] order | Install on a phone |
| APP-2 | Scanning a mat's QR code sends that mat's audio to the robot over Bluetooth | [user] | Scan, wait, play |
| APP-3 | An adult can add new audio, recorded or picked from the phone | [user] | Add one, play it |
| APP-4 | Shows charging, battery and the robot's cell on the mat, with animation children enjoy | [user] | Watch a program |
| APP-5 | Updates the robot's firmware | [user] | Update once |
| APP-6 | Runs with a simulated robot, so it can be tested before the PCB exists | [default] | Full demo without hardware |

Both sides follow [ROBOT-APP-CONTRACT.md](../docs/ROBOT-APP-CONTRACT.md).

### RQ-PWR — Battery, charging, protection
| ID | Must | Mark | Verify |
|---|---|---|---|
| PWR-1 | 2S pack changed by an adult: one screw, one plug. No loose cells, no coin cells | [user] easy change · [default] screw | Change it in < 2 min |
| PWR-2 | XH pins: 1 = pack −, 2 = middle, 3 = pack +, printed on the PCB. A reversed plug or pack does no damage | [default] | Reversed-supply test |
| PWR-3 | Charges in the robot from USB-C 5 V with cell balancing, to 8.3 V | [user] balancing · [default] USB-C, 8.3 V | Measure both cells when full; aim ≤ 30 mV apart after three charges |
| PWR-4 | Charge current 0.5 A, for packs of 1000 mAh or more (about 2.5 h for 1000 mAh, 5 h for 2000 mAh). The charger backs off by itself so a 5 V 1 A adapter is never overloaded | [default] | 1 A adapter and laptop port, no dropouts |
| PWR-5 | On-board protection against over-charge, over-discharge and short circuit, even if the pack has none | [default] | Bench supply tests |
| PWR-6 | Low battery, measured with the motors stopped: warn at 6.8 V, stop driving at 6.4 V. The protection circuit is the backstop at about 3 V per cell | [default] | Ramp the supply down |
| PWR-7 | Does not drive while USB is plugged in | [default] | Press GO on charge |
| PWR-8 | Charges with the power switch off, and shows it on the eyes and in the app. USB power therefore wakes the electronics, never the motors | [default] | Switch off, plug in |
| PWR-9 | ≥ 1.5 h non-stop driving and ≥ 6 h classroom use on 1000 mAh (Bee-Bot's published figures) | [default] | Timed run |
| PWR-10 | Switched off: ≤ 50 µA from the pack. Asleep: ≤ 2 mA | [default] | Meter |

A 3-wire plug has no temperature wire, so a temperature bead on two thin wires is taped to the pack **[default]**. It stops
charging below 0 °C and above 56 °C.

| Event | Must happen |
|---|---|
| USB plugged in while driving | Motors stop, charging starts, program kept |
| USB unplugged | Back to idle, no reset needed |
| USB in, no pack fitted | No damage; eyes show an error |
| Pack empty, USB plugged in | Charging starts by itself |
| Pack swapped (switch off first) | Starts normally; calibration and audio intact. If nothing happens, plugging in USB once wakes it |

### RQ-EYE — Eyes and sleep
| ID | Must | Mark | Verify |
|---|---|---|---|
| EYE-1 | Two colour eyes. Flash on each press and each executed step | [default] | Watch a program |
| EYE-2 | Flashing red = low, solid red = charging, solid green = full (same as Bee-Bot) | [default] | Check each state |
| EYE-3 | Sleeps after 2 minutes unused, with a sound | [default] | Wait |

### RQ-MCU — Microcontroller
| ID | Must | Mark | Verify |
|---|---|---|---|
| MCU-1 | Bluetooth Low Energy, 8 MB flash or more, native USB (no USB bridge chip), digital audio out, analog microphone in | [default] | Datasheet |
| MCU-2 | 36 signals: motors 4, driver enable 1, encoders 4, buttons 7, audio out 3, amplifier off 1, microphone 1, eyes 2, battery and cell-middle voltage 2, 3.3 V switch 1, charge light 1, USB power detect 1, USB 2, extra memory 4, serial test pads 2 | [default] | Pin map in WIRING-PLAN.md |
| MCU-3 | Counts both encoders in hardware while playing audio, with no lost counts | [default] | 100 wheel turns, count exact |
| MCU-4 | Antenna at the PCB edge, clear of battery, motors and speaker | [default] | Layout review; range ≥ 5 m |

### RQ-MEC — Body
| ID | Must | Mark | Verify |
|---|---|---|---|
| MEC-1 | The whole body stays inside a 140 mm circle centred between the wheels, so it can turn inside one 15 cm cell | [default] | Turn 360° inside a 15 cm square |
| MEC-2 | Two driven wheels plus a caster; USB-C reachable without opening the body | [default] | Fit check |
| MEC-3 | Survives being pushed by hand and a 70 cm drop | [default] | Push 50 times, drop 5 times |
| MEC-4 | Body shape, character and making method | [open Q4] | — |

## 3 · Before a PCB is ordered: motor bench test

| # | Test | Pass |
|---|---|---|
| B-1 | Turn a wheel 10 times by motor, count pulses on one signal wire | About 6,000 (600 per turn) |
| B-2 | Hold the motor still, rock the wheel, measure the free angle | ≤ 3° |
| B-3 | Stall current at 8.4 V, under 1 s | Write it down; sets MOV-6 |
| B-4 | Drive the MOV-3 square on any development board | ≤ 20 mm and ≤ 4° |
| B-5 | Push the robot by hand, motors off | No gear damage; MOV-3 still passes |

If B-2 or B-4 fails, fix the drive (firmware slack correction, other wheels, other motors) before ordering.

## 4 · Open questions

| # | Question | Blocks | My default |
|---|---|---|---|
| Q1 | How many motors are bought? | Buying list | 10 needed for 5 robots |
| Q2 | Target cost or selling price? | Which extras stay | Lowest cost |
| Q3 | Bench test results (section 3) | PCB order | — |
| Q4 | Body shape, character, 3D printed or moulded? | PCB outline, mounting holes | 3D printed for the first batch |
| Q5 | Where will lessons and firmware be stored online, and which web address goes in the mats' QR codes? The address is permanent once printed | Mat printing, app release | Lessons bundled in the app until decided |
| Q6 | Which countries will it be sold in? | Toy safety and radio approval | Bangladesh first |

## 5 · Traceability

Requirement → part → figure that proves it ([PARTS-VERIFICATION.md](PARTS-VERIFICATION.md)) → test: the Verify column above.

| Requirement | Part | Figure |
|---|---|---|
| MOV-6 motor limit | HR8833 | 0.2 V ÷ 0.25 Ω = 0.8 A (0.64–0.96) |
| AUD-2 loudness | NS4168 at 4.1 V | about 1.7 W into 4 Ω. **75 dB(A) not proven until a speaker is measured** |
| MEM-1 memory | W25Q128 | 16 MB |
| MIC-1 microphone | electret + LMV321 | gain 111, to 7 kHz. **Quality not proven** |
| PWR-3, PWR-4 charging | IP2326 | 8.3 V ±0.1, 0.5 A ±10 %, slows at 4.65 V input |
| PWR-5 protection | HY2120-CB + HJ8205 | 4.28 V, 2.90 V, 2.8 A or more |
| PWR-7 no driving on USB | Q4 on the driver's sleep pin | hardware, firmware cannot override |
| PWR-10 switched off | all parts on the pack | about 15–25 µA added up, limit 50 |
| MCU-1 | ESP32-S3-WROOM-1-N8R2 | Bluetooth LE, 8 MB, native USB |
