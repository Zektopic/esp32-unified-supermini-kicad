"""Single source of truth for the boards in this library: five ESP32 SuperMinis and the Waveshare ESP32-S31-Zero.

Everything (symbols, footprints, FreeCAD/STEP models, pin tables, print sheet)
is generated from this file, so a corrected measurement only has to be changed here.

Board frame, all sizes in mm:
  * board seen from the top (component side) with the USB-C connector pointing up
  * x: 0 = centre line, positive to the right (the 5V side on the SuperMinis, the TX side on the ESP32-S31-Zero)
  * y: 0 = USB edge of the board, positive towards the antenna
  * rotations are counter-clockwise, seen from the top

Pin numbers run counter-clockwise from the top left pin, like an IC:
left row downwards, then right row upwards. Inner holes and underside pads follow.

Pin tuple: (name, GPIO number or None, electrical type, note)
Component tuple: (kind, x, y, rotation, label, marking)

Only the ESP32-S31-Zero uses these extra keys:
  partsb       parts on the underside; x and y still seen from the top, rotation as read from the underside
  lines/dots   silkscreen lines (x1, y1, x2, y2, width) and dots (x, y, radius); linesb/dotsb for the underside
  rings        silkscreen circles (x, y, radius, width), printed on both sides
  radius       corner radius of the board, holes = plain mounting holes (x, y, radius)
  land         size of the round and the straight part of an edge pad
  cutout       area with parts below the module (x half width, y from, y to) that a flat-soldered module needs free
"""

import math

PITCH = 2.54


def _pins_header(b):
    """[(number, (name, gpio, type, note), x, y)] for the two header rows."""
    n = len(b["left"])
    out = []
    for i, p in enumerate(b["left"]):
        out.append((str(i + 1), p, -b["row"] / 2, b["y1"] + i * PITCH))
    for i, p in enumerate(reversed(b["right"])):
        out.append((str(n + 1 + i), p, b["row"] / 2, b["y1"] + (n - 1 - i) * PITCH))
    return out


def pins(b):
    """All pins: (number, (name, gpio, type, note), x, y, kind) with kind header|hole|pad|batt."""
    out = [(n, p, x, y, "header") for n, p, x, y in _pins_header(b)]
    k = len(out)
    for p, x, y, kind in b["inner"]:
        k += 1
        out.append((str(k), p, x, y, kind))
    return out


IO, PI, PO, PA, IN = "bidirectional", "power_in", "power_out", "passive", "input"


def io(n, note="", name=None):
    return (name or "IO%d" % n, n, IO, note)


V5 = ("5V", None, PA, "USB VBUS")
GND = ("GND", None, PI, "Ground")
V33 = ("3V3", None, PO, "3.3 V regulator output")


# ---------------------------------------------------------------- pixel -> mm
def _t_c3(px, py): return ((px - 391.5) / 40.02, (py - 119) / 40.17)
def _t_c3b(px, py): return (-(px - 496.9) / 47.23, (py - 174.3) / 47.23 + 1.549)
def _t_s3(px, py): return (9 - (py - 69) / 46.17, (px - 125.5) / 46.23)
def _t_s3b(px, py): return (-(px - 474.7) / 43.29, (py - 210.3) / 43.29 + 1.59)
def _t_c6(px, py): return ((px - 466.5) / 42.39, (py - 143) / 42.43)
def _t_c6b(px, py): return (-(px - 502.5) * 2 / 91.7, (py - 91.7) / 45.87)   # rectified back photo
def _t_h2(px, py): return ((px - 570.5) / 59.18, (py - 127.3) / 59.55)
def _t_h2b(px, py): return (-(px - 568.5) / 57.8, (py - 130.6) / 59.4)
def _t_c5(px, py): return ((py - 395.5) / 37.5, (1087 - px) / 37.6)
def _t_c5b(px, py): return (-(px - 1505) / 45.87, (py - 91.7) / 45.87)          # rectified back photo


def _place(t, items, turn=0):
    out = []
    for it in items:
        kind, px, py, rot = it[:4]
        x, y = t(px, py)
        out.append((kind, round(x, 2), round(y, 2), rot + turn, it[4] if len(it) > 4 else "", it[5] if len(it) > 5 else ""))
    return out


# text tuple: (string, x, y, rotation, capital height); rotation as read from that side
def _texts(t, items, turn=0):
    return [(s, round(t(px, py)[0], 2), round(t(px, py)[1], 2), r + turn, h) for s, px, py, r, h in items]


BOARDS = {}

