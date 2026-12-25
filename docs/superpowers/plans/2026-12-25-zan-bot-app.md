# Zan Bot App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A teacher's phone app that finds a Zan Bot robot, scans a mat's QR code, sends the mat's sounds to the robot, shows the robot moving and charging live, takes the teacher's own sounds, and updates the firmware. All of it runs today against a simulated robot.

**Architecture:** One client speaks the contract over a `Transport`; real Bluetooth and the simulated robot are two transports, so everything above is the same code. Lesson logic is plain TypeScript without React. The phone project holds only screens, animation and the device parts.

**Tech Stack:** pnpm 12 workspace in `app/`, TypeScript 6, vitest 5, Expo SDK 58, React Native 0.88, reanimated 4, react-native-svg, zustand 5, `@noble/hashes`, react-native-ble-manager 14.1.

**Spec:** `docs/ROBOT-APP-CONTRACT.md` (v0.2) and `PCB/REQUIREMENTS.md`, sections RQ-APP and RQ-OTA.

## Global Constraints

- Work only in the files your task lists. Types in `types.ts` files and names in the stubs are fixed; if one is wrong, say so in your report instead of changing it.
- No new dependencies and no `pnpm install`. Everything needed is installed.
- Test first: write the test, see it fail, then the code.
- TypeScript strict, no `any`, no `@ts-ignore`. Comments only where the reason is not visible in the code.
- Every text a person sees exists in Bangla and English. Simple, spoken Bangla a school teacher uses.
- Colours, sizes and spacing only from `mobile/src/theme.ts`. Buttons at least 48 for adults, 64 for children.
- Children are never blamed: no red crosses for a wrong move, no scores, no timers.
- The project is in git since 2026-12-26. App agents do not commit; the main session commits after its own check.
- Set these before any pnpm, node or expo command, because drive C: is nearly full: `TEMP` and `TMP` = `D:\DevCaches\tmp`, `npm_config_cache` = `D:\DevCaches\npm-cache`, `pnpm_config_cache_dir` = `D:\DevCaches\pnpm-cache`.
- The computer has 4 cores and is shared: no watch modes left running, one heavy command at a time, never the Android build. Stop every server you start.

## Review Focus

1. The connection breaks in the middle of a 500 KB sound → reconnect continues at the stored byte, not from zero (Task 1).
2. The robot is full → the teacher is told how much is missing before anything is sent, and the old mat still works (Tasks 1 and 4).
3. A teacher picks an M4A or stereo file → a plain explanation in their language, not a silent failure (Tasks 2, 4 and 5).
4. The robot is lifted or bumped → the app shows it does not know the place, and the teacher can put it right (Tasks 3 and 5).
5. The same QR code is seen many times a second by the camera → one download, not twenty (Task 4).

---

### Task 1: Robot link and simulated robot

**Files:**
- Create: `app/packages/link/src/frames.ts`, `client.ts` (replace stub), `sim.ts` (replace stub), `moves.ts`
- Modify: `app/packages/link/src/index.ts` (exports only)
- Test: `app/packages/link/test/*.test.ts`

**Interfaces:**
- Consumes: `app/packages/link/src/types.ts`
- Produces: `createClient(transport: Transport): RobotClient`, `createSimRobot(options?: SimOptions): SimRobot`, `nextPose(pose: Pose, move: Move): Pose`, `toFrames(message: object, maxPacket: number): Uint8Array[]`, `createJoiner(): (packet: Uint8Array) => unknown | undefined`

