# SOURCING.md — first price search (2026-12-25)

> **History only.** The final choices are in [PARTS-VERIFICATION.md](PARTS-VERIFICATION.md) and [WIRING-PLAN.md](WIRING-PLAN.md) section 6.
> The whole fee-free JLCPCB list of 2026-12-25: [jlc-fee-free-parts.csv](jlc-fee-free-parts.csv).
>
> Leads, not final choices. Local prices come from search-result pages; product pages, quantities and datasheets are not checked yet.
> "With fee" = part price + $3.09 ÷ 5 robots. ৳123 = $1.

| Block | Fee-free at JLCPCB | Bangladeshi shops | JLCPCB with fee, per robot |
|---|---|---|---|
| Microcontroller | none | **ESP32-S3-WROOM-1-N8R2 bare, SMDPicker ৳475, in stock**. N16R8 bare at BDTronics, price not read | N16 C2913199 ≈ $5.04 (৳620) |
| Audio memory | **W25Q128JVSIQ C97521 Basic $2.08** | — | — |
| Voltage regulator | **TPS54331DR C9865 Preferred $0.28** | TPS54202DDCR, SMDPicker ৳17.60 | — |
| Power inductor | none can carry the current | not searched yet | — |
| Motor driver | transistors only: AO3400A C20917, AO3401A C15127 | no bare chip found. DRV8833 module, RoboticsBD ৳150 | HR8833MTER C128666 ≈ $0.98 (৳120) |
| Amplifier | none | MAX98357A module, Dunia ৳380. PAM8403 board, Dunia ৳33.50 (needs analog input) | NS4168 C910588 ≈ $1.19 (৳146) |
| 2-cell charger | none (1-cell only) | 2S Type-C board, RoboticsBD ৳150; 15 W board, Electronics.com.bd ৳175. Balancing not confirmed | IP2326 C2832094 ≈ $1.12 (৳138) |
| Pack protection | HJ8205 transistors C20069150 | 2S 20 A board, RoboticsBD ৳125 | HY2120-CB C116509 ≈ $0.87 (৳107) |
| USB-C socket | none | 16-pin, SMDPicker ৳11, or the TYPE-C-31-M-12 left from the GNSS project | — |
| Slide switch | none | MSK12C02G15-B, SMDPicker ৳11. Rated 0.1 A, so only for an enable signal | — |
| Buttons | **TS-1187A C318884 Basic $0.02** | — | — |
| Eyes | red C84256, green C2297, Basic | WS2812B 5050, SMDPicker ৳7 | — |
| Battery plug | none | XH male, Dunia ৳5.80 | — |
| Microphone | none | INMP441-compatible module, RoboticsBD ৳244 | JLCPCB chips out of stock |
