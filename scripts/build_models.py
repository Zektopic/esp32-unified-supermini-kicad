"""Build the FreeCAD models (.FCStd) and STEP files of the SuperMini boards from boards.py.

Run inside FreeCAD 1.0 or newer with its window available (colours need it):
    freecad scripts/build_models.py            all boards
    SUPERMINI_BOARDS=C3,H2 freecad scripts/build_models.py
On a server without a screen put "xvfb-run -a" in front.

Model frame: origin at the centre of the board, z = 0 at the underside, +y towards the USB connector.
"""
import math, os, sys, time, traceback
HERE = os.environ.get("SUPERMINI_SCRIPTS") or os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import FreeCAD as App, Part
from FreeCAD import Vector as V, Placement, Rotation
from boards import BOARDS, PITCH, pins


def say(*a): os.write(1, (" ".join(map(str, a)) + "\n").encode())     # FreeCAD keeps print() for its own report window

ROOT = os.path.normpath(os.path.join(HERE, ".."))
FONT = os.environ.get("SUPERMINI_FONT", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
T = 1.0                      # board thickness in mm, also in the Dimensions sheet of each model
SILK, CU = 0.02, 0.035       # drawn thickness of print and copper

COL = dict(pcb=(.05, .06, .07), gold=(.85, .66, .25), silk=(.93, .94, .95), solder=(.74, .75, .77), steel=(.72, .72, .74), black=(.10, .10, .11), ic=(.16, .16, .18),
           mark=(.72, .73, .74), cap=(.62, .47, .33), res=(.09, .09, .10), tin=(.80, .80, .82), white=(.95, .95, .93), red=(.72, .08, .10), plunger=(.15, .16, .19),
           xtal=(.80, .74, .62), xtop=(.70, .68, .64), ledr=(.95, .30, .22), ledg=(.45, .85, .40), ledb=(.60, .78, .95), lens=(.96, .95, .88), brass=(.88, .72, .35),
           ceramic=(.78, .77, .70), blue=(.72, .82, .92), pin=(.83, .70, .32))


# ------------------------------------------------------------------ shape helpers
def box(cx, cy, z, lx, ly, lz): return Part.makeBox(lx, ly, lz, V(cx - lx / 2, cy - ly / 2, z))
def cyl(cx, cy, z, r, h, d=V(0, 0, 1)): return Part.makeCylinder(r, h, V(cx, cy, z), d)


def rrect(cx, cy, lx, ly, r, z=0):
    r = min(r, lx / 2 - 1e-4, ly / 2 - 1e-4); a, b = lx / 2, ly / 2; s = math.sqrt(.5)
    P = lambda x, y: V(cx + x, cy + y, z)
    e = [Part.makeLine(P(-a + r, -b), P(a - r, -b)), Part.Arc(P(a - r, -b), P(a - r + r * s, -b + r - r * s), P(a, -b + r)).toShape(),
         Part.makeLine(P(a, -b + r), P(a, b - r)), Part.Arc(P(a, b - r), P(a - r + r * s, b - r + r * s), P(a - r, b)).toShape(),
         Part.makeLine(P(a - r, b), P(-a + r, b)), Part.Arc(P(-a + r, b), P(-a + r - r * s, b - r + r * s), P(-a, b - r)).toShape(),
         Part.makeLine(P(-a, b - r), P(-a, -b + r)), Part.Arc(P(-a, -b + r), P(-a + r - r * s, -b + r - r * s), P(-a + r, -b)).toShape()]
    return Part.Wire(e)


def slab(w, h): return Part.Face(w).extrude(V(0, 0, h))


def bez(*p): c = Part.BezierCurve(); c.setPoles(list(p)); return c.toShape()


def fillet_wedge(w, d, h, r=None):
    """Solder fillet: concave ramp, foot along +x from 0 to d, height h at x = 0, width w along y."""
    p = [V(0, 0, 0), V(d, 0, 0), V(d, 0, h * .06), V(0, 0, h)]
    w1 = Part.Wire([Part.makeLine(p[0], p[1]), Part.makeLine(p[1], p[2]), bez(p[2], V(d * .12, 0, h * .12), p[3]), Part.makeLine(p[3], p[0])])
    s = Part.Face(w1).extrude(V(0, w, 0)); s.translate(V(0, -w / 2, 0)); return s


def cone_fillet(cx, cy, z, r_in, r_out, h):
    """Round solder fillet around a pin or a leg."""
    p = [V(r_in * .5, 0, 0), V(r_out, 0, 0), V(r_out, 0, h * .05), V(r_in + (r_out - r_in) * .12, 0, h * .12), V(r_in, 0, h), V(r_in * .5, 0, h)]
    w = Part.Wire([Part.makeLine(p[0], p[1]), Part.makeLine(p[1], p[2]), bez(p[2], p[3], p[4]), Part.makeLine(p[4], p[5]), Part.makeLine(p[5], p[0])])
    s = Part.Face(w).revolve(V(0, 0, 0), V(0, 0, 1), 360); s.translate(V(cx, cy, z)); return s


_glyph = {}
def text_wires(s, h):
    """Outline wires of a line of text, centred on the origin, capital height h."""
    k = (s, round(h, 3))
    if k not in _glyph:
        cap = _glyph.setdefault("cap", None)
        if cap is None:
            ws = Part.makeWireString("H", FONT, 10.0, 0); cap = _glyph["cap"] = Part.makeCompound([w for c in ws for w in c]).BoundBox.YLength / 10.0
        ws = [w for c in Part.makeWireString(s, FONT, h / cap, 0) for w in c]
        bb = Part.makeCompound(ws).BoundBox; off = V(-(bb.XMin + bb.XMax) / 2, -h / 2, 0)
        for w in ws: w.translate(off)
        _glyph[k] = ws
    return [w.copy() for w in _glyph[k]]


def text(s, x, y, z, rot, h, t, mirror=False, width=None):
    """Raised text of thickness t standing on z; mirror=True for the underside (then it hangs down from z)."""
    ws = text_wires(s, h); c = Part.makeCompound(ws)
    if width and c.BoundBox.XLength > width:
        return text(s, x, y, z, rot, h * width / c.BoundBox.XLength * .999, t, mirror)
    f = Part.makeFace(ws, "Part::FaceMakerBullseye")
    p = f.extrude(V(0, 0, t))
    if mirror: p = p.mirror(V(0, 0, 0), V(1, 0, 0)); p.rotate(V(), V(0, 0, 1), -rot); p.translate(V(x, y, z - t))
    else: p.rotate(V(), V(0, 0, 1), rot); p.translate(V(x, y, z))
    return p


# ------------------------------------------------------------------ parts; each returns [(shape, colour), ...]
def chip2(L, W, H, col, end=.25, pad=(.0, .0), top=None):
    pl, pg = pad                                             # pad length, half gap between the pads
    o = [(box(0, 0, .02, L - 2 * end, W, H - .02), col)]
    for s in (-1, 1):
        o.append((box(s * (L / 2 - end / 2), 0, .02, end, W * 1.01, H), "tin"))
        o.append((box(s * (pg + pl / 2), 0, 0, pl, W * 1.12, .015), "solder"))
        w = fillet_wedge(W, pg + pl - L / 2 - .02, H * .62)
        if s < 0: w.rotate(V(), V(0, 0, 1), 180)
        w.translate(V(s * L / 2, 0, .012)); o.append((w, "solder"))
    return o


def part_C0201(m): return chip2(.6, .3, .3, "cap", .15, (.38, .14))
def part_R0201(m): return chip2(.6, .3, .24, "res", .15, (.38, .14))
def part_L0201(m): return chip2(.6, .3, .3, "white", .15, (.38, .14))
def part_C0402(m): return chip2(1.0, .5, .5, "cap", .25, (.55, .28))
def part_L0402(m): return chip2(1.0, .5, .5, "ic", .25, (.55, .28))
def part_C0603(m): return chip2(1.6, .8, .8, "cap", .35, (.75, .50))
def part_PAD0402(m): return [(box(s * .555, 0, 0, .55, .6, .015), "gold") for s in (-1, 1)]


def led(col):
    o = [(box(0, 0, .02, 1.0, .5, .2), "white"), (box(0, 0, .22, .62, .46, .23), col)]
    for s in (-1, 1):
        o.append((box(s * .41, 0, .22, .18, .5, .03), "tin")); o.append((box(s * .60, 0, 0, .55, .58, .015), "solder"))
        w = fillet_wedge(.5, .34, .2)
        if s < 0: w.rotate(V(), V(0, 0, 1), 180)
        w.translate(V(s * .5, 0, .012)); o.append((w, "solder"))
    return o
def part_LEDR(m): return led("ledr")
def part_LEDG(m): return led("ledg")
def part_LEDB(m): return led("ledb")


def gull(x, y, sx, w, z1, run, foot, t=.13):
    """Gull-wing lead leaving the body at (x, y) in direction sx along x, with solder at toe, heel and pad."""
    a = z1 / 2 + .05; k = run - foot
    p = [V(0, 0, a), V(k * .45, 0, a), V(k, 0, t), V(run, 0, t), V(run, 0, .0), V(k - t * .5, 0, 0), V(k * .45 - t * .6, 0, a - t), V(0, 0, a - t)]
    lead = Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, w, 0)); lead.translate(V(0, -w / 2, .02))
    toe = fillet_wedge(w * 1.05, .28, t * 1.3); toe.translate(V(run, 0, .012))
    heel = fillet_wedge(w * 1.05, .18, t * 1.8); heel.rotate(V(), V(0, 0, 1), 180); heel.translate(V(k - t * .3, 0, .012))
    pad = box(run - foot / 2 + .05, 0, 0, foot + .62, w * 1.35, .015)
    out = []
    for s, c in ((lead, "tin"), (toe, "solder"), (heel, "solder"), (pad, "solder")):
        if sx < 0: s.rotate(V(), V(0, 0, 1), 180)
        s.translate(V(x, y, 0)); out.append((s, c))
    return out