- [ ] **Frames.** Tests: a message of 10 bytes gives one packet whose first byte is `0x00`; a 500-byte message at `maxPacket` 182 gives 3 packets starting `0x80, 0x81, 0x02`; the joiner returns the object after the last packet and `undefined` before; Bangla text split in the middle of a letter survives; packets 0, 2 give nothing and the next message still arrives; `toFrames` throws `LinkError('bad')` above 2048 bytes.
- [ ] **Moves.** Test `nextPose` for all four headings and all five letters from the table in contract section 3 (F at 90 → x+1, B at 0 → y−1, L at 0 → 270, R at 270 → 0, P → same).
- [ ] **Client requests.** Tests with a hand-written fake transport: `request('setVolume', {level: 2})` sends `{"id":1,"t":"setVolume","level":2}`; a reply with `ok:false, err:'busy'` rejects with `problem === 'busy'`; no reply rejects with `'timeout'` at 3000 ms (fake timers); two requests at once get their own answers in any order; closing the transport rejects all open requests with `'lost'`; events reach every listener, and a listener that throws does not stop the others.
- [ ] **Sending files.** Tests against the fake transport: data packets carry a 4-byte little-endian offset and never exceed `maxPacket`; nothing is sent beyond last `ack` + `win`; `from === size` sends nothing and resolves; `from: 8192` starts at byte 8192; `fileFail` with `hash` rejects with `'hash'`; aborting the signal sends `abort` and rejects with `'cancelled'`; `onProgress` follows the `ack` numbers and never goes down; no `ack` for 10 s rejects with `'timeout'`; a second `sendFile` while one runs rejects with `'busy'`.
- [ ] **Simulated robot.** Behaves like contract sections 3 to 5 over a real `Transport`. Tests through `createClient`: hello answers all fields; `play('FFR')` emits `program`, then for each move `step` followed by `place`, then `status` idle; a move off the grid stops at the edge with `run: 'stopped'`; `put` while driving answers `busy`; a file larger than `free` answers `full`; after `drop()` in the middle of a 500 KB file, connecting again and calling `sendFile` resumes at a `from` above 0 and the stored bytes match; `damageNextFile()` leads to `fileFail hash` and the old file is still in `files`; `commit` before all sounds are there answers `missing`; after `map.json` is done but before `commit`, `drop()`, connect again: hello still shows the old map hash, `put` of every file answers `from === size`, and `commit` succeeds; `commit` removes sounds of that mat which the new map does not name; the 13th mat answers `full`, and hello with 12 mats of 32-letter names fits in 2048 bytes; `ask(0)` then a program ending on the goal emits `task` with `done: true`; firmware below 30% battery without USB answers `power`; `reboot` closes the link and the next hello shows the new `fw` (for the simulation, the version is the text after `ZANFW ` at the start of the file).
- [ ] Run `pnpm --filter @zanbot/link test` and `pnpm --filter @zanbot/link typecheck`: both exit 0.

### Task 2: Lessons

**Files:**
- Create: `app/packages/lessons/src/{qr,map,sound,sync,library,samples}.ts`, sample data under `app/packages/lessons/src/samples/`
- Modify: `app/packages/lessons/src/api.ts` (delete once empty), `src/index.ts` (exports only)
- Test: `app/packages/lessons/test/*.test.ts`

**Interfaces:**
- Consumes: `app/packages/lessons/src/types.ts`
- Produces: exactly the functions, `Library`, `samples` and `sampleMats` in `app/packages/lessons/src/api.ts`

- [ ] **QR.** Tests: `zanbot:m/letters-bn-1` → `letters-bn-1`; `https://zan.example/m/numbers-1` with `webHost` `zan.example` → `numbers-1`, without `webHost` → null; `zanbot:m/sys`, `zanbot:m/AB`, a Wi-Fi code, `https://evil.example/m/letters-bn-1` and an empty text → null; spaces and a line break around the code are ignored.
- [ ] **Map.** Tests: the example in contract section 6 passes; each of these fails with one problem naming the field: grid 13 wide, cell outside the grid, the same cell twice, 5 sounds in one cell, sound name `../x.mp3`, start heading 45, missing title.bn. `encodeMap` gives equal bytes for maps with the keys in another order. `applyEdits` changes only that cell and skips an edit for a cell that is gone.
- [ ] **Sound.** Build test files with ffmpeg once and keep them under `test/files/` (each under 20 KB): mono MP3 with and without an ID3 tag, mono ADTS AAC → ok with the length in ms within 100; stereo MP3 → `stereo`; M4A → `m4a`; a text file → `notSound`; an MP3 cut inside its first frame → `damaged`; 1 048 577 bytes → `tooBig`.
- [ ] **Sync plan.** Tests: sounds come before `map.json`; names get the mat id in front; the same map hash on the robot → `upToDate: true` and no files; a sound named in the map but not on the phone → `ok: false` naming it; two cells sharing a sound send it once; over 4 MB → `ok: false`.
- [ ] **Library.** Tests with `memoryStore()`: `add` keeps a good pack and `mats()` lists it; a pack with one wrong hash is refused completely and the older version still opens; a pack whose `pack.json` and `map.json` carry different `ver` is refused; the same version again downloads nothing; `setSound` names the file `my-<first 8 hex of sha256>.<ext>`, changes the map hash and survives a new pack version; `clearSound` brings the original back and removes the file; two `add` calls at the same time for one mat load once.
- [ ] **Samples.** Three mats as named in `sampleMats`: Bangla letters 6 × 4, numbers 0–9 on 5 × 3, animals 4 × 4 with emoji labels. Sounds are short soft tones made with ffmpeg (mono MP3, 64 kbps, under 6 KB each, 8 different ones), stored in the source so they load on the phone, in the browser and in tests alike. Test: every sample passes `checkMap`, `checkSound` and a full `add`.
- [ ] Run `pnpm --filter @zanbot/lessons test` and `pnpm --filter @zanbot/lessons typecheck`: both exit 0.

