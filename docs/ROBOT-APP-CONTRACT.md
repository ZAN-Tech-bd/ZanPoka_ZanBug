# Robot–app contract (v0.2)

Robot firmware and phone app are both built to this file. 2026-12-25. Nothing tested on hardware yet.
The same names and types in code: `app/packages/link/src/types.ts` and `app/packages/lessons/src/types.ts`.

## 1 · Identity and pairing
- The robot advertises as `ZanBot-XXXX` (last 4 hex digits of its Bluetooth address) with the service below.
- Holding GO + CLEAR for 5 s opens pairing for 2 minutes. The robot speaks a 6-digit code and the adult types it into the phone. Later connections need no code.
- Every command needs a paired, encrypted link. One phone at a time.
- `identify` makes one robot flash and beep, so a teacher with five robots can tell them apart.
- No command reads voice recordings.

## 2 · Bluetooth service
| Name | UUID | Direction |
|---|---|---|
| service | `067c8093-5897-4564-bb8f-7e256579602c` | — |
| cmd | `85fbf09d-1dc6-461a-889d-776461543c45` | app → robot, write with response |
| evt | `52cba62c-2d0b-4a08-97ae-25a14d56d0cf` | robot → app, notify |
| data | `96d2bb3d-d1b0-4eb2-a484-4bd5d500717e` | app → robot, write without response, file bytes |

The app asks for MTU 517 and must work with any MTU from 185 up. A packet is at most MTU − 3 bytes
and never more than 512, the largest value Bluetooth allows.

## 3 · Messages (cmd and evt)
UTF-8 JSON, at most 2048 bytes. Each packet starts with one byte: bit 7 = more packets follow, bits 0–6 = number of the packet
within its message, from 0. Number 0 always starts a new message. A gap in the numbers drops the message.

Every command carries `id` (1–65535) and `t`. The robot answers within 3 s: `{"id":7,"ok":true}` or `{"id":7,"ok":false,"err":"busy"}`.
Unknown fields are ignored; an unknown `t` answers `bad`.

| Command `t` | Fields | Answer (besides `id`, `ok`) and effect |
|---|---|---|
| `hello` | `proto` 1 | `name`, `fw` "1.0.0", `proto`, `free` bytes, `volume` 0–3, `use` mat id or null, `mats` [{`mat`, `ver`, `sha256` of its map.json}], only committed mats, at most 12 |
| `identify` | — | flashes and beeps |
| `setName` | `name`, 1–20 characters | saved |
| `setVolume` | `level` 0–3 | saved |
| `useMat` | `mat` | selects it; position = its start cell |
| `delMat` | `mat` | removes it with its sounds |
| `setPlace` | `x`, `y`, `h` | corrects the position |
| `getProgram` | — | `cmds`, a string of up to 200 letters F B L R P |
| `eraseRecordings` | — | erases all voice recordings |
| `put`, `commit`, `abort`, `reboot` | sections 4, 5 | file transfer |

| Event `t` | Fields | When |
|---|---|---|
| `status` | `bat` 0–100, `mv`, `charge` none/charging/full/fault, `run` idle/driving/paused/sleeping/stopped | on change, and every 10 s |
| `place` | `mat` or null, `x`, `y`, `h`, `sure` true/false | on change. `sure` is false after the robot was lifted or bumped |
| `step` | `i` from 0, `n`, `cmd`, `ms`, `to` {x, y, h} | at the start of each move, so the app can animate in time |
| `program` | `cmds` | when the stored program changes |
| `task` | `i` index in the map's `tasks` or null, `done` true/false | when the robot asks a task, when its goal is reached (`done` true), when it stops asking (null) |
| `ack` | `file`, `at` | bytes safely stored so far |
| `fileDone` | `file` | hash matched, new file in place |
| `fileFail` | `file`, `err` | refused; the old file stays |

Error codes: `bad` malformed or unknown · `busy` driving or another transfer · `full` no space · `power` battery too low ·
`missing` no such mat or sound · `hash` damaged in transfer · `sign` firmware not signed by us · `proto` versions do not match.