def body(lx, ly, z0, z1, col="ic", taper=.05):
    w = lambda k, z: Part.makePolygon([V(-lx / 2 + k, -ly / 2 + k, z), V(lx / 2 - k, -ly / 2 + k, z), V(lx / 2 - k, ly / 2 - k, z), V(-lx / 2 + k, ly / 2 - k, z), V(-lx / 2 + k, -ly / 2 + k, z)])
    zm = (z0 + z1) / 2
    return Part.makeLoft([w(taper, z0), w(0, zm)], True, True).fuse(Part.makeLoft([w(0, zm), w(taper, z1)], True, True)).removeSplitter(), col


def turn(items, a):
    for s, c in items: s.rotate(V(), V(0, 0, 1), a)
    return items


def part_SOT235(m):
    """Leads 1-3 on the upper side, 4 and 5 on the lower side (pin 1 is top right, marking upside down on the board)."""
    o = [body(2.92, 1.6, .06, 1.15)]
    for x in (-.95, 0, .95): o += turn(gull(.8, -x, 1, .4, 1.1, .6, .4), 90)
    for x in (-.95, .95): o += turn(gull(.8, -x, 1, .4, 1.1, .6, .4), -90)
    if m: o.append((text(m, 0, -.02, 1.15, 180, .55, .012, width=2.5), "mark"))
    o.append((cyl(1.2, .55, 1.15, .1, .012), "mark")); return o


