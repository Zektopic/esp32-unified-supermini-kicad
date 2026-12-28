#!/usr/bin/env python3
"""Independent check of the library. Reads only the finished files, never boards.py.

The reference below was typed in again by hand from the board pictures and circuit diagrams
(see docs/verification.md), so a slip in boards.py shows up here as a mismatch.

    python3 scripts/verify.py                       symbols against footprints against reference
    freecadcmd scripts/verify.py                    the same, plus hole positions in the STEP models
"""
import math, os, re, sys
ROOT = os.path.normpath(os.path.join(os.environ.get("SUPERMINI_SCRIPTS") or os.path.dirname(os.path.abspath(__file__)), ".."))

# What is printed on the board, USB connector up, seen from the TOP. Left row top to bottom, right row top to bottom.
REF = {
 "C3": dict(left="5 6 7 8 9 10 20 21", right="5V GND 3V3 4 3 2 1 0", row=15.24, outline=(17.93, 22.52), first=1.55, extra={}),
 "S3": dict(left="43 44 1 2 3 4 5 6 7", right="5V GND 3V3 13 12 11 10 9 8", row=15.46, outline=(18.0, 23.5), first=1.59,
            extra={34: (5.47, 6.00), 33: (5.47, 7.76), 21: (5.47, 9.52), 18: (5.47, 11.28), 17: (5.47, 13.03), 16: (5.47, 14.79), 15: (5.47, 16.55), 14: (5.47, 18.31),
                   38: (2.77, 6.00), 37: (2.77, 7.76), 36: (2.77, 9.52), 35: (2.77, 11.28),
                   48: (-5.50, 6.00), 47: (-5.50, 7.76), 46: (-5.50, 9.52), 45: (-5.50, 11.28), 42: (-5.50, 13.03), 41: (-5.50, 14.79), 40: (-5.50, 16.55), 39: (-5.50, 18.31),
                   "B+": (1.86, 0.11), "B-": (-1.90, 0.11)}),
 "C6": dict(left="16 17 0 1 2 3 4 5 6 7", right="5V GND 3V3 20 19 18 15 14 9 8", row=15.46, outline=(18.0, 26.04), first=1.59,
            extra={12: (5.21, 20.32), 13: (5.21, 22.86), 21: (2.61, 17.42), 22: (1.80, 19.41), 23: (-5.87, 18.15), "B+": (1.87, 0.10), "B-": (-1.87, 0.10)}),
 "H2": dict(left="24 23 0 1 2 3 4 5 8", right="5V GND 3V3 14 13 12 11 10 9", row=15.46, outline=(18.0, 23.5), first=1.59,
            extra={25: (-0.40, 17.05), 22: (1.40, 17.05), 26: (-5.55, 17.78), 27: (-5.55, 20.32), "B+": (1.85, 0.27), "B-": (-1.85, 0.27)}),
 "C5": dict(left="5 6 7 8 9 10 12 11 15", right="5V GND 3V3 RST 4 3 2 1 0", row=15.24, outline=(17.78, 27.90), first=1.49, extra={}),
 # Waveshare ESP32-S31-Zero: pins from the Fritzing part, sizes from the dimension picture (5.80 from the edge, 7.71 and 2.54 down)
 "S31": dict(left="5V GND 3V3 0 1 2 3 4 5", right="58 59 51 50 49 48 47 46 6", row=15.24, outline=(18.0, 28.0), first=1.59, drill=(4.26, 23.34, .8), thick=1.6, smd_headers=True,
             extra={"USB_DM": (-3.20, 6.12), "USB_DP": (-3.20, 8.66)}),
}
SWAPPED_UART = {"C6": {"16": "TX", "17": "RX"}, "C5": {"11": "TXD", "12": "RXD"}, "S3": {"43": "TX", "44": "RX"}, "H2": {"24": "TX", "23": "RX"}, "C3": {"21": "TX", "20": "RX"}, "S31": {"58": "TX", "59": "RX"}}
TYPES = {"GND": "power_in", "3V3": "power_out", "5V": "passive", "RST": "input", "B+": "passive", "B-": "passive"}


