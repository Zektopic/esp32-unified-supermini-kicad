#!/usr/bin/env python3
"""docs/pinouts.md from boards.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boards import BOARDS, J2, J2_USE, pins
from gen_kicad import pin_name, ROOT
WHERE = {"header": "Header", "hole": "Inner hole", "pad": "Underside pad", "batt": "Underside battery pad"}
TYPE = {"bidirectional": "Bidirectional", "power_in": "Power input", "power_out": "Power output", "passive": "Passive", "input": "Input"}
o = ["# Pin tables", "", "Generated from `scripts/boards.py` with `python3 scripts/make_docs.py`.", "",
     "The board is seen from the top with the USB connector up. Pin 1 is top left. Numbers run down the left row, then up the right row, then through the inner holes and underside pads.",
     "Positions are in mm: x from the centre line, positive to the right, and y from the USB edge of the board. *Strapping* pins are read by the chip at reset, so do not let your circuit pull them the wrong way at power-up.", ""]
for k, b in BOARDS.items():
    n = len(b["left"]); o += ["## %s" % b["title"], "", "Drawn from: %s, chip %s." % (b["maker"], b["soc"]), "", "![%s pinout](../resources/pinout-%s.png)" % (b["chip"], k), "",
                              "| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |", "| --: | :-- | --: | :-- | :-- | --: | --: | :-- |"]
    for num, p, x, y, kind in pins(b):
        w = WHERE[kind] + ((", left" if x < 0 else ", right") if kind == "header" else "")
        o.append("| %s | `%s` | %s | %s | %s | %.2f | %.2f | %s |" % (num, pin_name(p), "" if p[1] is None else p[1], TYPE[p[2]], w, x, y, p[3]))
    if b.get("maker_pins"): o += ["", "**Numbering:** pin numbers here follow the rest of this library. " + b["maker_pins"]]
    o += ["", "**Power:**" if k != "S31" else "**Power and special pins:**", ""] + ["- " + t for t in b["notes_power"]] + [""]
    if k == "S31":
        o += ["### 40-pin connector J2", "", "This connector is on the top side of the module and is not part of the symbol. It is a G-Switch GT-B0401FSV08-40B1101 with 0.4 mm pitch. Odd pins are on the chip side, even pins on the USB side, and pin 1 is at the end marked with a dot.", "",
              "| Pin | Signal | Waveshare use | Pin | Signal | Waveshare use |", "| --: | :-- | :-- | --: | :-- | :-- |"]
        o += ["| %d | `%s` | %s | %d | `%s` | %s |" % (i + 1, J2[i], J2_USE.get(J2[i], ""), i + 2, J2[i + 1], J2_USE.get(J2[i + 1], "")) for i in range(0, 40, 2)] + [""]
old = "IO9 IO10 IO11 IO12 IO13 IO14 3V3 GND 5V IO22 IO8 IO5 IO4 IO3 IO2 IO1 IO0 IO23 IO24 IO25 IO27 IO26 B+ B-".split()
new = {p[0]: num for num, p, *_ in pins(BOARDS["H2"])}
o += ["## Moving a design over from esp32-h2-supermini-kicad", "", "The H2 symbol here numbers its pins differently from the older H2-only library. Swap symbol and footprint together, and check the nets by name.", "",
      "| Signal | Old pin | New pin |", "| :-- | --: | --: |"] + ["| `%s` | %d | %s |" % (s, i + 1, new[s]) for i, s in enumerate(old)] + [""]
open(ROOT + "/docs/pinouts.md", "w").write("\n".join(o)); print("docs/pinouts.md")