def part_SOT23(m):
    o = [body(1.3, 2.92, .06, 1.05)]
    for y in (-.95, .95): o += gull(-.65, -y, -1, .42, 1.0, .55, .38)
    o += gull(.65, 0, 1, .42, 1.0, .55, .38); return o


def part_SOD323(m):
    o = [body(1.7, 1.25, .04, .95)]
    for s in (-1, 1): o += gull(s * .85, 0, s, .32, .9, .42, .28)
    o.append((box(-.58, 0, .95, .16, 1.1, .012), "mark"))
    if m: o.append((text(m, .12, 0, .95, 0, .36, .012, width=1.1), "mark"))
    return o


def part_SOD123(m):
    o = [body(2.7, 1.6, .05, 1.15)]
    for s in (-1, 1): o += gull(s * 1.35, 0, s, .55, 1.1, .5, .32)
    o.append((box(-1.0, 0, 1.15, .22, 1.42, .012), "mark"))
    if m: o.append((text(m, .15, 0, 1.15, 0, .6, .012), "mark"))
    return o


def part_DFN6(m):
    o = [(box(0, 0, .02, 1.6, .8, .6), "white")]
    for x in (-.5, 0, .5):
        for s in (-1, 1):
            o.append((box(x, s * .45, 0, .28, .4, .015), "solder")); w = fillet_wedge(.24, .16, .3); w.rotate(V(), V(0, 0, 1), 90 * s); w.translate(V(x, s * .4, .012)); o.append((w, "solder"))
    return o


def xtal(L, W, H, m):
    o = [(slab(rrect(0, 0, L, W, .18), H * .72), "brass"), (slab(rrect(0, 0, L - .3, W - .3, .2, H * .72), H * .28), "xtop")]
    o[0][0].translate(V(0, 0, .02))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pl, pw = L * .38, W * .40
            o.append((box(sx * (L / 2 - pl / 2 + .15), sy * (W / 2 - pw / 2 + .1), 0, pl, pw, .015), "solder"))
            w = fillet_wedge(pw * .8, .14, .22)
            if sx < 0: w.rotate(V(), V(0, 0, 1), 180)
            w.translate(V(sx * L / 2, sy * (W / 2 - pw / 2), .012)); o.append((w, "solder"))
    if m: o.append((text(m, 0, 0, H, 0, W * .22, .012, width=L * .75), "ic"))
    return o
