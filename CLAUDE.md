# Zan BeeBOT: for coding agents

Read [HANDOFF.md](HANDOFF.md) first, then [PCB/README.md](PCB/README.md) for the next step.

- Order of work set by the user: features, component types, exact models, PCB. The first three are done.
- `PCB/scripts/board.py` is the only source for parts and nets, `PCB/scripts/placement.py` for positions. Change those and rebuild;
  never edit the schematic or the generated tables by hand.
- After a change: `python PCB/scripts/90_check.py sch` and `python PCB/scripts/35_placement.py`. Both must exit 0.
- One entry in `PCB/DECISIONS.md` per decision. Do not reopen: motors (bought), no SD card, JLCPCB Economic, fee-free parts first.
- App and firmware follow `docs/ROBOT-APP-CONTRACT.md`. Change the contract first, then the types in `app/packages/*/src/types.ts`.
- Never claim Bluetooth, sound or motors work: no hardware has been tested.