def sexpr(t):
    st = [[]]
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', t):
        if m.group(2) == "(": st.append([])
        elif m.group(2) == ")": x = st.pop(); st[-1].append(x)
        else: st[-1].append(m.group(1) if m.group(1) is not None else m.group(3))
    return st[0][0]


def kids(n, k): return [x for x in n if isinstance(x, list) and x and x[0] == k]
def extent(f, layer):
    """x1, y1, x2, y2 of the straight lines on a layer."""
    p = [[float(v) for v in kids(q, e)[0][1:3]] for q in kids(f, "fp_line") if kids(q, "layer")[0][1] == layer for e in ("start", "end")]
    return [min(q[0] for q in p), min(q[1] for q in p), max(q[0] for q in p), max(q[1] for q in p)]
errors, checks = [], 0
def ok(c, *msg):
    global checks; checks += 1
    if not c: errors.append(" ".join(map(str, msg)))
near = lambda a, b, t: abs(a - b) <= t
gpio = lambda n: re.sub(r"^IO", "", n.split("/")[0])

lib = sexpr(open(ROOT + "/symbols/ESP32-SuperMini.kicad_sym").read()); syms = {}
for s in kids(lib, "symbol"):
    pins = {}
    for u in kids(s, "symbol"):
        for p in kids(u, "pin"):
            num = kids(p, "number")[0][1]; ok(num not in pins, s[1], "duplicate pin", num)
            at = kids(p, "at")[0]; pins[num] = (kids(p, "name")[0][1], p[1], float(at[1]), float(at[2]))
            ok(all(near(float(v) / 1.27, round(float(v) / 1.27), 1e-6) for v in at[1:3]), s[1], "pin off the 1.27 grid", num)
    ok(len({(v[2], v[3]) for v in pins.values()}) == len(pins), s[1], "pins on top of each other")
    syms[s[1]] = (pins, {p[1]: p[2] for p in kids(s, "property")})
ok(len(syms) == 10, "expected 10 symbols")

fpd = ROOT + "/footprints/ESP32-SuperMini.pretty"; fps = {}
for fn in sorted(os.listdir(fpd)):
    f = sexpr(open(fpd + "/" + fn).read()); ok(f[1] == fn[:-10], fn, "name differs from file name"); pads = {}
    for p in kids(f, "pad"):
        ok(p[1] not in pads, fn, "duplicate pad", p[1]); a, sz = kids(p, "at")[0], kids(p, "size")[0]; d = kids(p, "drill")
        pads[p[1]] = (float(a[1]), float(a[2]), float(sz[1]), float(sz[2]), float(d[0][1]) if d else 0, p[2])
    models = [(m[1], [float(v) for v in kids(kids(m, "offset")[0], "xyz")[0][1:]]) for m in kids(f, "model")]
    for m, _ in models: ok(os.path.exists(m.replace("${ESP32_SUPERMINI_DIR}", ROOT)), fn, "3D model missing", m)
    ok(models, fn, "has no 3D model"); fab = [float(v) for k in ("start", "end") for v in kids([r for r in kids(f, "fp_rect") if kids(r, "layer")[0][1] == "F.Fab"][0], k)[0][1:3]]
    if any(kids(a, "layer")[0][1] == "F.Fab" for a in kids(f, "fp_arc")): fab = extent(f, "F.Fab")      # outline with round corners
    fps[fn[:-10]] = (pads, models, fab, f)
ok(len(fps) == 16, "expected 16 footprints")