def part_XTAL3225(m): return xtal(3.2, 2.5, .75, m)
def part_XTAL2520(m): return xtal(2.5, 2.0, .60, m)
def part_XTAL2016(m): return xtal(2.0, 1.6, .55, m)


def part_WS2812(m):
    o = [(box(0, 0, .02, 2.0, 2.0, .8), "white"), (cyl(0, 0, .82, .8, .012), "lens")]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append((box(sx * .95, sy * .68, 0, .75, .7, .015), "solder")); w = fillet_wedge(.55, .28, .35)
            if sx < 0: w.rotate(V(), V(0, 0, 1), 180)
            w.translate(V(sx * 1.0, sy * .68, .012)); o.append((w, "solder"))
    o.append((box(-.85, -.85, .82, .18, .18, .014), "ledg")); return o


def button(L, W, span, d, zb, zt):
    o = [(slab(rrect(0, 0, L, W, .15), zb * .55), "white"), (slab(rrect(0, 0, L - .06, W - .06, .15, zb * .55), zb * .45), "steel"), (cyl(0, 0, zb, d / 2, zt - zb), "plunger")]
    o[2] = (o[2][0].makeFillet(.12, [e for e in o[2][0].Edges if e.BoundBox.ZMin > zt - .01]), "plunger")
    for s in (-1, 1):
        o.append((box(s * (L / 2 + (span - L) / 4), 0, .02, (span - L) / 2, W * .5, .18), "tin")); o.append((box(s * (span / 2 - .36), 0, 0, .95, W * .62, .015), "solder"))
        w = fillet_wedge(W * .5, .11, .2)
        if s < 0: w.rotate(V(), V(0, 0, 1), 180)
        w.translate(V(s * span / 2, 0, .012)); o.append((w, "solder"))
    return o
def part_BTN(m): return button(3.9, 3.0, 4.9, 1.8, 1.5, 2.0)
def part_BTN2(m): return button(3.0, 2.4, 4.2, 1.6, 1.5, 2.0)


def part_UFL(m):
    o = [(box(0, 0, .02, 2.6, 2.6, .35), "white"), (cyl(0, 0, .37, .25, .75), "brass"), (cyl(0, 0, .37, 1.0, .85).cut(cyl(0, 0, .37, .85, .9)), "brass")]
    for s in (-1, 1): o += [(box(0, s * 1.5, 0, 2.0, .95, .015), "solder"), (box(0, s * 1.4, .02, 1.6, .5, .15), "brass")]
    for s in (-1, 1): w = fillet_wedge(1.6, .3, .14); w.rotate(V(), V(0, 0, 1), 90 * s); w.translate(V(0, s * 1.65, .012)); o.append((w, "solder"))
    o += [(box(1.5, 0, 0, .95, 1.0, .015), "solder"), (box(1.45, 0, .02, .45, .6, .12), "brass")]; w = fillet_wedge(.6, .3, .11); w.translate(V(1.67, 0, .012)); o.append((w, "solder")); return o


def qfn(n, S, P, H, m):
    k = n // 4; o = [(box(0, 0, .02, S, S, H - .02), "ic")]; w0 = P * .52
    for q in range(4):
        for i in range(k):
            u = (i - (k - 1) / 2) * P
            its = [(box(S / 2 + .12, u, 0, .5, w0, .015), "solder"), (box(S / 2 - .1 + .008, u, .02, .2, w0 * .9, .2), "tin")]
            w = fillet_wedge(w0 * .9, .26, .2); w.translate(V(S / 2 + .008, u, .012)); its.append((w, "solder"))
            for s, c in its: s.rotate(V(), V(0, 0, 1), 90 * q); o.append((s, c))
    L = m.split("|"); h = S * .13
    for i, s in enumerate(L): o.append((text(s, 0, (len(L) - 1) * h * .8 - i * h * 1.6, H, 0, h, .012, width=S * .8), "mark"))
    o.append((cyl(-S / 2 + S * .11, S / 2 - S * .11, H, S * .035, .012), "mark")); return o


def antenna(size, colour, m, rot):
    L, W, H = size; col = "red" if colour == "red" else "blue"; end = .9 if colour == "red" else 1.25
    o = [(box(0, 0, .02, L - 2 * end, W, H - .02), "ceramic"), (box(0, 0, H, L - 2 * end, W * .98, .012), col)]
    if colour == "red": o.append((box(-(L / 2 - end) + .55, 0, H + .012, 1.05, W * .97, .006), "white"))
    for s in (-1, 1):
        o.append((box(s * (L / 2 - end / 2), 0, .02, end, W * 1.01, H + .01), "tin")); o.append((box(s * (L / 2 - end / 2 + .12), 0, 0, end + .55, W * 1.08, .015), "solder"))
        w = fillet_wedge(W * .9, .36, H * .6)
        if s < 0: w.rotate(V(), V(0, 0, 1), 180)
        w.translate(V(s * L / 2, 0, .012)); o.append((w, "solder"))
    o.append((text(m, .3 if colour == "red" else 0, 0, H + .012, 0, W * (.5 if colour == "red" else .42), .012), "white" if colour == "red" else "ic")); return o