# ================================================================== ESP32-C3
BOARDS["C3"] = dict(
    chip="ESP32-C3", soc="ESP32-C3FN4", maker="Nologo (NologoTech) ESP32C3-SuperMini",
    W=17.932, L=22.521, nominal="18.00 x 22.52", row=15.24, y1=1.549, hole=0.914, edge_off=1.27,
    usb_slot=1.17,
    left=[io(5, "ADC2_CH0"), io(6), io(7), io(8, "Strapping; blue LED, active low"),
          io(9, "Strapping; BOOT button"), io(10), io(20, "UART0 RX"), io(21, "UART0 TX")],
    right=[V5, GND, V33, io(4, "ADC1_CH4"), io(3, "ADC1_CH3"), io(2, "Strapping; ADC1_CH2"), io(1, "ADC1_CH1"), io(0, "ADC1_CH0")],
    inner=[],
    ant=dict(size=(7.0, 2.0, 0.8), color="red", text="C3"),
    parts=_place(_t_c3, [
        ("QFN32_5x5_P0.5", 421, 700, 135, "U1 ESP32-C3FN4", "ESP32-C3|FN4"),
        ("ANT", 390, 972, 0, "A1 2.4 GHz chip antenna", "C3"),
        ("BTN", 280, 470, 0, "K1 BOOT button", ""), ("BTN", 500, 470, 0, "K2 RST button", ""),
        ("SOD323", 150, 193, 90, "PD1 BAT60 diode SOD-323", "BAT60"),
        ("SOT235", 182, 635, 0, "PU1 ME6211 3.3 V regulator SOT-23-5", "ME6211"),
        ("XTAL3225", 216, 825, 0, "CY1 40 MHz crystal", "40.000"),
        ("LEDR", 152, 327, 90, "CD1 PWR LED red", ""), ("LEDB", 575, 565, 0, "CD2 IO8 LED blue", ""),
        ("C0402", 157, 547, 0, "PC1 10uF"), ("C0402", 157, 719, 0, "PC2 10uF"), ("C0402", 587, 831, 90, "UC4 10uF"),
        ("R0201", 153, 278, 0), ("R0201", 619, 219, 0), ("R0201", 619, 242, 0), ("C0201", 160, 744, 0),
        ("C0201", 316, 558, 90), ("C0201", 339, 558, 90), ("C0201", 379, 530, 90), ("C0201", 401, 530, 90),
        ("R0201", 505, 565, 90), ("R0201", 527, 565, 90), ("R0201", 624, 565, 90),
        ("C0201", 629, 676, 90), ("R0201", 652, 676, 90), ("R0201", 652, 722, 90),
        ("R0201", 265, 740, 0), ("R0201", 265, 760, 0), ("C0201", 300, 802, 90), ("C0201", 135, 824, 90),
        ("C0201", 360, 854, 90), ("C0201", 456, 854, 45), ("R0201", 484, 866, -45), ("C0201", 512, 888, 0),
        ("C0201", 537, 829, 90), ("C0201", 559, 829, 90)]),
    silk=_texts(_t_c3, [("5V", 624, 181, 0, .8), ("G", 625, 284, 0, .8), ("3.3", 625, 385, 0, .8), ("PWR", 155, 380, 0, .48),
                        ("BOOT", 149, 470, 90, .65), ("RST", 635, 470, 90, .65), ("IO8", 576, 599, 0, .6),
                        ("21", 65, 958, 0, .85), ("0", 723, 958, 0, .85)]),
    silkb=_texts(_t_c3b, [(s, 211, 174 + 120.1 * i, 0, .8) for i, s in enumerate(["5V", "G", "3.3", "4", "3", "2", "1", "0"])]
                 + [(s, 778, 174 + 120.1 * i, 0, .8) for i, s in enumerate(["5", "6", "7", "8", "9", "10", "20", "21"])]),
    boxb=[("ESP32-C3", 0.02, 14.38, 8.02, 1.5, 1.0), ("Super Mini", 0.02, 16.87, 8.02, 2.5, 1.0)],
    gear=(0.02, 8.13, 3.5, 0),
    notes_power=["5V is wired straight to USB VBUS; a diode then feeds the regulator.",
                 "No battery pads and no charger on this board."],
)