for name, (pins, props) in syms.items():
    k = name.split("-")[1]; r = REF[k]; head = name.endswith("_Headers"); L, R = r["left"].split(), r["right"].split(); n = len(L)
    want = {str(i + 1): v for i, v in enumerate(L)}; want.update({str(n + 1 + i): v for i, v in enumerate(reversed(R))})
    lib_, fp = props["Footprint"].split(":"); ok(lib_ == "ESP32-SuperMini" and fp in fps, name, "footprint field is wrong", props["Footprint"])
    ok(len(pins) == 2 * n + (0 if head else len(r["extra"])), name, "pin count", len(pins))
    for num, v in want.items(): ok(gpio(pins[num][0]) == v, name, "pin", num, "is", pins[num][0], "expected", v)
    for num, (nm, ty, *_) in pins.items():
        g = gpio(nm); ok(ty == TYPES.get(g, "bidirectional"), name, nm, "has type", ty)
        if g in SWAPPED_UART[k]: ok(nm.endswith("/" + SWAPPED_UART[k][g].replace("D", "")) or nm.endswith("/" + SWAPPED_UART[k][g]), name, nm, "UART label")
    got = {gpio(pins[q][0]) for q in pins if q not in want}
    if not head: ok(got == {str(e) for e in r["extra"]}, name, "extra pads", got)
    for fname, (pads, models, fab, _) in fps.items():
        if not fname.startswith("ESP32-%s-" % k) or (fname.endswith("_Headers") or (fname.endswith("_SMD") and r.get("smd_headers", False))) != head: continue
        ok(set(pads) == set(pins), name, "and", fname, "have different pad numbers", set(pads) ^ set(pins))
        # frame: x from the middle of the two rows, y from the first pin
        hx = [pads[q][0] for q in want]; cx = (min(hx) + max(hx)) / 2; y0 = min(pads[q][1] for q in want); tht = "_THT" in fname
        for i in range(n):
            a, c = pads[str(i + 1)], pads[str(2 * n - i)]
            ok(near(a[1] - y0, 2.54 * i, 1e-3) and near(c[1] - y0, 2.54 * i, 1e-3), fname, "pitch at", i + 1); ok(a[0] < cx < c[0], fname, "left and right swapped")
            if tht: ok(near(c[0] - a[0], r["row"], .006), fname, "row spacing", c[0] - a[0]); ok(a[4] == c[4] == 1.0, fname, "drill")
            else: ok(abs(a[0] - cx) - a[2] / 2 < r["row"] / 2 - .4 and abs(a[0] - cx) + a[2] / 2 > r["outline"][0] / 2 + .8, fname, "land does not cover the castellation", i + 1)
        w, h = fab[2] - fab[0], fab[3] - fab[1]; ok(near(w, r["outline"][0], .01) and near(h, r["outline"][1], .01), fname, "outline", w, h)
        ok(near(y0 - fab[1], r["first"], .01) and near((fab[0] + fab[2]) / 2, cx, .002), fname, "first pin to USB edge", y0 - fab[1])
        for q in pins:
            if q in want: continue
            g = gpio(pins[q][0]); e = r["extra"][int(g) if g.isdigit() else g]; x, y = pads[q][0] - cx, pads[q][1] - y0
            ok(near(x, e[0], .06) and near(y, e[1], .06), fname, pins[q][0], "at %.2f %.2f, measured %s" % (x, y, e))
        if fname.endswith("_SMD") and r.get("smd_headers"):                                              # cutout for the parts below the module
            cut = extent(fps[fname][3], "Dwgs.User")
            for q, p in pads.items(): ok(min(abs(p[0] - cut[0]), abs(p[0] - cut[2])) - p[2] / 2 >= .5, fname, "pad", q, "too close to the cutout")
        P = list(pads.items())
        for i, (a, p) in enumerate(P):
            for b, q in P[i + 1:]:
                dx, dy = max(abs(p[0] - q[0]) - (p[2] + q[2]) / 2, 0), max(abs(p[1] - q[1]) - (p[3] + q[3]) / 2, 0)
                gap = math.hypot(dx, dy) if p[5] != "circle" or q[5] != "circle" else math.hypot(p[0] - q[0], p[1] - q[1]) - (p[2] + q[2]) / 2
                ok(gap >= .2, fname, "pads", a, b, "only %.2f mm apart" % gap)
print("files: %d checks" % checks)