def usb_c():
    """16-pin USB-C receptacle, 8.94 x 7.35 x 3.16 mm. Origin on the front shell leg line, +y out of the board."""
    W, H, L, t = 8.94, 3.16, 7.35, .3; yf = 2.6; yb = yf - L
    def ring(w, h, r, y, d): f = Part.Face(rrect(0, 0, w, h, r)); f.rotate(V(), V(1, 0, 0), 90); f.translate(V(0, y, H / 2)); return f.extrude(V(0, -d, 0))
    shell = ring(W, H, 1.25, yf, L).cut(ring(W - 2 * t, H - 2 * t, .97, yf + 1, L + .2))
    for s in (-1, 1): shell = shell.cut(box(s * 2.55, yb + 1.0, H - .6, 1.9, .55, 1)).cut(box(s * 3.2, yb + .5, H - .6, .5, 1.1, 1))
    dim = [(cyl(s * 1.75, yb + 2.6, H - .002, .32, .03), "tin") for s in (-1, 1)]
    ins = ring(W - 2 * t - .04, H - 2 * t - .04, .95, yb + 1.9, 1.85)
    tongue = box(0, yf - .6 - 2.4, H / 2 - .35, 6.7, 4.7, .7)
    o = [(shell, "steel"), (ins, "black"), (tongue, "black")] + dim
    for i in range(12):
        x = -2.75 + i * .5
        for s in (-1, 1): o.append((box(x, yf - .6 - 2.0, H / 2 + s * .36 - .02, .25, 3.3, .04), "pin"))
    yc = yb + .55 - 1.0                                             # contact tails
    for x, w in [(s * v, w) for s in (-1, 1) for v, w in ((3.2, .6), (2.4, .6), (1.75, .3), (1.25, .3), (.75, .3), (.25, .3))]:
        o.append((box(x, yb - .35, .02, w * .8, .9, .12), "tin")); o.append((box(x, yb - .28, 0, w, 1.45, .015), "solder"))
        z = fillet_wedge(w * .8, .22, .13); z.rotate(V(), V(0, 0, 1), -90); z.translate(V(x, yb - .8, .012)); o.append((z, "solder"))
    return o


def usb_legs(slot):
    """Shell legs with solder on both faces, model frame z, y relative to the front leg line."""
    o = []
    for s in (-1, 1):
        for y, l in ((0, 1.1), (-4.18, 1.6)):
            o.append((box(s * 4.32, y, -.05, .3, l * .82, T + .25), "steel"))
            pad = lambda z, h: slab(rrect(s * 4.32, y, 1.0, l + .5, .5, z), h).cut(slab(rrect(s * 4.32, y, .6, l, .3, z - .1), h + .2))
            o.append((pad(-CU, CU), "gold")); o.append((pad(T, CU), "gold")); o.append((slab(rrect(s * 4.32, y, .6, l, .3, 0), T), "solder"))
            for up in (0, 1):                                        # domed fillet
                a, b = rrect(s * 4.32, y, .94, l + .42, .46), rrect(s * 4.32, y, .42, l * .86, .2)
                z0, z1 = (T + CU, T + CU + .28) if up else (-CU, -CU - .16)
                a.translate(V(0, 0, z0)); b.translate(V(0, 0, z1)); o.append((Part.makeLoft([a, b], True, True), "solder"))
    return o


# ------------------------------------------------------------------ the document
o_items = {}


def add(doc, parent, label, items):
    """One tree object per component, coloured face by face."""
    sh = Part.makeCompound([s for s, c in items]); o = doc.addObject("Part::Feature", "".join(ch if ch.isalnum() else "_" for ch in label)); o.Label = label; o.Shape = sh
    parent.addObject(o); cols = []; o_items[(doc.Name, o.Name)] = [(s.copy(), c) for s, c in items]
    for s, c in items: cols += [COL[c] + (0.0,)] * len(s.Faces)
    if App.GuiUp:
        o.ViewObject.DiffuseColor = cols; o.ViewObject.LineWidth = 1
    return o


def group(doc, name):
    g = doc.addObject("App::Part", name.replace(" ", "_")); g.Label = name; return g