Cells count from 0. `x` grows to the right, `y` away from the start edge. `h` is 0, 90, 180 or 270, clockwise, 0 = away.
F at h 0 is y+1, at 90 x+1, at 180 y−1, at 270 x−1. B is the opposite. L is h−90, R is h+90, P is a one-second pause.

## 4 · Sending a file
1. `put` with `file`, `size`, `sha256` (64 hex), `kind` (mat, sound, fw). The answer has `from` (where to resume) and `win`
   (bytes accepted ahead of an `ack`). `from` equal to `size` means the robot already has this exact file: nothing to send.
2. Data packets: 4-byte little-endian offset, then bytes, in order. Never beyond the last `ack` (or `from`) + `win`.
3. The robot sends `ack` once bytes are safely stored, at least every 8 KB and at the end.
4. The robot checks the hash, then sends `fileDone` or `fileFail`. The old file stays in use until the new one passes.
5. After a lost connection the app repeats the same `put` and continues at `from`. `abort` throws the partial file away.

One file at a time, and the robot does not drive meanwhile. A mat's sounds go first and `map.json` last; `commit` with `mat`
makes it usable, or answers `missing` if a sound named in the map is not there. Until then `hello` still shows the old map, so an
interrupted app sends the rest and commits again. `commit` also deletes sounds in that mat's folder that the map no longer names.
The robot holds 12 mats; a `put` for one more answers `full`.

File names: `<mat id>/map.json`, `<mat id>/<sound>`, `sys/<sound>` for the robot's own voice, `fw.bin`.
A sound name is 1–40 characters of a–z, 0–9, hyphen, ending in `.mp3` or `.aac`.

## 5 · Firmware
The robot checks the signature; the app only carries the bytes. Needs 30% battery or USB power, else `power`. After `reboot`
the robot tests itself and returns to the old version if that fails. The app reconnects and compares `fw` from `hello`.

## 6 · Lesson pack
`map.json`:
```json
{"mat":"letters-bn-1","ver":1,"title":{"bn":"বর্ণমালা","en":"Letters"},"cols":6,"rows":4,
 "start":{"x":0,"y":0,"h":0},
 "cells":[{"x":1,"y":2,"label":"ক","pic":"ka.png","say":["ka-bn.mp3","ka-en.mp3"]}],
 "tasks":[{"ask":"find-ka.mp3","goal":{"x":1,"y":2}}]}
```
Mat id: 3–32 characters, a–z, 0–9, hyphen; not `sys`. Grid 1–12 by 1–12. Every cell at most once, inside the grid.
`say` has 0–4 sounds, played in order. Pictures stay on the phone; only sounds and the map go to the robot.

On the web a pack is a folder `<our address>/packs/<mat id>/` with `pack.json`, the map, sounds and pictures:
`{"mat":"letters-bn-1","ver":1,"files":[{"name":"map.json","size":812,"sha256":"…"}]}`
Both files carry the same `ver`. Any change, also to a single sound, gets a new `ver`; the app refuses a pack where they differ.

**A teacher's own sounds** replace the `say` list of one cell. The app names them `my-<first 8 hex of sha256>.aac` or `.mp3`,
puts them in its own copy of the map and sends that. A new version of the pack keeps these changes for cells that still exist.

## 7 · Sound
Mono MP3, or AAC in ADTS form (`.aac`). 64 kbps for speech, 96 kbps for music. At most 1 MB per clip and 4 MB per mat.
The app refuses anything else, including M4A, with a plain explanation. Recordings made in the app are ADTS already.

## 8 · QR code
`zanbot:m/<mat id>`, or `https://<our address>/m/<mat id>` once the address is decided. The app ignores every other code.

## 9 · Simulated robot
The app talks to a transport with two versions: real Bluetooth, and a simulated robot that drives, charges, disconnects and
runs out of space. Everything above the transport is the same code for both.
