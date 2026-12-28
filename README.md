# ESP32 SuperMini KiCad Library

[![KiCad](https://img.shields.io/badge/KiCad-8.0%2B-314CB0?logo=kicad&logoColor=white)](https://www.kicad.org/)
[![FreeCAD](https://img.shields.io/badge/FreeCAD-1.0-CB333B)](https://www.freecad.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

One KiCad library for five **ESP32 SuperMini** boards: **C3, S3, C6, H2 and C5**. Each board has a schematic symbol, footprints for pin headers and for flat soldering, a 3D model that shows up on the footprint by itself, and the FreeCAD file behind it.

![The five 3D models](resources/models-overview.png)

> **Before you order a circuit board:** print [`docs/print-check-1to1.pdf`](docs/print-check-1to1.pdf) at 100 % and lay your own board on it. "SuperMini" is a shape that many makers copy, and copies differ. What is confirmed here, and what is not, is listed in [`docs/verification.md`](docs/verification.md).

## Table of Contents

- [Boards](#boards)
- [Repository Inventory](#repository-inventory)
- [Adding the library to KiCad](#adding-the-library-to-kicad)
- [Which footprint to use](#which-footprint-to-use)
- [Pinouts](#pinouts)
- [Hardware & PCB Integration Notes](#hardware--pcb-integration-notes)
- [3D models](#3d-models)
- [How accurate is it?](#how-accurate-is-it)
- [Changing or rebuilding the library](#changing-or-rebuilding-the-library)
- [Sources and credits](#sources-and-credits)
- [Security](#security)
- [Contributing](#contributing)
- [License](#license)

## Boards

| Board | Chip | Drawn from | Size (mm) | Row spacing | Pins |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **C3** | ESP32-C3FN4 | Nologo ESP32C3-SuperMini | 17.93 × 22.52 | 15.24 | 16 header |
| **S3** | ESP32-S3FH4R2 | Nologo ESP32-S3 SuperMini | 18.00 × 23.50 | 15.46 | 18 header, 20 underside pads, B+ and B- |
| **C6** | ESP32-C6FH4 | Nologo ESP32-C6 SuperMini | 18.00 × 26.04 | 15.46 | 20 header, 5 inner holes, B+ and B- |
| **H2** | ESP32-H2FH4 | Nologo / Tenstar Robot ESP32-H2 SuperMini | 18.0 × 23.5 | 15.46 | 18 header, 4 inner holes, B+ and B- |
| **C5** | ESP32-C5HF4 | NiceMCU `ESP32-C5_MINI_V1.0` | 17.78 × 27.90 | 15.24 | 18 header |

The C5 board is sold as "C5 SuperMini" but comes from another maker than the other four, with its own pin order. It is not the Waveshare ESP32-C5-Zero or the Seeed XIAO ESP32-C5. Check the underside of yours for the text `ESP32-C5_MINI_V1.0`.

## Repository Inventory

| Path | Purpose |
| :-- | :-- |
| [`symbols/ESP32-SuperMini.kicad_sym`](symbols/ESP32-SuperMini.kicad_sym) | Symbol library, 8 symbols |
| [`footprints/ESP32-SuperMini.pretty`](footprints/ESP32-SuperMini.pretty) | Footprint library, 13 footprints |
| [`3dmodels/ESP32-SuperMini.3dshapes`](3dmodels/ESP32-SuperMini.3dshapes) | STEP models of the boards and their pin headers |
| [`freecad/`](freecad) | FreeCAD source of every model |
| [`docs/pinouts.md`](docs/pinouts.md) | Pin tables with positions, power notes, and old to new pin numbers for the H2 |
| [`docs/verification.md`](docs/verification.md) | Where every number comes from, what agrees, what does not |
| [`docs/print-check-1to1.pdf`](docs/print-check-1to1.pdf) | True-size sheet to lay a real board on |
| [`scripts/`](scripts) | The data file and scripts that generate and check all of it |
| [`resources/`](resources) | Pictures |

## Adding the library to KiCad

Works with KiCad 8, 9 and 10.

1. **Get the files:** `git clone https://github.com/Zektopic/esp32-unified-supermini-kicad.git`
2. **Tell KiCad where they are:** open **Preferences → Configure Paths**, add a row named `ESP32_SUPERMINI_DIR`, and set it to the folder you just cloned. The 3D models are found through this name.
3. **Symbols:** **Preferences → Manage Symbol Libraries**, folder icon, pick `symbols/ESP32-SuperMini.kicad_sym`.
4. **Footprints:** **Preferences → Manage Footprint Libraries**, folder icon, pick the folder `footprints/ESP32-SuperMini.pretty`.

Keep the library name `ESP32-SuperMini` in both lists. The symbols already point at `ESP32-SuperMini:...` footprints, so placing a symbol brings its footprint and 3D model along.

## Which footprint to use

| Ending | Use it when | Goes with symbol |
| :-- | :-- | :-- |
| `_THT` | The module sits on 2.54 mm pin headers. Every inner hole and underside pad has a plated hole below it. | `ESP32-xx-SuperMini` |
| `_THT_Headers` | Same, header pins only. Leaves the area under the module free for tracks. S3, C6 and H2. | `ESP32-xx-SuperMini_Headers` |
| `_SMD` | The module is soldered flat by the half holes in its edge. | `ESP32-xx-SuperMini` |

![Footprints: C3 THT, S3 THT, S3 THT headers only, S3 SMD](resources/footprints.png)

## Pinouts

Full tables with positions are in [`docs/pinouts.md`](docs/pinouts.md). Pin 1 is top left with the USB connector up, and numbers run counter-clockwise.

![C3](resources/pinout-C3.png)
![S3](resources/pinout-S3.png)
![C6](resources/pinout-C6.png)
![H2](resources/pinout-H2.png)
![C5](resources/pinout-C5.png)

![Symbols](resources/symbols.png)

**Coming from [esp32-h2-supermini-kicad](https://github.com/Zektopic/esp32-h2-supermini-kicad)?** Pin numbers changed. There is an old-to-new table at the end of [`docs/pinouts.md`](docs/pinouts.md).

## Hardware & PCB Integration Notes

- **3.3 V only:** no GPIO takes 5 V, and `3V3` is the output of the regulator on the module. Do not feed it from a second regulator.
- **USB and an outside 5 V supply:** on C3, S3, C6 and H2 the `5V` pin is wired straight to the USB socket. Do not connect USB and another 5 V source at the same time, unless your board has its own protection. On the C5 a diode sits between them.
- **Battery (S3, C6, H2):** `B+` takes one lithium cell. `B-` is ground. The charger gives about 100 mA as shipped.
- **Battery and the 5V pin:** on the S3 the `5V` pin carries battery voltage when running from a battery. On the C6 and H2 it carries nothing.
- **USB data pins:** IO12 and IO13 on the C6, and IO26 and IO27 on the H2, are also the USB data lines. Using them as normal pins turns USB off.
- **Antenna:** each footprint keeps copper, tracks and vias away from the antenna on all layers. Give it more room if you can, and let that end reach the edge of your board.
- **Flat soldering:** the legs of the USB connector come through the module and end in small solder bumps. The `_SMD` footprints keep copper away there. A slot or hole in your board under those four spots lets the module sit level.
- **Electrical rules check:** `GND` is a power input, `3V3` a power output, and `5V`, `B+` and `B-` are passive. If other parts run from the `5V` pin, add a `PWR_FLAG` to that net.

## 3D models

![S3 on pin headers](resources/s3-on-headers.png)

The models carry solder joints, component names, part markings, the print on both sides, plated holes and half holes. In FreeCAD every component is its own object with its name, for example `PU2 ME6217C33 3.3 V regulator SOT-23-5`.

- **Board thickness is an estimate of 1.0 mm.** No maker publishes it. Open the model in FreeCAD, change `pcb_thickness` in the `Dimensions` sheet, and everything on top moves with it.
- **Markings are part names, not laser codes.** The real chips carry codes that change with every batch.
- **Small parts:** positions come from pictures and are good to about 0.2 mm. A few 0201 parts could be a resistor where a capacitor is drawn, or the other way round.

## How accurate is it?

| | C3 | S3 | C6 | H2 | C5 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Pin names and order | Confirmed | Confirmed | Confirmed | Confirmed | Confirmed |
| Board size | Maker's design file | Maker's drawing | Maker's drawing | Measured on pictures | Maker's drawing |
| Row spacing | Maker's design file | Measured on pictures | Measured on pictures | Measured on pictures | Measured on pictures |
| Inner holes and pads | none | Measured on pictures | Measured on pictures | Measured on pictures | none |
| Board thickness | Estimate | Estimate | Estimate | Estimate | Estimate |

"Confirmed" means at least the circuit diagram and one more independent source agree. None of this was checked with a calliper on a real board. The way of measuring was tested on the C3, where the maker's own design file gives the true answer: row spacing and first pin came within 0.01 mm. The full record is in [`docs/verification.md`](docs/verification.md).

## Changing or rebuilding the library

All numbers live in [`scripts/boards.py`](scripts/boards.py). Change one there, then run:

```bash
python3 scripts/gen_kicad.py          # symbols and footprints
python3 scripts/make_docs.py          # pin tables
python3 scripts/make_print_sheet.py   # print sheet, needs reportlab
freecad scripts/build_models.py       # FreeCAD files and STEP models
python3 scripts/verify.py             # independent check of the files
freecadcmd scripts/verify.py          # the same, plus the 3D models against the pads
```

## Sources and credits

Board data comes from the makers (Nologo / NologoTech, NiceMCU / ICBbuy), Tinytronics, Espressif, and the CircuitPython and Arduino ESP32 projects. The drawings and models here were made from scratch. Files by others were used for comparison only and are not included:

- GrabCAD: *ESP32-C6 SuperMini* and *ESP32-H2 SuperMini* by Ben Cooney (CC BY-NC 4.0), *ESP32 S3 Super Mini* by NHUT LE, *ESP32 C3 Super Mini* shared by Daniel Forero.
- SnapEDA / SnapMagic: *ESP32-C3 SuperMini*.
- [9veedz/esp32s3supermini](https://github.com/9veedz/esp32s3supermini) (MIT).

Product names belong to their owners. This project is not affiliated with any of them.

## Security

See [`SECURITY.md`](SECURITY.md) for supported versions and private vulnerability reporting.

## Contributing

Issues and pull requests are welcome. Calliper measurements are the most useful thing you can send. Please give the board's maker, a photo of both sides, and width, length, row spacing and thickness.

## License

This project is licensed under the **MIT License**, see [`LICENSE`](LICENSE).