def gear(cx, cy, R, rot):
    pts = []
    for i in range(8):
        a = math.radians(i * 45 + 90)
        for d, r in ((-15, .76), (-9.5, 1), (9.5, 1), (15, .76)): pts.append(V(R * r * math.cos(a + math.radians(d)), R * r * math.sin(a + math.radians(d)), 0))
    f = Part.Face(Part.makePolygon(pts + [pts[0]])).cut(Part.Face(Part.Wire(Part.makeCircle(R * .27))))
    f = f.cut(Part.Face(Part.makePolygon([V(-R * .1, 0, 0), V(R * .1, 0, 0), V(R * .42, -R * 1.2, 0), V(-R * .42, -R * 1.2, 0), V(-R * .1, 0, 0)])))
    s = f.extrude(V(0, 0, SILK)); s.rotate(V(), V(0, 0, 1), -rot); s.translate(V(cx, cy, -SILK)); return s


def build(b):
    doc = App.newDocument(b["name"].replace("-", "_")); W, L = b["W"], b["L"]; Y = lambda y: L / 2 - y
    sheet = doc.addObject("Spreadsheet::Sheet", "Dimensions")
    rows = [("pcb_thickness", T, "ESTIMATE, not published by the maker; change this cell to match a measured board"), ("board_width", W, ""), ("board_length", L, ""),
            ("row_spacing", b["row"], "between the two rows of header holes"), ("first_pin_from_usb_edge", b["y1"], ""), ("pin_pitch", PITCH, "")]
    for i, (k, v, n) in enumerate(rows, 1):
        sheet.set("A%d" % i, k); sheet.set("B%d" % i, "=%s mm" % v); sheet.setAlias("B%d" % i, k); sheet.set("C%d" % i, n)
    for i, k in ((2, "board_width"), (3, "board_length"), (4, "row_spacing"), (5, "first_pin_from_usb_edge"), (6, "pin_pitch")): sheet.set("C%d" % i, (sheet.getContents("C%d" % i).lstrip("'") + " (information; edit boards.py to change)").strip())
    doc.recompute()
    allp = pins(b); r = b["hole"] / 2; hw = W / 2
    # --- board blank: outline minus header holes, castellations, inner holes, shell slots and pegs
    f = Part.Face(Part.makePolygon([V(-hw, -L / 2, 0), V(hw, -L / 2, 0), V(hw, L / 2, 0), V(-hw, L / 2, 0), V(-hw, -L / 2, 0)]))
    disc = lambda x, y, q: Part.Face(Part.Wire(Part.makeCircle(q, V(x, y, 0))))
    cuts, cu = [], []
    pad_w, pin_in = 1.6, b["row"] / 2 - .8
    for num, p, x, y, kind in allp:
        s = 1 if x > 0 else -1
        if kind == "header":
            xe = s * hw; xo = s * (b["row"] / 2 + b["edge_off"]); cuts += [disc(x, Y(y), r), disc(xo, Y(y), r)]
            land = Part.Face(rrect(s * (pin_in + hw + 1.2) / 2, Y(y), hw + 1.2 - pin_in, pad_w, .8)).common(f).cut(disc(x, Y(y), r)).cut(disc(xo, Y(y), r)); cu.append(land)
        elif kind == "hole": cuts.append(disc(x, Y(y), .46)); cu.append(disc(x, Y(y), .72).cut(disc(x, Y(y), .46)))
    for s in (-1, 1):
        for y, l in ((b["usb_slot"], 1.1), (b["usb_slot"] + 4.18, 1.6)): cuts.append(Part.Face(rrect(s * 4.32, Y(y), .6, l, .3)))
        cuts.append(disc(s * 2.89, Y(b["usb_slot"] + 3.65), .33))
    f = f.cut(cuts)
    base = doc.addObject("Part::Feature", "Board_outline"); base.Label = "Board outline (2D)"; base.Shape = f
    top = group(doc, "Top side"); bot = group(doc, "Underside"); brd = group(doc, "Board")
    pcb = doc.addObject("Part::Extrusion", "PCB"); pcb.Label = "PCB FR4 black"; pcb.Base = base; pcb.DirMode = "Custom"; pcb.Dir = V(0, 0, 1); pcb.Solid = True; pcb.setExpression("LengthFwd", "Dimensions.pcb_thickness")
    # plated walls of all holes, following the board thickness
    ring = []
    for num, p, x, y, kind in allp:
        s = 1 if x > 0 else -1
        if kind == "header":
            ring.append(disc(x, Y(y), r).cut(disc(x, Y(y), r - .03))); xo = s * (b["row"] / 2 + b["edge_off"])
            ring.append(disc(xo, Y(y), r).cut(disc(xo, Y(y), r - .03)).common(Part.Face(Part.makePolygon([V(-hw, -L / 2, 0), V(hw, -L / 2, 0), V(hw, L / 2, 0), V(-hw, L / 2, 0), V(-hw, -L / 2, 0)]))))
        elif kind == "hole": ring.append(disc(x, Y(y), .46).cut(disc(x, Y(y), .43)))
    rb = doc.addObject("Part::Feature", "Barrels_2D"); rb.Label = "Hole plating (2D)"; rb.Shape = Part.makeCompound([q for c in ring for q in c.Faces])
    bar = doc.addObject("Part::Extrusion", "Barrels"); bar.Label = "Hole plating"; bar.Base = rb; bar.DirMode = "Custom"; bar.Dir = V(0, 0, 1); bar.Solid = True; bar.setExpression("LengthFwd", "Dimensions.pcb_thickness")
    for o in (base, rb, pcb, bar): brd.addObject(o)
    top.setExpression("Placement.Base.z", "Dimensions.pcb_thickness")
    doc.recompute()
    if App.GuiUp:
        base.ViewObject.Visibility = rb.ViewObject.Visibility = False
        for o, c in ((pcb, "pcb"), (bar, "gold")): o.ViewObject.ShapeColor = COL[c]; o.ViewObject.LineWidth = 1
    # --- copper and print, top side (z = 0 is the board face inside this group)
    add(doc, top, "Header pads top", [(c.extrude(V(0, 0, CU)), "gold") for c in cu])
    if b["silk"]: add(doc, top, "Silkscreen top", [(text(s, x, Y(y), 0, rot, h, SILK), "silk") for s, x, y, rot, h in b["silk"]])
    # --- underside
    under = [(c.extrude(V(0, 0, -CU)), "gold") for c in cu]
    for num, p, x, y, kind in allp:
        if kind == "pad": under.append((cyl(x, Y(y), -CU, .625, CU), "gold"))
        if kind == "batt": q = slab(rrect(x, Y(y), 2.1, 2.1, .42), CU); q.translate(V(0, 0, -CU)); under.append((q, "gold"))
    if b.get("jumper"):
        x, y, a, d = b["jumper"]
        for s in (-1, 1): under.append((box(x + s * d / 2 * math.cos(math.radians(a)), Y(y) + s * d / 2 * math.sin(math.radians(a)), -CU, .8, .65, CU), "gold"))
    add(doc, bot, "Pads underside", under)
    sk = [(text(s, x, Y(y), 0, rot, h, SILK, True), "silk") for s, x, y, rot, h in b["silkb"]]
    for s, x, y, w, h, th in b["boxb"]:
        ws = text_wires(s, th); bb = Part.makeCompound(ws).BoundBox
        fc = Part.Face(Part.makePolygon([V(-w / 2, -h / 2, 0), V(w / 2, -h / 2, 0), V(w / 2, h / 2, 0), V(-w / 2, h / 2, 0), V(-w / 2, -h / 2, 0)])).cut(Part.makeFace(ws, "Part::FaceMakerBullseye"))
        q = fc.extrude(V(0, 0, SILK)).mirror(V(), V(1, 0, 0)); q.translate(V(x, Y(y), -SILK)); sk.append((q, "silk"))
    if b.get("gear"): x, y, R, a = b["gear"]; sk.append((gear(x, Y(y), R, a), "silk"))
    add(doc, bot, "Silkscreen underside", sk)
    # --- USB connector
    u = usb_c(); [s.translate(V(0, Y(b["usb_slot"]), 0)) for s, c in u]; add(doc, top, "USB1 USB-C 16-pin receptacle", u)
    legs = usb_legs(b); [s.translate(V(0, Y(b["usb_slot"]), -T)) for s, c in legs]; add(doc, top, "USB1 shell legs and solder", legs)
    # --- all other parts
    seen = {}
    for kind, x, y, rot, label, mark in b["parts"]:
        if kind == "ANT": it = antenna(b["ant"]["size"], b["ant"]["color"], mark, rot)
        elif kind.startswith("QFN"): n, s, p = kind[3:].split("_"); it = qfn(int(n), float(s.split("x")[0]), float(p[1:]), .85, mark)
        else: it = globals()["part_" + kind](mark)
        for s, c in it: s.rotate(V(), V(0, 0, 1), rot); s.translate(V(x, Y(y), 0))
        base_l = label or {"C": "Capacitor ", "R": "Resistor ", "L": "Inductor "}.get(kind[0], "") + kind[1:]
        seen[base_l] = seen.get(base_l, 0) + 1
        add(doc, top, base_l if label and seen[base_l] == 1 and kind[:2] != "PA" and label != "C 0402" else "%s #%d" % (base_l, seen[base_l]), it)
    doc.recompute(); return doc, [brd, top, bot]


