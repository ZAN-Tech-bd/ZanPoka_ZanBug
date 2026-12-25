# Zan BeeBOT PCB and app: where we are

**2026-12-26 · paused by the user.** Setup and reasoning: [HANDOFF.md](../HANDOFF.md). Nothing has been ordered. No PCB file exists yet, only the schematic and a placement list.

| Part | State |
|---|---|
| Requirements, decisions (to D-028), parts, wiring plan | done; plan reviewed independently, its findings are in |
| Schematic `kicad/zan_beebot.kicad_sch` | done: KiCad check clean, 466 pins on 167 parts agree with the datasheet table |
| Placement `scripts/placement.py` | all 167 parts placed; own overlap check only, see `kicad/out/placement.png`. Not reviewed, not yet in KiCad |
| Board file, routing, layout check, price, order files | not started |
| App in `../app` | foundation installs, type-checks, builds for the web. Android build failed (path too long). Features not started |
| Robot–app contract v0.2 and app plan | written, senior review done, its fixes are in |

Checks: `python scripts/90_check.py sch` (about 1 min) and `python scripts/35_placement.py picture.png`.

## Next, in order
1. **App.** The install is finished and all three packages type-check. Start the agents for Tasks 1, 2 and 3 of
   [the plan](../docs/superpowers/plans/2026-12-25-zan-bot-app.md) together, then Task 4, then Task 5. No app agent has been started.
   Quick type check (11 s for all three at once, `pnpm typecheck` took 100 s): in `../app`, run
   `node node_modules/typescript/bin/tsc --noEmit -p <mobile, packages/link or packages/lessons>/tsconfig.json`.
2. **Board file** from `placement.py`. Copy value, footprint name, "do not fit" and the other fields from the schematic, or the
   schematic comparison fails. Then compare every pad centre with `geometry.py`, above all the plugs underneath: that model is unproven.
3. Ground stubs, power tracks, autoroute, ground areas, own layout rules with a board that must fail them, `90_check.py pcb`.
4. Price for 5 robots and an independent review of layout and order files.

## Open
- **3.3 V reserve.** U4 loses 0.12 V at 100 mA and 0.26 V at 200 mA (datasheet p.8). My estimate for the worst corner, stretched from
  those figures: about 3.0 V at 0.4 A and 3.15 V at 0.3 A; the module needs 3.0 V. Bluetooth only should stay below 0.3 A, Wi-Fi may not.
  SS34 for D3 gains almost nothing (0.39 V at 0.4 A on its curve). Measure 3V3 on the first board while Bluetooth sends.
- The motor bench test (requirements, section 3) must pass before any PCB is ordered.