# ================================================================== ESP32-S3
BOARDS["S3"] = dict(
    chip="ESP32-S3", soc="ESP32-S3FH4R2", maker="Nologo (NologoTech) ESP32-S3 SuperMini",
    W=18.0, L=23.5, nominal="18.00 x 23.50", row=15.46, y1=1.59, hole=0.914, edge_off=1.27,
    usb_slot=0.98,
    left=[io(43, "UART0 TX; labelled TX"), io(44, "UART0 RX; labelled RX"), io(1, "ADC1_CH0"), io(2, "ADC1_CH1"),
          io(3, "Strapping; ADC1_CH2"), io(4, "ADC1_CH3"), io(5, "ADC1_CH4"), io(6, "ADC1_CH5"), io(7, "ADC1_CH6")],
    right=[V5, GND, V33, io(13, "ADC2_CH2"), io(12, "ADC2_CH1"), io(11, "ADC2_CH0"), io(10, "ADC1_CH9"), io(9, "ADC1_CH8"), io(8, "ADC1_CH7")],
    inner=[(io(g, n), 5.46, 7.59 + 1.757 * i, "pad") for i, (g, n) in enumerate([(34, ""), (33, ""), (21, ""), (18, "ADC2_CH7"), (17, "ADC2_CH6"), (16, "ADC2_CH5"), (15, "ADC2_CH4"), (14, "ADC2_CH3")])]
        + [(io(g), 2.76, 7.59 + 1.757 * i, "pad") for i, g in enumerate([38, 37, 36, 35])]
        + [(io(g, n), -5.48, 7.59 + 1.757 * i, "pad") for i, (g, n) in enumerate([(48, "RGB LED and red LED"), (47, ""), (46, "Strapping"), (45, "Strapping"), (42, "MTMS"), (41, "MTDI"), (40, "MTDO"), (39, "MTCK")])]
        + [(("B+", None, PA, "Battery +"), 1.88, 1.71, "batt"), (("B-", None, PA, "Battery -, same net as GND"), -1.88, 1.71, "batt")],
    ant=dict(size=(7.0, 2.0, 0.8), color="red", text="C3"),
    parts=_place(_t_s3, [
        ("QFN56_7x7_P0.4", 835, 485, 135, "U1 ESP32-S3FH4R2", "ESP32-S3|FH4R2"),
        ("ANT", 1158, 598, 90, "A1 2.4 GHz chip antenna", "C3"),
        ("BTN2", 524, 695, 90, "K1 BOOT button", ""), ("BTN2", 524, 275, 90, "K2 RESET button", ""),
        ("SOD323", 352, 205, 0, "PD1 BAT60 diode SOD-323", "BAT60"),
        ("SOT235", 658, 257, 180, "TP1 TP4054 charger SOT-23-5", "TP4054"),
        ("SOT235", 662, 728, 90, "PU2 ME6217C33 3.3 V regulator SOT-23-5", "ME6217"),
        ("XTAL2016", 523, 530, 90, "CY1 40 MHz crystal", "40.000"),
        ("WS2812", 948, 222, 0, "LE1 WS2812 RGB LED", ""),
        ("LEDB", 187, 196, 0, "PD4 BAT LED blue", ""), ("LEDR", 187, 775, 0, "LED1 IO48 LED red", ""),
        ("C0603", 811, 770, 0, "PC3 22uF"), ("C0402", 758, 216, 90, "C 0402"), ("C0402", 965, 299, 0, "C 0402"),
        ("PAD0402", 911, 748, 90, "not fitted, antenna match"), ("L0402", 978, 725, 0, "L1 antenna match"), ("PAD0402", 1044, 748, 90, "not fitted, antenna match"),
        ("R0201", 254, 207, 90), ("C0201", 800, 213, 90), ("C0201", 858, 213, 90), ("C0201", 1012, 366, 0),
        ("R0201", 607, 356, 0), ("C0201", 666, 356, 0), ("R0201", 607, 386, 0), ("R0201", 519, 394, 0), ("R0201", 519, 424, 0),
        ("C0201", 519, 455, 0), ("C0201", 594, 431, 90), ("C0201", 587, 520, 90), ("C0201", 608, 571, 0), ("C0201", 594, 625, 90),
        ("C0201", 626, 625, 90), ("C0201", 669, 633, 0), ("C0201", 780, 721, 0), ("C0201", 976, 671, 0), ("C0201", 1041, 671, 0),
        ("L0201", 989, 630, 45), ("R0201", 272, 760, 90), ("R0201", 321, 760, 90), ("R0201", 370, 760, 90), ("R0201", 418, 760, 90)], turn=-90),
    silk=_texts(_t_s3, [(s, 258 + 117.5 * i, 128, 90, .6) for i, s in enumerate(["5V", "GND", "3V3", "13", "12", "11", "10", "9"])]
                + [(s, 258 + 117.5 * i, 842, 90, .6) for i, s in enumerate(["TX", "RX", "1", "2", "3", "4", "5", "6"])]
                + [("8", 1185, 170, 0, .6), ("7", 1185, 800, 0, .6), ("BAT", 187, 232, 0, .62), ("48", 187, 738, 0, .62),
                   ("RESET", 456, 243, 90, .62), ("BOOT", 456, 725, 90, .62), ("48", 1033, 222, 90, .62)], turn=-90),
    silkb=_texts(_t_s3b, [(s, 193, 208 + 110 * i, -90, .6) for i, s in enumerate(["5V", "GND", "3V3", "13", "12", "11", "10", "9", "8"])]
                 + [(s, 757, 208 + 110 * i, 90, .6) for i, s in enumerate(["TX", "RX", "1", "2", "3", "4", "5", "6", "7"])]
                 + [(str(s), 291, 470 + 76.06 * i, -90, .72) for i, s in enumerate([34, 33, 21, 18, 17, 16, 15, 14])]
                 + [(str(s), 410, 470 + 76.06 * i, -90, .72) for i, s in enumerate([38, 37, 36, 35])]
                 + [(str(s), 659, 470 + 76.06 * i, 90, .72) for i, s in enumerate([48, 47, 46, 45, 42, 41, 40, 39])]
                 + [("B+", 393, 297, 0, .75), ("B-", 556, 297, 0, .75)]),
    boxb=[("Super Mini", -0.12, 17.21, 6.88, 2.5, .87), ("ESP32-S3", -0.12, 19.74, 6.88, 2.5, .87)],
    gear=(-1.55, 10.35, 2.1, 90), jumper=(0.0, 6.02, 0, 1.78),
    notes_power=["5V is wired straight to USB VBUS and to the regulator input.",
                 "A diode runs from B+ to that same net, so 5V also carries battery voltage (about 3.4 to 4 V) when running from a battery.",
                 "TP4054 charger, 100 mA as shipped. Closing the underside jumper raises it; only for cells above 500 mAh."],
)