def build_header(n):
    """Pin header under a module: origin on pin 1 at the face of the carrier board, pins run towards -y."""
    doc = App.newDocument("PinHeader_1x%02d" % n); g = group(doc, "Pin header 1x%02d" % n); hous, pin_, sol = [], [], []
    for i in range(n):
        y = -i * PITCH; c = .35; a = 1.27
        p = [V(-a + c, y - a, 0), V(a - c, y - a, 0), V(a, y - a + c, 0), V(a, y + a - c, 0), V(a - c, y + a, 0), V(-a + c, y + a, 0), V(-a, y + a - c, 0), V(-a, y - a + c, 0)]
        hous.append(Part.Face(Part.makePolygon(p + [p[0]])).extrude(V(0, 0, 2.54)))
        q = box(0, y, -5.5, .64, .64, 5.5 + 2.54 + 3.0); q = q.makeChamfer(.15, [e for e in q.Edges if e.BoundBox.ZLength < 1e-6]); pin_.append((q, "pin"))
        sol.append((cone_fillet(0, y, 2.54 + T + CU, .36, .72, .75), "solder"))
    h = hous[0].multiFuse(hous[1:]).removeSplitter(); h = h.cut(Part.makeCompound([box(0, -i * PITCH, -.1, .64, .64, 3) for i in range(n)]))
    add(doc, g, "Header body 2.54 mm", [(h, "black")]); add(doc, g, "Pins 0.64 mm square", pin_); add(doc, g, "Solder joints on the module", sol)
    doc.recompute(); return doc, [g]