### Task 3: The stage (what children watch)

**Files:**
- Create: `app/mobile/src/stage/*.tsx`, `app/mobile/src/stage/logic.ts`, `app/mobile/src/stage/Demo.tsx`
- Modify: `app/mobile/src/stage/index.tsx` (replace the stand-ins)
- Test: `app/mobile/src/stage/logic.test.ts`

**Interfaces:**
- Consumes: `app/mobile/src/stage/types.ts`, `app/mobile/src/theme.ts`
- Produces: `MatStage`, `RobotAvatar`, `BatteryPet`, `ProgramStrip`, `SendProgress`, and `Demo` (a page with buttons that shows every state without a robot)

- [ ] **Logic.** Tests: `cellBox(map, x, y, width)` puts (0,0) at the bottom left, because the child stands at the start edge; `turnFrom(270, 0)` is +90 and `turnFrom(0, 270)` is −90, so the robot never spins the long way; `moodOf({run, charge, sure})` gives worried for not sure or fault, charging, driving, sleepy for sleeping, otherwise happy.
- [ ] **The robot.** Drawn in SVG from above with a clear front: a rounded sunny body, two wheels, two round eyes that blink now and then and look where it drives. It is our own character; it must not look like a bee or like the Bee-Bot product. Moves and turns take exactly `step.ms`; it squashes a little at start and stop. Lifted: it wobbles under a question mark.
- [ ] **The mat.** Coloured cells from `cellColors`, large labels or pictures, the start cell marked, the cell under the robot lights up, a soft trail of the cells visited in this program. Fits any grid up to 12 × 12 on a 360-wide phone without scrolling sideways.
- [ ] **Charging.** `BatteryPet`: a battery with a face that fills up with moving liquid and small sparks while charging, smiles when full, droops below 20%, looks worried on fault. The number is always written next to it.
- [ ] **Celebration, program strip, sending.** Confetti for 1.5 s; the strip lights the current move; `SendProgress` shows sounds flying from a phone into the robot.
- [ ] With "reduce motion" on, everything still shows the right state without movement.
- [ ] Look at `Demo` in the browser pane in your own tab (`pnpm exec expo start --web --port 8091` in `app/mobile`, with `index.ts` left as it is: `http://localhost:8091/?demo` shows your `Demo`). Check 360 × 740 and 1280 × 800, take screenshots, fix what looks wrong, stop the server.
- [ ] Run `pnpm --filter @zanbot/mobile test`: exit 0. Run `pnpm --filter @zanbot/mobile typecheck` (takes over a minute): no error in a file under `mobile/`. Errors under `packages/` are other people's work in progress; ignore them.

### Task 4: Phone parts and state (starts when Tasks 1 to 3 are done)

**Files:**
- Create: `app/mobile/src/device/{ble,files,record,pick}.{native,web}.ts`, `app/mobile/src/device/types.ts`, `app/mobile/src/state/store.ts`
- Test: `app/mobile/src/state/store.test.ts`, `app/mobile/src/device/*.test.ts`

