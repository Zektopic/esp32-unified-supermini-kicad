#!/usr/bin/env python3
"""docs/print-check-1to1.pdf: every header footprint at true size, read back from the .kicad_mod files. Needs reportlab."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def parse(t):
    st = [[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m.group(2) == "(": st.append([])
        elif m.group(2) == ")": x = st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]
kids = lambda n, k: [x for x in n if isinstance(x, list) and x and x[0] == k]


def draw(c, name, X, Y):
    """X, Y: page position in mm (from the top left) of the board's top left corner."""
    f = parse(open(ROOT + "/footprints/ESP32-SuperMini.pretty/%s.kicad_mod" % name).read())
    r = [q for q in kids(f, "fp_rect") if kids(q, "layer")[0][1] == "F.Fab"]; pt = lambda q, k: [float(v) for v in kids(q, k)[0][1:]]
    line = [q for q in kids(f, "fp_line") if kids(q, "layer")[0][1] == "F.Fab"]; arcs = [q for q in kids(f, "fp_arc") if kids(q, "layer")[0][1] == "F.Fab"]
    if arcs: e = [pt(q, k) for q in line for k in ("start", "end")]; x0, y0, x1, y1 = min(v[0] for v in e), min(v[1] for v in e), max(v[0] for v in e), max(v[1] for v in e)
    else: (x0, y0), (x1, y1) = pt(r[0], "start"), pt(r[0], "end")
    px = lambda x: (X + x - x0) * mm
    py = lambda y: (297 - (Y + y - y0)) * mm
    c.setLineWidth(.12 * mm); c.setStrokeColorRGB(0, 0, 0)
    for q in r:
        a, b = [float(v) for v in kids(q, "start")[0][1:]], [float(v) for v in kids(q, "end")[0][1:]]
        c.setStrokeColorRGB(*((0, 0, 0) if q is r[0] and not arcs else (.6, .6, .6))); c.rect(px(a[0]), py(b[1]), (b[0] - a[0]) * mm, (b[1] - a[1]) * mm)
    c.setStrokeColorRGB(0, 0, 0)
    if arcs: rad = pt(line[0], "start")[0] - x0; c.roundRect(px(x0), py(y1), (x1 - x0) * mm, (y1 - y0) * mm, rad * mm)
    for q in kids(f, "fp_circle"): (a, b), (d, e) = pt(q, "center"), pt(q, "end"); c.circle(px(a), py(b), (d - a) * mm)
    for p in kids(f, "pad"):
        x, y = [float(v) for v in kids(p, "at")[0][1:3]]; d = float(kids(p, "drill")[0][1]); s = [float(v) for v in kids(p, "size")[0][1:]]
        c.setLineWidth(.08 * mm); c.setStrokeColorRGB(.55, .55, .55); c.roundRect(px(x - s[0] / 2), py(y + s[1] / 2), s[0] * mm, s[1] * mm, min(s) / 2 * mm if p[3] != "rect" else 0)
        c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(.12 * mm); c.circle(px(x), py(y), d / 2 * mm); c.line(px(x - .3), py(y), px(x + .3), py(y)); c.line(px(x), py(y - .3), px(x), py(y + .3))
    for t in kids(f, "fp_text"):
        if kids(t, "layer")[0][1] != "F.Fab" or kids(t, "effects")[0][1][1][0] != "size": continue
        s = float(kids(kids(t, "effects")[0], "font")[0][1][1])
        if s != .8 or t[2] == "ANT": continue
        x, y = [float(v) for v in kids(t, "at")[0][1:3]]; c.setFont("Helvetica", 5); (c.drawRightString if x < x0 else c.drawString)(px(x), py(y + .6), t[2])
    c.setFont("Helvetica-Bold", 8); c.drawCentredString(px((x0 + x1) / 2), py(y1 + 4), name.replace("_THT", ""))
    c.setFont("Helvetica", 6); xs = [float(kids(p, "at")[0][1]) for p in kids(f, "pad") if kids(p, "size")[0][2] == "1.6"]
    c.drawCentredString(px((x0 + x1) / 2), py(y1 + 7), "%.2f x %.2f mm, rows %.2f mm" % (x1 - x0, y1 - y0, max(xs) - min(xs)))