# ================================================================== ESP32-C6
BOARDS["C6"] = dict(
    chip="ESP32-C6", soc="ESP32-C6FH4", maker="Nologo (NologoTech) ESP32-C6 SuperMini",
    W=18.0, L=26.04, nominal="18.00 x 26.04", row=15.46, y1=1.59, hole=0.914, edge_off=1.27,
    usb_slot=0.98,
    left=[io(16, "UART0 TX; labelled TX"), io(17, "UART0 RX; labelled RX"), io(0, "ADC1_CH0"), io(1, "ADC1_CH1"), io(2, "ADC1_CH2"),
          io(3, "ADC1_CH3"), io(4, "Strapping (MTMS); ADC1_CH4"), io(5, "Strapping (MTDI); ADC1_CH5"), io(6, "MTCK; ADC1_CH6"), io(7, "MTDO")],
    right=[V5, GND, V33, io(20), io(19), io(18), io(15, "Strapping; blue LED"), io(14), io(9, "Strapping; BOOT button"), io(8, "Strapping; RGB LED")],
    inner=[(io(21), 2.61, 19.01, "hole"), (io(22), 1.80, 21.00, "hole"), (io(23), -5.87, 19.74, "hole"),
           (io(12, "USB D-"), 5.21, 21.91, "hole"), (io(13, "USB D+"), 5.21, 24.45, "hole"),
           (("B+", None, PA, "Battery +"), 1.87, 1.69, "batt"), (("B-", None, PA, "Battery -, same net as GND"), -1.87, 1.69, "batt")],
    ant=dict(size=(7.0, 2.0, 0.8), color="red", text="C3"),
    parts=_place(_t_c6, [
        ("QFN40_5x5_P0.4", 465, 791, 45, "U1 ESP32-C6FH4", "ESP32-C6|FH4"),
        ("ANT", 407, 1187, 0, "A1 2.4 GHz chip antenna", "C3"),
        ("BTN2", 276, 527, 0, "BOOT button", ""), ("BTN2", 656, 527, 0, "RST button", ""),
        ("SOD323", 715, 357, 90, "PD1 diode SOD-323", ""), ("SOT23", 258, 646, 0, "PD2 battery-side diode SOT-23", ""),
        ("SOT235", 684, 683, 0, "TP1 TP4054 charger SOT-23-5", "TP4054"),
        ("SOT235", 684, 903, 0, "U2 ME6217C33 3.3 V regulator SOT-23-5", "ME6217"),
        ("XTAL2016", 428, 526, 0, "CY1 40 MHz crystal", "40.000"),
        ("WS2812", 225, 787, 90, "LED1 WS2812 RGB LED", ""),
        ("LEDB", 200, 190, 90, "PD2 IO15 LED blue", ""), ("LEDG", 730, 190, 90, "PD4 BAT LED green", ""),
        ("C0603", 689, 1011, 0, "C5 22uF"), ("C0402", 572, 603, 0, "C 0402"), ("C0402", 679, 791, 0, "C 0402"),
        ("PAD0402", 270, 916, 0, "not fitted, antenna match"), ("L0402", 293, 978, 90, "L1 antenna match"), ("PAD0402", 271, 1040, 0, "not fitted, antenna match"),
        ("R0201", 192, 268, 90), ("R0201", 221, 268, 90), ("R0201", 213, 333, 0), ("R0201", 213, 362, 0), ("R0201", 213, 391, 0), ("R0201", 213, 420, 0),
        ("R0201", 731, 259, 90), ("R0201", 663, 455, 0), ("C0201", 722, 455, 0), ("R0201", 494, 509, 90), ("C0201", 519, 509, 90), ("C0201", 543, 509, 90),
        ("C0201", 351, 605, 90), ("C0201", 402, 593, 0), ("C0201", 586, 638, 0), ("C0201", 586, 663, 0), ("R0201", 650, 598, 0), ("R0201", 715, 598, 0),
        ("C0201", 741, 790, 90), ("C0201", 288, 750, 90), ("C0201", 341, 949, 90), ("L0201", 369, 949, 90),
        ("C0201", 398, 1018, 90), ("C0201", 422, 1018, 90), ("C0201", 447, 1018, 90)]),
    silk=_texts(_t_c6, [(s, 137, 265 + 107.9 * i, 0, .62) for i, s in enumerate(["TX", "RX", "0", "1", "2", "3", "4", "5", "6"])]
                + [(s, 794, 265 + 107.9 * i, 0, .62) for i, s in enumerate(["5V", "GND", "3V3", "20", "19", "18", "15", "14", "9"])]
                + [("7", 175, 1225, -90, .62), ("8", 760, 1225, -90, .62), ("15", 235, 190, -90, .62), ("BAT", 697, 194, -90, .62),
                   ("BOOT", 235, 457, 0, .66), ("RST", 598, 457, 0, .66), ("8", 227, 860, 0, .62), ("21", 597, 900, -90, .62), ("22", 522, 982, -90, .62),
                   ("23", 204, 1042, -90, .62), ("12", 632, 1074, -90, .62), ("13", 632, 1182, -90, .62)]),
    silkb=_texts(_t_c6b, [(s, 211, 148 + 116.5 * i, -90, .62) for i, s in enumerate(["5V", "GND", "3V3", "20", "19", "18", "15", "14", "9", "8"])]
                 + [(s, 787, 148 + 116.5 * i, 90, .62) for i, s in enumerate(["16", "17", "0", "1", "2", "3", "4", "5", "6", "7"]) if s != "5"] + [("5", 815, 908, 90, .62)]
                 + [("B+", 424, 243, 0, .75), ("B-", 598, 243, 0, .75), ("21", 440, 940, -90, .62), ("22", 482, 1033, -90, .62), ("12", 325, 1080, -90, .62),
                    ("13", 325, 1194, -90, .62), ("23", 718, 975, 90, .62)]),
    boxb=[("Super Mini", 0.0, 11.98, 6.88, 2.5, .87), ("ESP32-C6", 0.0, 14.55, 6.88, 2.5, .87)],
    gear=(0.0, 6.6, 2.35, 0), jumper=(2.95, 8.25, 90, 1.45),
    notes_power=["5V is wired straight to USB VBUS. Separate diodes from VBUS and from B+ feed the regulator, so 5V is dead when running from a battery.",
                 "TP4054 charger, 100 mA."],
)

