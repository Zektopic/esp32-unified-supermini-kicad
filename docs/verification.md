# Verification record

Checked in December 2026. This page says where each value comes from, which sources agree, which do not, and which value was used. **No real board was in hand and nothing has been manufactured from these files yet.**

## How far to trust it

| Grade | Meaning |
| :-- | :-- |
| **A** | Read from the maker's own design file or dimension drawing |
| **B** | Measured on pictures, and at least two different pictures agree |
| **C** | One source only, or an estimate. A calliper settles it |

## Sources

| Id | Source | Used for |
| :-- | :-- | :-- |
| N1 | Nologo C3 page: circuit diagram, pin picture, dimension drawing, `https://www.nologo.tech/en/product/esp32/esp32c3SuperMini/esp32C3SuperMini.html` | C3 |
| N2 | NologoTech design file `Super Mini-ESP32C3-外形.PcbDoc`, `https://github.com/NologoTech/ESP32C3-Supermini` (commit bb8a46d). Header holes, nets and outline | C3 |
| N3 | Nologo S3 page: circuit diagram, pin picture, dimension drawing, `https://www.nologo.tech/product/esp32/esp32s3/esp32s3supermini/esp32S3SuperMini.html` | S3 |
| T1 | Tinytronics C6 page: maker's circuit diagram, pin picture, dimension drawing, `https://www.tinytronics.nl/en/development-boards/microcontroller-boards/with-wi-fi/esp32-c6-supermini-development-board` | C6 |
| T2 | Tinytronics H2 page: maker's circuit diagram, pin picture, `https://www.tinytronics.nl/en/development-boards/microcontroller-boards/with-bluetooth/esp32-h2-supermini-development-board` | H2 |
| I1 | ICBbuy wiki: circuit diagram, pin table, dimension drawing, `https://wiki.icbbuy.com/doku.php?id=developmentboard:esp32-c5mini` | C5 |
| P1 | Photos of real boards: Tenstar H2 both sides, C6 both sides, S3 top, C3 top, C5 both sides (seller pictures and circuitpython.org) | Printed labels, positions, parts |
| CP | CircuitPython board files, `https://github.com/adafruit/circuitpython` (makergo_esp32c3_supermini, makergo_esp32c6_supermini, generic_esp32s3_supermini, generic_esp32c5_mini) | Pins |
| AR | Arduino core for ESP32, `https://github.com/espressif/arduino-esp32` (makergo_c3_supermini, nologo_esp32c3_super_mini, makergo_c6_supermini) | Pins |
| E1 | Espressif ESP-IDF GPIO pages and Hardware Design Guidelines for each chip | ADC channels, USB, strapping pins |
| G1 | GrabCAD models (C3, S3, C6, H2), SnapEDA C3, 9veedz S3 footprint, the older esp32-h2-supermini-kicad | Comparison only |

## Pin names and order

| Board | Circuit diagram | Printed labels | Software | Other | Result |
| :-- | :-- | :-- | :-- | :-- | :-- |
| C3 | N1 | N1, P1 | CP, AR | N2 nets, SnapEDA | All 16 agree |
| S3 | N3 | N3, P1 (top) | CP | 9veedz | All 40 agree |
| C6 | T1 | T1, P1 | AR; CP differs | | All 27 agree, except the TX/RX note below |
| H2 | T2 | T2, P1 | none exists | older H2 library | All 24 agree |
| C5 | I1 | I1, P1 | CP | | All 18 agree, except the TX note below |

### Where sources disagree

| Board | Disagreement | Used | Why |
| :-- | :-- | :-- | :-- |
| C6 | CircuitPython has TX on GPIO17 and RX on GPIO16 | TX = 16, RX = 17 | The circuit diagram, the Arduino core and Espressif's default UART0 pins say 16/17, and the underside of the board prints `16` at the pin that the top calls `TX` |
| C5 | The ICBbuy pin picture has TX on IO14 | TX = GPIO11 | The circuit diagram and pin table on the same page say 11, and CircuitPython states that 11 is right and the pictures are wrong. IO14 is USB D+ |
| S3 | The Nologo page text gives the C3's length, 22.52 mm | 23.50 mm | The dimension drawing on that page says 23.50 and the pictures measure 23.5 |
| H2 | The older H2 library gives B+ and B- the second names IO19 and IO20 | No second names | The circuit diagram shows them as battery pads. IO19 and IO20 belong to the flash inside the chip |

## Sizes

Holes were located in the pictures as the centre of each round opening, over all pins, and photos taken at an angle were straightened first.

**Test of the method.** The C3 design file (N2) turned up after the C3 had been measured on pictures:

| C3 value | Measured on pictures | Maker's design file |
| :-- | --: | --: |
| Row spacing | 15.23 | 15.240 |
| First pin to USB edge | 1.55 | 1.549 |
| Last pin to antenna edge | 3.19 | 3.192 |

### Used values