c = canvas.Canvas(ROOT + "/docs/print-check-1to1.pdf", pagesize=(210 * mm, 297 * mm), invariant=1); c.setTitle("ESP32 SuperMini 1:1 print check")
c.setFont("Helvetica-Bold", 14); c.drawString(20 * mm, 277 * mm, "ESP32 SuperMini and S31-Zero library: 1:1 print check")
c.setFont("Helvetica", 9)
for i, t in enumerate(["1. Print at 100 % or \"actual size\". Switch off \"fit to page\".", "2. Measure the two bars. They must be 100 mm long. If not, the printer changed the size.",
                       "3. Lay your board on its drawing, USB connector at the top, parts facing up. Every hole must show a full circle.",
                       "4. Only then order a circuit board. SuperMinis are copied by many makers and can differ."]): c.drawString(20 * mm, (270 - 5 * i) * mm, t)
c.setLineWidth(.2 * mm)
def bar(x, y, vert):
    for k in range(0, 101, 5):
        t = 3 if k % 10 == 0 else 1.5
        if vert: c.line(x * mm, (y - k) * mm, (x + t) * mm, (y - k) * mm)
        else: c.line((x + k) * mm, y * mm, (x + k) * mm, (y - t) * mm)
    if vert: c.line(x * mm, y * mm, x * mm, (y - 100) * mm)
    else: c.line(x * mm, y * mm, (x + 100) * mm, y * mm)
bar(20, 247, False); c.drawString(123 * mm, 244 * mm, "100 mm"); bar(196, 247, True); c.saveState(); c.translate(195 * mm, 188 * mm); c.rotate(90); c.drawString(0, 0, "100 mm"); c.restoreState()
for n, x, y in (("ESP32-C3-SuperMini_THT", 28, 66), ("ESP32-H2-SuperMini_THT", 83, 66), ("ESP32-S3-SuperMini_THT", 138, 66), ("ESP32-C6-SuperMini_THT", 28, 116), ("ESP32-C5-SuperMini_THT", 83, 116), ("ESP32-S31-Zero_THT", 138, 116)): draw(c, n, x, y)
# row gauge
c.setFont("Helvetica-Bold", 9); c.drawString(20 * mm, 122 * mm, "Which row spacing does your S3, C6 or H2 have?")
c.setFont("Helvetica", 9); c.drawString(20 * mm, 117 * mm, "This library uses 15.46 mm for these three, measured on maker pictures and photos. Some hobby files use 15.24 mm.")
c.drawString(20 * mm, 112 * mm, "Hold the underside of the board to the gauge, or measure hole centre to hole centre with a calliper and note it below.")
for i, w in enumerate((15.24, 15.46)):
    x = 40 + i * 60; y = 97; c.setLineWidth(.12 * mm)
    for s in (0, w):
        for j in range(3): c.circle((x + s) * mm, (y - j * 2.54) * mm, .5 * mm); c.line((x + s - .8) * mm, (y - j * 2.54) * mm, (x + s + .8) * mm, (y - j * 2.54) * mm)
        c.line((x + s) * mm, (y + 2) * mm, (x + s) * mm, (y - 7) * mm)
    c.drawCentredString((x + w / 2) * mm, (y - 12) * mm, "%.2f mm" % w)
c.setFont("Helvetica-Bold", 9); c.drawString(20 * mm, 74 * mm, "Calliper notes, in mm"); c.setFont("Helvetica", 8); xs = [20, 38, 66, 94, 122, 152, 190]
for i, h in enumerate(["Board", "Width", "Length", "Row spacing", "Board thickness", "Total height, with USB"]): c.drawString((xs[i] + 1.5) * mm, 68 * mm, h)
for j in range(8): c.line(20 * mm, (71 - 6.5 * j) * mm, 190 * mm, (71 - 6.5 * j) * mm)
for x in xs: c.line(x * mm, 71 * mm, x * mm, 25.5 * mm)
for j, k in enumerate(("C3", "S3", "C6", "H2", "C5", "S31-Zero")): c.drawString(21.5 * mm, (60 - 6.5 * j) * mm, k)
c.showPage(); c.save(); print("docs/print-check-1to1.pdf")