**Interfaces:**
- Consumes: `@zanbot/link`, `@zanbot/lessons`, `app/mobile/src/state/types.ts`, the proof code in `app/mobile/src/proof/`
- Produces: `createRobotStore(parts: { finders: readonly Finder[]; library: Library }): StoreApi<RobotState>`; `bluetooth: Finder | null` (null on the web), `phoneFiles: FileStore`, `recorder: { start(): Promise<void>; stop(): Promise<Uint8Array>; cancel(): Promise<void> }`, `pickSound(): Promise<{ name: string; bytes: Uint8Array } | null>`

- [ ] **Bluetooth** (`device/ble.native.ts`): a `Finder` on react-native-ble-manager. Filter by the service UUID, ask only for the permissions this Android version needs, `createBond(id)` without a code so Android asks for it, MTU 517, `maxPacket = min(mtu − 3, 512)` and the same number as `maxByteSize` in every write. Refused permission, Bluetooth off and a wrong code become `notAllowed`, `bluetoothOff`, `notPaired`. Not testable without a robot: say so in the report.
- [ ] **Files** (`device/files.*`): a `FileStore` in the app's own folder; writes to a temporary name and renames. The web version keeps files in memory.
- [ ] **State.** Tests with the simulated robot and the sample mats: scan → connect → hello → status is in the store; a lost link tries again after 1, 2, 4 and 8 s (`retrying`) and then is `lost`; `sendMat` goes plan → space check against `free` → files → `commit` → `useMat` with one `part` that never goes down; too little space sets `noSpace` with the missing bytes and sends nothing; a link lost in the middle of a job continues the job after reconnecting; twenty equal `scanned` calls in a second start one job; a foreign QR code changes nothing; `task` with `done: true` raises `celebrate` once; an M4A in `setOwnSound` sets `m4a` and returns false; after a firmware update the new `fw` is compared, and an unchanged one sets `oldFirmwareKept`.
- [ ] Run `pnpm --filter @zanbot/mobile test` and `pnpm --filter @zanbot/mobile typecheck`: both exit 0.

### Task 5: Screens, texts and teacher gate (starts when Task 4 is done)

**Files:**
- Create: `app/mobile/src/screens/*.tsx`, `app/mobile/src/text.ts`, `app/mobile/src/gate.ts`
- Modify: `app/mobile/App.tsx`
- Delete: `app/mobile/src/proof/`
- Test: `app/mobile/src/text.test.ts`, `app/mobile/src/gate.test.ts`

**Interfaces:**
- Consumes: everything Tasks 1 to 4 produce
- Produces: the finished app

- [ ] **Screens.** Three tabs: *Play* (stage, battery, program strip), *Mats* (scan, list, send, own sounds per cell), *Robot* (find, name, volume, make it beep, erase recordings, update, language). Own sounds: record up to 30 s or pick a file, listen, keep, put the original back. When the place is not sure, Play offers "tap the cell where the robot is" and then its direction. A demo robot can always be chosen, with a small panel to drive, ask a task, charge, lift and disconnect it. A "type the mat's name" field stands beside the camera.
- [ ] **Teacher gate.** Deleting, own sounds, erasing recordings and updating ask a two-digit sum first and stay open for 5 minutes. Test the rule, not the picture.
- [ ] **Texts.** Every `Trouble` has a sentence that says what happened and what to do. Test: every key exists in both languages and no Bangla text is equal to the English one.
- [ ] Go through the whole demo in the browser pane in your own tab (port 8092) at 360 × 740: find the demo robot, send a mat by typing its name, drive to a goal, lift, disconnect, update. Fix what breaks, stop the server.
- [ ] Run `pnpm test` and `pnpm typecheck` in `app/`: both exit 0.

### Task 6: Put together (main session)

- [ ] Independent review of the whole `app/` by the reviewer agent; fix what is real.
- [ ] Android debug build with CMake 3.31.6 set in `local.properties`, when the PCB routing is not using the computer.
- [ ] Write `app/README.md`: how to run, what is simulated, what was never tested on hardware.
