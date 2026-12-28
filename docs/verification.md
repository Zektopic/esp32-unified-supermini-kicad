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
| W1 | Waveshare S31-Zero product page: dimension picture, pin pictures, photos of both sides, `https://www.waveshare.com/esp32-s31-zero.htm` | S31-Zero |
| W2 | Waveshare design files: circuit diagram with assembly drawing, Altium footprint, `https://github.com/waveshareteam/ESP32-S31-Zero` (commit 8feb078) | S31-Zero |
| W3 | Waveshare documentation, `https://docs.waveshare.com/ESP32-S31-Zero`, and Fritzing part, `https://github.com/waveshareteam/Fritzing-Parts` | S31-Zero |
| CP | CircuitPython board files, `https://github.com/adafruit/circuitpython` (makergo_esp32c3_supermini, makergo_esp32c6_supermini, generic_esp32s3_supermini, generic_esp32c5_mini) | Pins |
| AR | Arduino core for ESP32, `https://github.com/espressif/arduino-esp32` (makergo_c3_supermini, nologo_esp32c3_super_mini, makergo_c6_supermini) | Pins |
| E1 | Espressif ESP-IDF GPIO pages and Hardware Design Guidelines for each chip | ADC channels, USB, strapping pins |
| E2 | Espressif ESP32-S31 datasheet v0.6 (preliminary) and Hardware Design Guidelines | S31 analog channels, strapping, USB, chip size |
| G1 | GrabCAD models (C3, S3, C6, H2), SnapEDA C3, 9veedz S3 footprint, the older esp32-h2-supermini-kicad | Comparison only |

## Pin names and order

| Board | Circuit diagram | Printed labels | Software | Other | Result |
| :-- | :-- | :-- | :-- | :-- | :-- |
| C3 | N1 | N1, P1 | CP, AR | N2 nets, SnapEDA | All 16 agree |
| S3 | N3 | N3, P1 (top) | CP | 9veedz | All 40 agree |
| C6 | T1 | T1, P1 | AR; CP differs | | All 27 agree, except the TX/RX note below |
| H2 | T2 | T2, P1 | none exists | older H2 library | All 24 agree |
| C5 | I1 | I1, P1 | CP | | All 18 agree, except the TX note below |
| S31-Zero | W2 | W1 photos | none exists yet | W3 page and Fritzing part, W1 pin picture | All 18 edge pins, both USB pads and all 40 connector pins agree, except the ADC note below |

### Where sources disagree

| Board | Disagreement | Used | Why |
| :-- | :-- | :-- | :-- |
| C6 | CircuitPython has TX on GPIO17 and RX on GPIO16 | TX = 16, RX = 17 | The circuit diagram, the Arduino core and Espressif's default UART0 pins say 16/17, and the underside of the board prints `16` at the pin that the top calls `TX` |
| C5 | The ICBbuy pin picture has TX on IO14 | TX = GPIO11 | The circuit diagram and pin table on the same page say 11, and CircuitPython states that 11 is right and the pictures are wrong. IO14 is USB D+ |
| S3 | The Nologo page text gives the C3's length, 22.52 mm | 23.50 mm | The dimension drawing on that page says 23.50 and the pictures measure 23.5 |
| S31-Zero | Waveshare's pin picture calls GPIO49 `ADC1_3N` and GPIO48 `ADC1_3P` | GPIO48 = N, GPIO49 = P | Waveshare's own circuit diagram and documentation table say so, and so do Espressif's datasheet and design guidelines |
| S31-Zero | Waveshare's circuit diagram and Altium footprint count the pins from TX (1) to 5V (18), their documentation table counts each side from the top | Pin 1 = 5V, counter-clockwise | Same rule as the rest of this library. The order of the signals is the same everywhere |
| S31-Zero | The circuit diagram marks C11 and TVS2, and R7 and R29, as not fitted and C9 as fitted | As on the photos | The maker's photos show the first four in place and C9 empty. This only affects the 3D model |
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

| Value (mm) | C3 | S3 | C6 | H2 | C5 | S31-Zero |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Width | 17.93 **A** | 18.00 **A** | 18.00 **A** | 18.0 **B** | 17.78 **A** | 18.00 **A** |
| Length | 22.52 **A** | 23.50 **A** | 26.04 **A** | 23.5 **B** | 27.90 **A** | 28.00 **A** |
| Row spacing | 15.24 **A** | 15.46 **B** | 15.46 **B** | 15.46 **B** | 15.24 **B** | 15.24 **A** |
| First pin to USB edge | 1.55 **A** | 1.59 **B** | 1.59 **B** | 1.59 **B** | 1.49 **B** | 1.59 **A** |
| Pin pitch | 2.54 **A** | 2.54 **A** | 2.54 **A** | 2.54 **B** | 2.54 **B** | 2.54 **A** |
| Header hole | 0.914 **A** | 0.9 **C** | 0.9 **C** | 0.9 **C** | 1.0 **C** | 0.9 **A** |
| Inner holes, underside pads | none | ±0.1 **C** | ±0.1 **B** | ±0.1 **B** | none | ±0.05 **A** |
| Board thickness | 1.0 **C** | 1.0 **C** | 1.0 **C** | 1.0 **C** | 1.0 **C** | 1.6 **C** |
| USB connector past the edge | 1.4 **C** | 1.6 **C** | 1.6 **C** | 1.5 **C** | 1.5 **C** | 1.2 **B** |