| Value (mm) | C3 | S3 | C6 | H2 | C5 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Width | 17.93 **A** | 18.00 **A** | 18.00 **A** | 18.0 **B** | 17.78 **A** |
| Length | 22.52 **A** | 23.50 **A** | 26.04 **A** | 23.5 **B** | 27.90 **A** |
| Row spacing | 15.24 **A** | 15.46 **B** | 15.46 **B** | 15.46 **B** | 15.24 **B** |
| First pin to USB edge | 1.55 **A** | 1.59 **B** | 1.59 **B** | 1.59 **B** | 1.49 **B** |
| Pin pitch | 2.54 **A** | 2.54 **A** | 2.54 **A** | 2.54 **B** | 2.54 **B** |
| Header hole | 0.914 **A** | 0.9 **C** | 0.9 **C** | 0.9 **C** | 1.0 **C** |
| Inner holes, underside pads | none | ±0.1 **C** | ±0.1 **B** | ±0.1 **B** | none |
| Board thickness | 1.0 **C** | 1.0 **C** | 1.0 **C** | 1.0 **C** | 1.0 **C** |
| USB connector past the edge | 1.4 **C** | 1.6 **C** | 1.6 **C** | 1.5 **C** | 1.5 **C** |

The C3 is quoted as 18.00 mm wide everywhere, including the maker's own drawing. The design file says 17.932.

### Row spacing of the S3, C6 and H2

This is the one size where published files disagree.

| Source | S3 | C6 | H2 |
| :-- | --: | --: | --: |
| Maker's picture, top | 15.46 | 15.49 | 15.49 |
| Maker's picture, underside or second picture | 15.47 | 15.47 | |
| Photo of a real board | 15.4 to 15.7 | 15.5 to 15.6 | 15.43 to 15.47 |
| Hobby models (GrabCAD, 9veedz) | 15.24 | | 15.24 |
| Older H2 library | | | 15.34 |

**Used: 15.46**, which is also 18.00 mm less one pin pitch, so the half holes sit exactly on the board edge. If a board turns out to be 15.24, each row is off by 0.11 mm. Header pins still go in, because the holes in the `_THT` footprints are 1.0 mm for a 0.64 mm pin, and the `_SMD` pads are long enough to take it.

### Other lengths found and not used

- C6: 25.56, 26, 22.5, 25 and 27 mm on shop pages. The maker's drawing says 26.04.
- H2: 24 × 18 (Tinytronics), 24 × 18.4 (espboards.dev), 23.6 × 18 (Tenstar). Pictures measure 23.45 and 23.6. No maker drawing was found.
- C5: the ICBbuy page text says 17.5 × 28, its drawing says 17.78 × 27.90.

### Board thickness and height

No maker publishes the thickness. Two other open projects assume 1.0 mm, and a hobby model of the H2 uses about 1.2 mm. ICBbuy gives 4 mm total height for the C5, which fits a board of about 0.8 to 1.0 mm under a 3.16 mm high connector. The models use 1.0 mm, in one cell of the `Dimensions` sheet. **Allow for up to 1.6 mm in a tight case until you have measured your board.** Button height (2.0 mm) and part heights are usual values for the package, not measured.

## Parts in the 3D models

- Which parts are on the board, and their values, come from the circuit diagrams. Positions come from the maker's pictures and were overlaid on photos.
- Small capacitors and resistors carry no part number in the model, because no source says which is which.
- The two outer antenna matching parts are drawn as empty pads on the S3, C6 and H2, as on the photos.
- On the C6 and H2, the diagram has a battery diode and a USB diode. The SOT-23 part is taken as the battery diode by elimination. **C**
- The schematics give the button as 0.6 mm high on the S3. Photos show a taller one, so 2.0 mm is used. **C**

## Checks that were run

| Check | Result |
| :-- | :-- |
| `scripts/verify.py`: symbols, footprints and a pin and position table typed in a second time from the pictures, compared pin by pin. It does not read the data file that made them | 5,489 checks, no mismatch |
| The same script in FreeCAD: outline, every header hole, half hole and inner hole of each STEP model against its pads, and the header pins against the holes | 678 more checks, no mismatch |
| KiCad 10.0.9 electrical rules check, all 8 symbols on one sheet | 0 errors, 0 warnings |
| KiCad 10.0.9 design rules check, all 13 footprints on one board with ground planes on both sides | 0 errors, 0 warnings, nothing unconnected |
| KiCad 8.0.9 opens every symbol and footprint | Yes |
| FreeCAD geometry check of every part | All valid |
| Models overlaid on the source pictures, both sides | Parts, holes and lettering line up |
| Print sheet scale | 100 mm bars measure 100.0 mm in the PDF |

A fault found and fixed on the way: hole 23 of the C6 sat only 0.01 mm from the copper of pin 8, so header pads were narrowed on all boards.

## What a calliper would settle

1. Row spacing of an S3, C6 or H2: 15.46 or 15.24.
2. Thickness of any board.
3. Length and width of the H2.

The print sheet has a table for these numbers.