# ================================================================== ESP32-H2
BOARDS["H2"] = dict(
    chip="ESP32-H2", soc="ESP32-H2FH4", maker="Nologo / Tenstar Robot ESP32-H2 SuperMini",
    W=18.0, L=23.5, nominal="18.0 x 23.5", row=15.46, y1=1.59, hole=0.914, edge_off=1.27,
    usb_slot=1.06,
    left=[io(24, "UART0 TX; labelled TX"), io(23, "UART0 RX; labelled RX"), io(0), io(1, "ADC1_CH0"), io(2, "ADC1_CH1"), io(3, "ADC1_CH2"),
          io(4, "ADC1_CH3"), io(5, "ADC1_CH4"), io(8, "Strapping; RGB LED")],
    right=[V5, GND, V33, io(14), io(13, "Blue LED"), io(12), io(11), io(10), io(9, "Strapping; BOOT button")],
    inner=[(io(25, "Strapping"), -0.42, 18.66, "hole"), (io(22), 1.40, 18.66, "hole"),
           (io(26, "USB D-"), -5.55, 19.37, "hole"), (io(27, "USB D+"), -5.55, 21.91, "hole"),
           (("B+", None, PA, "Battery +"), 1.86, 1.86, "batt"), (("B-", None, PA, "Battery -, same net as GND"), -1.90, 1.86, "batt")],
    ant=dict(size=(6.9, 2.0, 0.8), color="red", text="C3"),
    parts=_place(_t_h2, [
        ("QFN32_4x4_P0.4", 570, 935, 90, "U1 ESP32-H2FH4", "ESP32-H2|FH4"),
        ("ANT", 613, 1437, 0, "ANT1 2.4 GHz chip antenna", "C3"),
        ("BTN2", 303, 650, 0, "BOOT button", ""), ("BTN2", 842, 650, 0, "RST button", ""),
        ("SOD323", 920, 405, 90, "PD1 diode SOD-323", ""), ("SOT23", 284, 988, 0, "PD battery-side diode SOT-23", ""),
        ("SOT235", 870, 835, 180, "TP1 TP4054 charger SOT-23-5", "TP4054"),
        ("SOT235", 865, 1135, 0, "U2 ME6217C33 3.3 V regulator SOT-23-5", "ME6217"),
        ("XTAL2016", 288, 812, 0, "CY1 32 MHz crystal", "32.000"),
        ("WS2812", 612, 647, 0, "LED1 WS2812 RGB LED", ""),
        ("LEDB", 200, 197, 90, "PD2 IO13 LED blue", ""), ("LEDG", 940, 193, 90, "PD4 BAT LED green", ""),
        ("C0603", 785, 1272, 0, "PC5 22uF"), ("C0402", 834, 985, 0, "C 0402"), ("C0402", 728, 1170, 90, "C 0402"),
        ("PAD0402", 418, 1118, 0, "not fitted, antenna match"), ("L0402", 450, 1205, 90, "L2 antenna match"), ("PAD0402", 418, 1290, 0, "not fitted, antenna match"),
        ("R0201", 198, 305, 90), ("R0201", 240, 305, 90), ("R0201", 208, 392, 90), ("R0201", 208, 472, 90), ("C0201", 203, 542, 0),
        ("R0201", 922, 275, 0), ("R0201", 850, 542, 0), ("C0201", 936, 542, 0), ("R0201", 461, 622, 90), ("R0201", 500, 622, 90),
        ("R0201", 437, 750, 90), ("C0201", 475, 748, 90), ("C0201", 511, 748, 90), ("C0201", 578, 748, 90), ("R0201", 613, 748, 90),
        ("R0201", 684, 752, 90), ("R0201", 743, 752, 90), ("R0201", 743, 835, 90), ("C0201", 194, 785, 90), ("C0201", 382, 785, 90),
        ("C0201", 920, 985, 90), ("C0201", 735, 1050, 90), ("C0201", 546, 1140, 90), ("C0201", 587, 1140, 90), ("C0201", 627, 1140, 90), ("C0201", 668, 1140, 90),
        ("C0201", 885, 1275, 90), ("C0201", 927, 1275, 90)]),
    silk=_texts(_t_h2, [(s, 110, 300 + 151.3 * i, 0, .62) for i, s in enumerate(["TX", "RX", "0", "1", "2", "3", "4", "5"])]
                + [(s, 1028, 300 + 151.3 * i, 0, .62) for i, s in enumerate(["5V", "GND", "3V3", "14", "13", "12", "11", "10"])]
                + [("8", 165, 1488, -90, .62), ("9", 970, 1488, -90, .62), ("13", 247, 202, -90, .62), ("BAT", 890, 197, -90, .62),
                   ("BOOT", 357, 565, 0, .6), ("RST", 752, 565, 0, .6), ("8", 612, 565, 0, .6), ("25", 548, 1308, 0, .6), ("22", 652, 1308, 0, .6),
                   ("26", 308, 1285, -90, .6), ("27", 308, 1435, -90, .6)]),
    silkb=_texts(_t_h2b, [(s, 204, 224 + 150.9 * i, -90, .62) for i, s in enumerate(["5V", "GND", "3V3", "14", "13", "12", "11", "10", "9"])]
                 + [(s, 935, 224 + 150.9 * i, 90, .62) for i, s in enumerate(["24", "23", "0", "1", "2", "3", "4"])]
                 + [("5", 955, 1222, 90, .62), ("8", 955, 1375, 90, .62), ("26", 820, 1275, 90, .62), ("27", 820, 1430, 90, .62),
                    ("22", 488, 1318, 90, .62), ("25", 590, 1318, 90, .62), ("B+", 474, 350, 0, .72), ("B-", 695, 352, 0, .72)]),
    boxb=[("Super Mini", 0.0, 12.37, 6.88, 2.45, .87), ("ESP32-H2", 0.0, 14.88, 6.88, 2.45, .87)],
    jumper=(3.30, 8.87, 90, 1.43),
    notes_power=["5V is wired straight to USB VBUS. Separate diodes from VBUS and from B+ feed the regulator, so 5V is dead when running from a battery.",
                 "TP4054 charger, 100 mA."],
)