def save(doc, tops, name):
    """Save the FreeCAD file, then write the STEP from a flat copy with one single-coloured shape per part and colour.
    KiCad drops or blackens faces when one solid group carries several colours, so the STEP avoids that."""
    import FreeCADGui as Gui, ImportGui
    os.makedirs(ROOT + "/freecad", exist_ok=True); d = ROOT + "/3dmodels/ESP32-SuperMini.3dshapes"; os.makedirs(d, exist_ok=True)
    v = Gui.getDocument(doc.Name).ActiveView; v.viewIsometric(); v.fitAll()
    doc.saveAs(ROOT + "/freecad/%s.FCStd" % name)
    flat = App.newDocument("flat_" + doc.Name); out = []
    def put(label, shape, colour):
        o = flat.addObject("Part::Feature", "p"); o.Label = label; o.Shape = shape; o.ViewObject.ShapeColor = COL[colour]; out.append(o)
    for g in tops:
        z = g.Placement.Base.z
        for o in g.Group:
            its = o_items.get((doc.Name, o.Name))
            if its is None:
                if o.TypeId == "Part::Extrusion": put(o.Label, o.Shape.copy(), "pcb" if o.Name == "PCB" else "gold")
                continue
            by = {}
            for s, c in its:
                for q in s.Solids:
                    if q.Volume < 0: q.reverse()
                    q.translate(V(0, 0, z)); by.setdefault(c, []).append(q)
            for c, q in by.items(): put("%s, %s" % (o.Label, c), q[0] if len(q) == 1 else Part.makeCompound(q), c)
    flat.recompute(); ImportGui.export(out, d + "/%s.step" % name); App.closeDocument(flat.Name)


def main():
    want = [w for w in os.environ.get("SUPERMINI_BOARDS", "C3,S3,C6,H2,C5,8,9,10").split(",") if w]
    for k in want:
        t0 = time.time()
        if k in BOARDS: b = BOARDS[k]; doc, tops = build(b); name = b["name"]
        else: doc, tops = build_header(int(k)); name = "SuperMini_PinHeader_1x%02d" % int(k)
        bad = [(o.Label, [o_items[(doc.Name, o.Name)][i][1] + " %d" % i for i in range(len(o_items.get((doc.Name, o.Name), []))) if not o_items[(doc.Name, o.Name)][i][0].isValid()][:3]) for o in doc.Objects if hasattr(o, "Shape") and o.TypeId.startswith("Part::") and not o.Shape.isValid()]
        save(doc, tops, name); say("BUILT", name, len(doc.Objects), "objects,", "INVALID %s" % bad if bad else "all shapes valid,", "%.0f s" % (time.time() - t0))


def _run():
    code = 0
    try: main()
    except Exception: say(traceback.format_exc()); code = 1
    sys.stdout.flush(); sys.stderr.flush(); os._exit(code)


if App.GuiUp:
    from PySide import QtCore
    QtCore.QTimer.singleShot(1500, _run)
else:
    print("Open this script with FreeCAD's window (freecad, or xvfb-run -a freecad), because colours are lost without it.")