The C3 is quoted as 18.00 mm wide everywhere, including the maker's own drawing. The design file says 17.932.

### The S31-Zero

| Value (mm) | Dimension picture (W1) | Altium footprint (W2) | Fritzing part (W3) | Used |
| :-- | --: | --: | --: | --: |
| Width × length | 18.00 × 28.00 | 18.00 × 28.00 | 18.00 × 28.00 | 18.00 × 28.00 |
| Corner radius | 1.00 | 1.00 | 1.00 | 1.00 |
| Row spacing | | 15.24 | 15.24 | 15.24 |
| First pin to USB edge | 1.59 | 1.59 | 1.59 | 1.59 |
| Header hole | | 0.90 | | 0.90 |
| Mounting hole, from right edge / antenna edge | 1.60 wide, 4.74 / 4.66 | | | same, and the assembly drawing agrees |
| USB host pads, from left edge / USB edge | 5.80 / 7.71 and 10.25 | | | same, and the assembly drawing agrees |

- **Cutout for flat soldering:** 12.6 × 21.7 mm. It clears every underside part of the model by at least 0.3 mm and stays 0.5 mm away from the pads.
- **Thickness, 1.6 mm:** worked out from two product photos. The camera position was calculated from six known points on the board, then the visible edge and the wall of the mounting hole were measured. The results lie between 1.4 and 1.7 mm. The nearest usual board thickness is 1.6 mm. **C**
- **Part heights** (40-pin connector 0.8, buttons 0.45 with a 0.1 mm knob, diode 1.0, coil 1.0, flash 0.75 mm) are usual values for the package or from the part listing. **C**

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

No maker publishes the thickness. For the S31-Zero see above. For the SuperMinis, two other open projects assume 1.0 mm, and a hobby model of the H2 uses about 1.2 mm. ICBbuy gives 4 mm total height for the C5, which fits a board of about 0.8 to 1.0 mm under a 3.16 mm high connector. The models use 1.0 mm, in one cell of the `Dimensions` sheet. **Allow for up to 1.6 mm in a tight case until you have measured your board.** Button height (2.0 mm) and part heights are usual values for the package, not measured.

## Parts in the 3D models

- Which parts are on the board, and their values, come from the circuit diagrams. Positions come from the maker's pictures and were overlaid on photos.
- Small capacitors and resistors on the SuperMinis carry no part number in the model, because no source says which is which. On the S31-Zero every part has its own number and value, and its position comes from the assembly drawing in Waveshare's PDF (within about 0.05 mm).
- The Espressif, GigaDevice and Waveshare logos are left out, because they are trademarks. Names are shown as plain text.
- The two outer antenna matching parts are drawn as empty pads on the S3, C6 and H2, as on the photos.
- On the C6 and H2, the diagram has a battery diode and a USB diode. The SOT-23 part is taken as the battery diode by elimination. **C**
- The schematics give the button as 0.6 mm high on the S3. Photos show a taller one, so 2.0 mm is used. **C**

## Checks that were run

| Check | Result |
| :-- | :-- |
| `scripts/verify.py`: symbols, footprints and a pin and position table typed in a second time from the pictures, compared pin by pin. It does not read the data file that made them | 6,343 checks, no mismatch |
| The same script in FreeCAD: outline, every header hole, half hole and inner hole of each STEP model against its pads, and the header pins against the holes | 1,064 more checks, no mismatch |
| S31-Zero pins and positions compared by script with the Fritzing part, the Altium footprint, the circuit diagram and the documentation table | 219 comparisons, all agree |
| KiCad 10.0.9 electrical rules check, all 10 symbols on one sheet | 0 errors, 0 warnings |
| KiCad 10.0.9 design rules check, all 16 footprints on one board with ground planes on both sides, with the S31-Zero cutout made | 0 errors, 0 warnings, nothing unconnected |
| KiCad 8.0.9 opens every symbol and footprint | Yes |
| FreeCAD geometry check of every part | All valid |
| Models overlaid on the source pictures, both sides | Parts, holes and lettering line up |
| Print sheet scale | 100 mm bars measure 100.0 mm in the PDF |

A fault found and fixed on the way: hole 23 of the C6 sat only 0.01 mm from the copper of pin 8, so header pads were narrowed on all boards.

## What a calliper would settle

1. Row spacing of an S3, C6 or H2: 15.46 or 15.24.
2. Thickness of any board, the S31-Zero included.
3. Length and width of the H2.

The print sheet has a table for these numbers.