# ================================================================== ESP32-C5
BOARDS["C5"] = dict(
    chip="ESP32-C5", soc="ESP32-C5HF4", maker="NiceMCU ESP32-C5_MINI_V1.0 (sold as ESP32-C5 SuperMini)",
    W=17.78, L=27.90, nominal="17.78 x 27.90", row=15.24, y1=1.49, hole=1.0, edge_off=1.36,
    usb_slot=1.12,
    left=[io(5, "ADC1_CH4"), io(6, "ADC1_CH5"), io(7, "Strapping"), io(8), io(9), io(10),
          io(12, "UART0 RX; labelled RXD"), io(11, "UART0 TX; labelled TXD"), io(15)],
    right=[("5V", None, PA, "After the USB diode"), GND, V33, ("RST", None, IN, "Chip enable, active low reset"), io(4, "ADC1_CH3"), io(3, "Strapping (MTDI); ADC1_CH2"),
           io(2, "Strapping (MTMS); ADC1_CH1"), io(1, "ADC1_CH0"), io(0)],
    inner=[],
    ant=dict(size=(11.0, 2.4, 1.0), color="white", text="NiceMCU"),
    parts=_place(_t_c5, [
        ("QFN48_6x6_P0.4", 489, 401, 135 - 90, "U1 ESP32-C5HF4", "ESP32-C5|HF4"),
        ("ANT", 87, 503, 90, "2.4/5 GHz chip antenna", "NiceMCU"),
        ("UFL", 118, 120, -90, "u.FL antenna connector", ""),
        ("BTN", 760, 293, 90 - 0, "BOOT button", ""), ("BTN", 760, 498, 90, "RST button", ""),
        ("SOD123", 997, 178, 0, "USB diode SOD-123", "T4"),
        ("SOT235", 617, 206, -90, "ME6211 3.3 V regulator SOT-23-5", "ME6211"),
        ("XTAL2520", 266, 542, -45, "48 MHz crystal", "48.000"), ("DFN6", 262, 220, 90, "LFD182G45 diplexer", ""),
        ("LEDR", 848, 169, 0, "PW LED", ""), ("LEDB", 657, 295, 90, "IO23 LED blue", ""),
        ("C0402", 697, 187, 90, "C 0402"), ("C0402", 535, 189, 90, "C 0402"), ("C0402", 224, 428, 0, "C 0402"),
        ("R0201", 896, 178, 90), ("C0201", 503, 198, 90), ("C0201", 474, 198, 90), ("R0201", 446, 198, 90),
        ("C0201", 418, 225, 90), ("C0201", 410, 263, 0), ("L0201", 370, 245, 45), ("C0201", 333, 235, -45), ("C0201", 305, 193, 90),
        ("C0201", 355, 300, 45), ("C0201", 333, 325, 45), ("L0201", 290, 360, 45), ("C0201", 265, 272, 0), ("C0201", 275, 308, 90), ("L0201", 216, 210, 90),
        ("R0201", 165, 207, -45), ("C0201", 285, 420, 90), ("C0201", 365, 487, 45), ("C0201", 312, 487, -45), ("L0201", 342, 525, -45),
        ("C0201", 377, 596, 0), ("C0201", 414, 580, 90), ("R0201", 573, 574, 0), ("C0201", 626, 585, 90),
        ("R0201", 968, 608, 90), ("R0201", 995, 608, 90), ("R0201", 617, 283, 0), ("C0201", 665, 349, 0), ("C0201", 675, 385, 90),
        ("R0201", 673, 428, 0), ("R0201", 673, 456, 0)], turn=90),
    silk=_texts(_t_c5, [("TXD", 363, 161, 0, .58), ("RXD", 459, 158, 0, .58), ("BOOT", 755, 165, 0, .58), ("PW", 840, 172 + 30, 0, .45),
                        ("IO15", 215, 107, 90, .58), ("IO0", 212, 648, 90, .58)]
                + [(s, x, 629, 0, .58) for s, x in [("IO1", 363), ("IO2", 457), ("IO3", 553), ("IO4", 650), ("RST", 746), ("3V3", 845), ("G", 929), ("5V", 1042)]], turn=90),
    silkb=_texts(_t_c5b, [(s, 1240, 148 + 116.4 * i, 180, .6) for i, s in enumerate(["5V", "GND", "3V3", "RST", "IO4", "IO3", "IO2", "IO1", "IO0"])]
                 + [(s, 1748, 148 + 116.4 * i, 180, .6) for i, s in enumerate(["IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "RXD", "TXD", "IO15"])]
                 + [("ESP32-C5_MINI_V1.0", 1487, 1302, 180, 1.05)]),
    boxb=[],
    notes_power=["5V sits after the USB diode, so it reads a little under USB voltage and an external supply there cannot push back into the USB port.",
                 "No battery pads and no charger on this board.", "Blue LED on IO23 (not on the header), active low."],
)

# ===================================================== Waveshare ESP32-S31-Zero
# Not a SuperMini. Positions are read from the assembly drawing in Waveshare's own schematic PDF (vector data, true
# scale), fitted or empty is read from the maker's photos. 5V sits on the left here, unlike on the SuperMinis.
def _frames(items):
    """Silkscreen boxes around 0201 and 0402 parts, open in the middle of the long sides, as printed on this board."""
    out = []
    for it in items:
        k = it[0][-4:]
        if k not in ("0201", "0402"): continue
        a, h = (.62, .35) if k == "0201" else (.86, .45)
        c, s = math.cos(math.radians(it[3])), math.sin(math.radians(it[3]))
        for x1, y1, x2, y2 in ((-a, -h, -.18, -h), (.18, -h, a, -h), (-a, h, -.18, h), (.18, h, a, h), (-a, -h, -a, h), (a, -h, a, h)):
            out.append(tuple(round(v, 3) for v in (it[1] + x1 * c - y1 * s, it[2] - x1 * s - y1 * c, it[1] + x2 * c - y2 * s, it[2] - x2 * s - y2 * c)) + (.1,))
    return out


_s31_top = [
    ("QFN80_8x8_P0.35", 0.585, 16.945, 90, "U2 ESP32-S31NRV32", "ESP32-S31|NRV32"),
    ("ANT", -4.86, 26.64, 180, "J6 CA-C03 2.4 GHz chip antenna", "C3"),
    ("BTN3", -5.95, 1.945, 90, "S1 BOOT button", ""), ("BTN3", 5.95, 1.945, 90, "S2 RESET button", ""),
    ("LED1010", 5.92, 5.45, 0, "LED1 WS2812B-1010 RGB LED", ""),
    ("BTB40", 0.0, 9.29, 0, "J2 GT-B0401FSV08-40B1101 40-pin connector", ""),
    ("IPEX4", 6.49, 26.35, 0, "ANT1 IPEX-4 antenna connector", ""),
    ("XTAL2016", -5.52, 19.66, 90, "Y1 40 MHz crystal", "40.000"),
    ("R0201", -5.98, 5.22, 0, "R28 10K"), ("R0201", 5.92, 6.63, 0, "R9 1K"), ("C0201", 5.92, 7.33, 0, "C13 100nF"),
    ("R0201", -5.88, 12.42, 0, "R19 0R USB host D-"), ("R0201", -5.88, 13.18, 0, "R20 0R USB host D+"), ("C0201", -5.88, 13.94, 0, "C15 100nF"), ("C0201", -5.88, 14.72, 0, "C14 100nF"),
    ("R0201", -5.88, 15.64, 0, "R7 TP_SDA pull-up"), ("R0201", -5.88, 16.40, 0, "R29 TP_SCL pull-up"), ("R0201", -5.88, 17.17, 0, "R14 499R in the TX line"), ("C0201", -5.88, 18.14, 0, "C30 12pF"),
    ("C0201", 6.08, 12.97, 0, "C25 100nF"), ("C0201", 6.08, 14.00, 0, "C5 1uF"), ("C0201", 6.08, 15.60, 0, "C27 100nF"), ("C0201", 6.08, 16.30, 0, "C29 100nF"), ("C0201", 6.08, 17.02, 0, "C31 1uF"),
    ("C0201", -6.13, 21.64, 90, "C26 12pF"), ("L0201", -5.14, 21.39, 0, "L7 24nH"),
    ("C0201", -3.29, 22.23, 45, "C12 1.2pF"), ("L0201", -2.42, 22.72, -45, "L4 2nH"), ("PAD0201", -1.54, 23.17, 45, "C9 not fitted"),
    ("C0201", -1.32, 24.22, 45, "C11"), ("L0201", -0.41, 24.73, -45, "L3"), ("PAD0201", 0.51, 25.24, 45, "C10 not fitted"),
    ("R0201", 0.12, 26.57, 45, "R8 0R, set to the chip antenna"), ("PAD1", 0.70, 26.77, 45, "R8 position for the IPEX-4 connector, empty"),
]
_s31_bot = [
    ("SON8", 0.34, 14.87, 180, "U3 GD25Q256EYIGR flash", "GD25Q256|EYIGR"),
    ("SOD123FL", -0.535, 0.95, 180, "D1 MBR230LSFT1G USB diode", ""),
    ("DFN1610", 2.41, 1.24, 90, "TVS1 LTVS16H5.0ET5G", ""), ("DFN1610", 5.46, 3.26, 90, "TVS2", ""),
    ("L2016", 0.76, 3.03, 90, "L1 1uH", ""), ("SOT563", -1.545, 3.05, 180, "U1 MP1605GTF-Z 3.3 V DC-DC", ""),
    ("C0402", -3.28, 3.03, 90, "C1 10uF"), ("C0402", 2.31, 3.29, 90, "C2 10uF"),
    ("R0201", -3.30, 1.00, 90, "R1 100K"), ("C0201", 3.20, 3.30, 90, "C4 100nF"), ("R0201", 3.99, 3.30, 90, "R5 5.1K"), ("C0201", -4.21, 3.29, 90, "C3 100nF"), ("R0201", -5.02, 3.29, 90, "R2 5.1K"),
    ("R0201", -1.54, 4.28, 0, "R3 200K"), ("R0201", -2.85, 4.28, 0, "R4 44.2K"),
    ("DFN1006", 0.82, 6.08, 0, "D2 ESD5311X", ""), ("DFN1006", -0.95, 6.08, 180, "D3 ESD5311X", ""),
    ("CMC1210", -0.03, 7.75, 90, "L2 MCF1210BF2-900T01", ""), ("SOT523", 2.74, 7.45, 0, "Q1 LED level shifter", ""),
    ("C0201", 5.46, 5.10, 90, "C32 1uF"), ("R0201", 5.46, 6.43, 90, "R27 10K"),
    ("R0201", 3.24, 10.26, 90, "R10 0R"), ("R0201", 2.24, 10.26, 90, "R11 0R"), ("R0201", 1.23, 10.26, 90, "R15 10K"), ("PAD0201", 0.22, 10.26, 90, "R6 not fitted"),
    ("PAD0201", -0.79, 10.26, 90, "R30 not fitted"), ("C0201", -1.80, 10.26, 90, "C22 100nF"),
    ("PAD0201", 2.48, 18.57, 0, "C6 not fitted"), ("C0201", 1.09, 18.57, 0, "C28 100nF"), ("R0201", -0.29, 18.57, 0, "R21 10K"), ("PAD0201", -1.67, 18.57, 0, "R18 not fitted"),
    ("R0201", -0.29, 19.33, 0, "R16 10K"), ("C0201", -1.67, 19.33, 0, "C17 1uF"), ("C0402", -2.83, 19.07, 90, "C16 10uF"),
    ("C0201", 2.48, 19.82, 0, "C23 100nF"), ("C0201", 2.48, 20.61, 0, "C24 470nF"), ("C0402", 1.12, 20.09, 90, "C18 10uF"),
    ("C0201", 0.09, 20.34, 90, "C20 100nF"), ("C0201", -0.61, 20.34, 90, "C19 1uF"), ("L0201", -1.30, 20.34, 90, "L6 2nH"), ("C0201", -2.02, 20.34, 90, "C21 100nF"),
]
BOARDS["S31"] = dict(
    chip="ESP32-S31", soc="ESP32-S31NRV16 or NRV32", maker="Waveshare ESP32-S31-Zero", name="ESP32-S31-Zero", title="ESP32-S31-Zero", short="Zero", words="Zero Waveshare",
    W=18.0, L=28.0, nominal="18.00 x 28.00", row=15.24, y1=1.59, hole=0.9, edge_off=1.27, radius=1.0, T=1.6, mask="blue",
    usb_slot=1.37, usb_slots=(1.4, 1.9), usb_flush=True, land=(1.80, 1.4), pad_d=1.2, holes=[(4.26, 23.34, 0.8)], cutout=(6.3, -0.4, 21.3), header="ESP32-S31-Zero_PinHeader_1x09", ref_y=17.5,
    left=[("5V", None, PA, "After the USB diode, regulator input"), GND, V33, io(0, "Low-power IO; 32 kHz crystal N"), io(1, "Low-power IO; 32 kHz crystal P"), io(2, "Low-power IO"), io(3, "Low-power IO"),
          io(4, "Low-power IO; DAC_CH0"), io(5, "Low-power IO; DAC_CH1")],
    right=[io(58, "UART0 TX; labelled TX; 499 ohm in series"), io(59, "UART0 RX; labelled RX"), io(51, "ADC2_CH0_P"), io(50, "ADC2_CH0_N"), io(49, "ADC1_CH3_P"),
           io(48, "ADC1_CH3_N"), io(47, "ADC1_CH2_P"), io(46, "ADC1_CH2_N"), io(6, "Low-power IO; TOUCH_CH0")],
    inner=[(("USB_DM", None, IO, "USB 2.0 host D-, pad DM"), -3.20, 7.71, "pad"), (("USB_DP", None, IO, "USB 2.0 host D+, pad DP"), -3.20, 10.25, "pad")],
    maker_pins="Waveshare's own circuit diagram and Altium footprint count the other way round: their pin 1 is `TX` and their pin 18 is `5V`.",
    ant=dict(size=(7.0, 2.0, 0.8), color="red", text="C3"),
    parts=[(q + ("",))[:6] for q in _s31_top], partsb=[(q + ("",))[:6] for q in _s31_bot],
    silk=[(s, -7.90, 2.88 + PITCH * i, 0, .70) for i, s in enumerate(["5V", "G", "3V3", "0", "1", "2", "3", "4", "5"])]
         + [(s, 7.93, 2.88 + PITCH * i, 0, .70) for i, s in enumerate(["TX", "RX", "51", "50", "49", "48", "47", "46", "6"])]
         + [("B", -5.99, 4.22, 0, .74), ("R", 5.93, 4.22, 0, .74), ("1", -4.12, 11.56, 0, .74), ("39", 4.27, 11.56, 0, .74)],
    silkb=[("DM", -4.95, 7.71, 0, .76), ("DP", -4.93, 10.25, 0, .76), ("Waveshare", -5.36, 14.88, 90, .80), ("ESP32-S31-Zero", 0.0, 26.75, 0, 1.06)],
    lines=_frames(_s31_top) + [(-3.42, y, -3.0, y, .15) for y in (12.95, 20.94)] + [(4.17, y, 4.59, y, .15) for y in (12.95, 20.94)]
          + [(x, a, x, b, .15) for x in (-3.42, 4.59) for a, b in ((12.95, 13.35), (20.51, 20.94))]
          + [(-5.30, 8.99, -5.30, 9.59, .25), (-1.18, 25.81, -1.18, 27.52, .25)]
          + [(x, a, x, b, .25) for x in (5.22, 7.76) for a, b in ((25.15, 25.76), (26.93, 27.54))]
          + [(a, y, b, y, .25) for y in (25.15, 27.54) for a, b in ((5.22, 5.48), (7.51, 7.76))],
    dots=[(-4.68, 11.25, .21), (-3.41, 21.38, .22)],
    linesb=_frames(_s31_bot) + _frames([("D0402", 0.82, 6.08, 0), ("D0402", -0.95, 6.08, 0)])
          + [(-3.70, y, 4.49, y, .2) for y in (11.89, 17.91)] + [(x, a, x, b, .2) for x in (-3.70, 4.49) for a, b in ((11.89, 12.48), (17.32, 17.91))]
          + [(1.52, 4.06, -0.06, 4.06, .15), (0.63, 7.25, 0.63, 8.27, .25), (-0.66, 7.25, -0.66, 8.27, .25)],
    dotsb=[(-4.30, 17.67, .31)], rings=[(4.26, 23.34, 1.755, .15)],
    boxb=[],
    notes_power=["5V sits after the USB diode (D1), so an outside supply there cannot push back into the USB port. The regulator takes 5.5 V at most.",
                 "3V3 comes from an MP1605 step-down converter on the module. Do not feed it from a second regulator.",
                 "The two `USB_DM` and `USB_DP` pads are the USB 2.0 high-speed host lines. The USB-C socket uses the other USB port of the chip (IO33 and IO34).",
                 "RGB LED on IO60, BOOT button on IO61. Neither is on the header. IO36, IO37, IO60 and IO61 are the strapping pins, and only IO36 and IO37 reach the 40-pin connector.",
                 "The chip antenna is in use as shipped. The IPEX-4 connector only works after moving the 0 ohm link R8."],
)

# The 40-pin connector J2: odd pins on the chip side, even pins on the USB side, pin 1 at the marked left end.
J2 = ("3V3 5V GND 5V IO40 GND GND IO8 IO37 IO9 IO39 IO10 IO42 IO11 IO43 IO12 IO44 IO13 IO45 IO14 IO52 IO15 IO53 IO16 IO7 IO17 IO38 IO18 IO20 IO19 "
      "IO21 IO33 IO22 IO34 IO23 IO35 IO24 IO36 IO25 IO54").split()
J2_USE = dict(IO40="LCD_PCLK", IO8="LCD_B3", IO37="LCD_RESET; strapping", IO9="LCD_B4", IO39="LCD_VDD_EN", IO10="LCD_B5", IO42="LCD_PWM", IO11="LCD_B6", IO43="LCD_H_EN", IO12="LCD_B7",
              IO44="LCD_H_SYNC", IO13="LCD_G2", IO45="LCD_V_SYNC", IO14="LCD_G3", IO52="TP_SDA", IO15="LCD_G4", IO53="TP_SCL", IO16="LCD_G5", IO7="TP_INT", IO17="LCD_G6", IO38="TP_RESET",
              IO18="LCD_G7", IO20="SD_D0", IO19="LCD_R3", IO21="SD_D1", IO33="LCD_R4; USB-C D-", IO22="SD_D2", IO34="LCD_R5; USB-C D+", IO23="SD_D3", IO35="LCD_R6", IO24="SD_CLK",
              IO36="LCD_R7; strapping, keep high at reset", IO25="SD_CMD")

for _k, _b in BOARDS.items():
    _b["key"] = _k
    _b.setdefault("name", "ESP32-%s-SuperMini" % _k)
    _b.setdefault("title", _b["chip"] + " SuperMini")