try: import FreeCAD, Part
except ImportError: Part = None
if Part:
    for fname, (pads, models, fab, _) in fps.items():
        for m, off in models:
            path = m.replace("${ESP32_SUPERMINI_DIR}", ROOT); s = Part.Shape(); s.read(path); hdr = "PinHeader" in m
            if fname.endswith("_Headers") or (hdr and not off[0] == 0): pass
            if not hdr:
                pcb = max(s.Solids, key=lambda q: q.BoundBox.XLength * q.BoundBox.YLength); bb = pcb.BoundBox
                holes = [(c.Surface.Center.x + off[0], -(c.Surface.Center.y + off[1]), c.Surface.Radius) for c in pcb.Faces if c.Surface.TypeId == "Part::GeomCylinder"]
                ok(near(bb.XMin + off[0], fab[0], .005) and near(bb.XMax + off[0], fab[2], .005) and near(-bb.YMax - off[1], fab[1], .005) and near(-bb.YMin - off[1], fab[3], .005), fname, "STEP board and outline do not line up")
                k = fname.split("-")[1]; r = REF[k]; n = len(r["left"].split()); hx = r["row"] / 2; cx = (fab[0] + fab[2]) / 2
                for num, p in pads.items():
                    if int(num) <= 2 * n: x = cx + (hx if p[0] > cx else -hx)
                    elif p[5] == "roundrect" or p[2] in (2.2, 1.25, 1.3): continue     # flat underside pads have no hole
                    else: x = p[0]
                    ok(any(near(x, h[0], .01) and near(p[1], h[1], .01) and .4 < h[2] < .55 for h in holes), fname, "no hole in the STEP model under pad", num)
                    if int(num) <= 2 * n: ok(any(near(h[1], p[1], .01) and abs(h[0] - cx) > hx + 1 and (h[0] > cx) == (p[0] > cx) for h in holes), fname, "no castellation at pad", num)
                if "drill" in r:
                    x, y, q = r["drill"]; ok(any(near(h[0], cx + x, .01) and near(h[1], fab[1] + y, .01) and near(h[2], q, .01) for h in holes), fname, "mounting hole in the STEP model")
                    low = [q.BoundBox for q in s.Solids if q.BoundBox.ZMin < -.1]; ok(near(bb.ZLength, r["thick"], .001) and len(low) > 50, fname, "board thickness or underside parts", bb.ZLength, len(low))
                    if fname.endswith("_SMD"):
                        c = extent(fps[fname][3], "Dwgs.User")
                        for q in low: ok(q.XMin + off[0] > c[0] and q.XMax + off[0] < c[2] and -(q.YMax + off[1]) > c[1] and -(q.YMin + off[1]) < c[3], fname, "part below the module outside the cutout", q)
                    else: ok(min(q.ZMin for q in low) + off[2] > 1, fname, "too little room under the module")
                ok(near(off[2], 2.54 if "_THT" in fname else 0, 1e-6), fname, "model height")
            else:
                pin = [q for q in s.Solids if q.BoundBox.ZLength > 10 and q.BoundBox.XLength < 1]
                for q in pin:
                    x, y = (q.BoundBox.XMin + q.BoundBox.XMax) / 2 + off[0], -((q.BoundBox.YMin + q.BoundBox.YMax) / 2 + off[1])
                    ok(any(near(x, p[0], .005) and near(y, p[1], .005) for p in pads.values()), fname, "header pin not in a pad", x, y)
                ok(len(pin) == len([1 for q in pads.values() if q[3] == 1.6]) // 2, fname, "header pin count", len(pin))
    print("with 3D models: %d checks" % checks)
out = "RESULT: %d checks, %d problems" % (checks, len(errors)); print(out)
for e in errors: print("  -", e)
if Part: open(os.environ.get("SUPERMINI_LOG", "/tmp/supermini_verify.txt"), "w").write(out + "\n" + "\n".join(errors) + "\n"); sys.stdout.flush(); os._exit(bool(errors))
sys.exit(bool(errors))
