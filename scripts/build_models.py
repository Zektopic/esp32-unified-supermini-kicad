"""Build the FreeCAD models (.FCStd) and STEP files of all boards from boards.py.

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
T = 1.0                      # board thickness in mm, also in the Dimensions sheet of each model; a board can bring its own (key T)
SILK, CU = 0.02, 0.035       # drawn thickness of print and copper

COL = dict(pcb=(.05, .06, .07), pcb_blue=(.02, .24, .52), gold=(.85, .66, .25), silk=(.93, .94, .95), solder=(.74, .75, .77), steel=(.72, .72, .74), black=(.10, .10, .11), ic=(.16, .16, .18),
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


def part_PAD0201(m): return [(box(s * .33, 0, 0, .38, .36, .03), "solder") for s in (-1, 1)]
def part_PAD1(m): return [(box(0, 0, 0, .38, .36, .03), "solder")]


def ends(L, W, h, pads, foot=.3):
    """Pads and solder ramps for a part without leads: pads = [(sign along x, y, pad width)], body half length L / 2."""
    o = []
    for s, y, w in pads:
        o.append((box(s * (L / 2 - .02 + foot / 2 - .15), y, 0, foot + .3, w, .015), "solder")); q = fillet_wedge(w * .86, foot * .8, h)
        if s < 0: q.rotate(V(), V(0, 0, 1), 180)
        q.translate(V(s * L / 2, y, .012)); o.append((q, "solder"))
    return o


def part_BTN3(m):
    """Low 2.4 x 1.7 mm push button with two feet at each end."""
    o = [(slab(rrect(0, 0, 2.4, 1.72, .12, .02), .33), "black"), (slab(rrect(0, 0, 2.4, 1.72, .12, .35), .05).cut(slab(rrect(0, 0, 2.26, 1.58, .1, .3), .2)), "steel"),
         (slab(rrect(0, 0, 1.75, 1.25, .3, .35), .1), "steel"), (cyl(0, 0, .45, .28, .1), "plunger")]
    for sx in (-1, 1):
        for y in (-.38, .38): o.append((box(sx * 1.38, y, .02, .5, .45, .1), "tin"))
    return o + ends(3.26, 1.72, .1, [(sx, y, .52) for sx in (-1, 1) for y in (-.38, .38)], .14)


def part_LED1010(m):
    o = [(box(0, 0, .02, 1.0, 1.0, .2), "white"), (box(0, 0, .22, .96, .96, .4), "lens"), (box(-.36, -.36, .62, .12, .12, .012), "ledg")]
    return o + ends(1.0, 1.0, .16, [(sx, y, .4) for sx in (-1, 1) for y in (-.3, .3)], .2)


def part_BTB40(m):
    """40-pin 0.4 mm board-to-board receptacle, long side along x."""
    f = box(0, 0, .04, 10.2, 2.1, .76).cut(box(0, 0, .22, 8.9, 1.42, 1)).fuse(box(0, 0, .04, 7.9, .62, .7)).removeSplitter()
    o = [(f, "black")]
    for i in range(20):
        x = (i - 9.5) * .4
        for s in (-1, 1):
            o += [(box(x, s * 1.16, .02, .16, .62, .1), "tin"), (box(x, s * .62, .3, .14, .2, .42), "pin"), (box(x, s * 1.30, 0, .22, .62, .015), "solder")]
            q = fillet_wedge(.15, .14, .09); q.rotate(V(), V(0, 0, 1), 90 * s); q.translate(V(x, s * 1.47, .012)); o.append((q, "solder"))
    for sx in (-1, 1):
        for sy in (-1, 1): o += [(box(sx * 4.85, sy * 1.2, .02, .9, .5, .42), "tin"), (box(sx * 4.8, sy * 1.32, 0, 1.0, .55, .015), "solder")]
        o.append((box(sx * 5.22, 0, .02, .25, .8, .4), "tin"))
    return o


def part_IPEX4(m):
    """MHF4 / IPEX-4 receptacle, 2.0 x 2.0 mm: ground tabs along y, signal and spare tab along x."""
    o = [(box(0, 0, .02, 2.0, 1.7, .22), "black"), (cyl(0, 0, .24, .16, .3), "brass"), (cyl(0, 0, .24, .8, .33).cut(cyl(0, 0, .2, .68, .5)), "brass")]
    for s in (-1, 1):
        o += [(box(0, s * .93, .02, 1.95, .24, .3), "tin"), (box(0, s * 1.02, 0, 2.05, .5, .015), "solder"), (box(s * 1.1, 0, .02, .4, .5, .1), "tin"), (box(s * 1.12, 0, 0, .55, .62, .015), "solder")]
        q = fillet_wedge(1.9, .14, .18); q.rotate(V(), V(0, 0, 1), 90 * s); q.translate(V(0, s * 1.05, .012)); o.append((q, "solder"))
    return o + ends(2.6, .5, .08, [(s, 0, .5) for s in (-1, 1)], .12)


def part_SOD123FL(m):
    """Flat-lead SOD-123 diode, cathode band on the left."""
    o = [body(2.75, 1.7, .04, 1.0), (box(-1.05, 0, 1.0, .25, 1.5, .012), "mark")]
    for s in (-1, 1): o.append((box(s * 1.58, 0, .02, .5, 1.0, .15), "tin"))
    return o + ends(3.66, 1.0, .14, [(s, 0, 1.05) for s in (-1, 1)], .22)


def dfn2(L, W, H): return [(box(0, 0, .02, L, W, H - .02), "ic"), (box(-L / 2 + .16, 0, H, .1, W * .9, .012), "mark")] + ends(L, W, .12, [(s, 0, W * .8) for s in (-1, 1)], .16)
def part_DFN1610(m): return dfn2(1.6, 1.0, .5)
def part_DFN1006(m): return dfn2(1.0, .6, .45)
def part_L2016(m): return [(box(0, 0, .02, 2.0, 1.6, .98), "ic")] + ends(2.0, 1.6, .3, [(s, 0, 1.45) for s in (-1, 1)], .14)
def part_CMC1210(m): return [(box(0, 0, .02, 1.25, 1.0, .5), "ic")] + [(box(sx * .55, sy * .27, .02, .17, .3, .51), "tin") for sx in (-1, 1) for sy in (-1, 1)] + ends(1.25, 1.0, .2, [(sx, y, .3) for sx in (-1, 1) for y in (-.27, .27)], .14)


def part_SOT563(m):
    """Six flat leads, pin 1 top left."""
    o = [body(1.2, 1.6, .03, .57), (cyl(-.38, .58, .57, .08, .012), "mark")]
    for sx in (-1, 1):
        for y in (-.5, 0, .5): o.append((box(sx * .7, y, .02, .28, .22, .12), "tin"))
    return o + ends(1.66, 1.6, .1, [(sx, y, .26) for sx in (-1, 1) for y in (-.5, 0, .5)], .16)


def part_SOT523(m):
    """Single lead towards the USB side, two leads on the other side."""
    o = [body(1.6, .8, .04, .75)]
    for x, d in ((0, 90), (-.5, -90), (.5, -90)): o += turn(gull(.4, x if d < 0 else -x, 1, .28, .7, .40, .28), d)
    return o


def part_SON8(m):
    """8 x 6 mm WSON-8 flash, pin 1 top left with the long side along x."""
    o = [(box(0, 0, .02, 8.0, 6.0, .73), "ic"), (cyl(-3.35, 2.35, .75, .2, .012), "mark")]
    for i, t in enumerate(m.split("|")): o.append((text(t, 0, .62 - i * 1.5, .75, 0, .85, .012, width=6), "mark"))
    for sx in (-1, 1):
        for i in range(4): o.append((box(sx * 3.82, (i - 1.5) * 1.27, .02, .38, .4, .2), "tin"))
    return o + ends(8.02, 6, .2, [(sx, (i - 1.5) * 1.27, .42) for sx in (-1, 1) for i in range(4)], .2)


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


def usb_legs(b):
    """Shell legs with solder on both faces, model frame z, y relative to the front leg line."""
    o = []
    if b.get("usb_flush"):                                       # thick board: the legs end inside the slots
        for s in (-1, 1):
            for y, l in zip((0, -4.18), b["usb_slots"]):
                o.append((box(s * 4.32, y, .25, .3, l * .82, T - .05), "steel")); ring = lambda z: slab(rrect(s * 4.32, y, 1.05, l + .6, .52, z), CU).cut(slab(rrect(s * 4.32, y, .6, l, .3, z - .1), .3))
                o += [(ring(-CU), "gold"), (ring(T), "gold"), (slab(rrect(s * 4.32, y, .6, l, .3, .15), T - .15), "solder")]
                a, c = rrect(s * 4.32, y, .94, l + .42, .46), rrect(s * 4.32, y, .42, l * .86, .2)
                a.translate(V(0, 0, T + CU)); c.translate(V(0, 0, T + CU + .28)); o.append((Part.makeLoft([a, c], True, True), "solder"))
        return o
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


def underside(items):
    """Turn a part built on z = 0 over, so that it hangs below z = 0 and still reads the right way from below."""
    for s, c in items: s.rotate(V(), V(0, 1, 0), 180)
    return items


def strokes(lines, dots, rings, L):
    """Silkscreen lines, dots and circles as one flat face set."""
    o = []
    for x1, y1, x2, y2, w in lines:
        d = math.hypot(x2 - x1, y2 - y1); q = box(0, 0, 0, d + w, w, 1).Faces[4] if w <= .15 else Part.Face(rrect(0, 0, d + w, w, w / 2)); q.rotate(V(), V(0, 0, 1), math.degrees(math.atan2(y1 - y2, x2 - x1))); q.translate(V((x1 + x2) / 2, L / 2 - (y1 + y2) / 2, 0)); o.append(q)
    for x, y, r in dots: o.append(Part.Face(Part.Wire(Part.makeCircle(r, V(x, L / 2 - y, 0)))))
    for x, y, r, w in rings: c = V(x, L / 2 - y, 0); o.append(Part.Face(Part.Wire(Part.makeCircle(r + w / 2, c))).cut(Part.Face(Part.Wire(Part.makeCircle(r - w / 2, c)))))
    return o[0].multiFuse(o[1:]).removeSplitter()


pcb_colour = {}


def build(b):
    global T
    T = b.get("T", 1.0)
    doc = App.newDocument(b["name"].replace("-", "_")); W, L = b["W"], b["L"]; Y = lambda y: L / 2 - y
    mask = "pcb_" + b["mask"] if b.get("mask") else "pcb"; pcb_colour[doc.Name] = mask
    sheet = doc.addObject("Spreadsheet::Sheet", "Dimensions")
    rows = [("pcb_thickness", T, "ESTIMATE%s, not published by the maker; change this cell to match a measured board" % (" from two photos" if "T" in b else "")), ("board_width", W, ""), ("board_length", L, ""),
            ("row_spacing", b["row"], "between the two rows of header holes"), ("first_pin_from_usb_edge", b["y1"], ""), ("pin_pitch", PITCH, "")]
    for i, (k, v, n) in enumerate(rows, 1):
        sheet.set("A%d" % i, k); sheet.set("B%d" % i, "=%s mm" % v); sheet.setAlias("B%d" % i, k); sheet.set("C%d" % i, n)
    for i, k in ((2, "board_width"), (3, "board_length"), (4, "row_spacing"), (5, "first_pin_from_usb_edge"), (6, "pin_pitch")): sheet.set("C%d" % i, (sheet.getContents("C%d" % i).lstrip("'") + " (information; edit boards.py to change)").strip())
    doc.recompute()
    allp = pins(b); r = b["hole"] / 2; hw = W / 2
    # --- board blank: outline minus header holes, castellations, inner holes, shell slots and pegs
    blank = Part.Face(rrect(0, 0, W, L, b["radius"]) if b.get("radius") else Part.makePolygon([V(-hw, -L / 2, 0), V(hw, -L / 2, 0), V(hw, L / 2, 0), V(-hw, L / 2, 0), V(-hw, -L / 2, 0)])); f = blank
    disc = lambda x, y, q: Part.Face(Part.Wire(Part.makeCircle(q, V(x, y, 0))))
    cuts, cu = [], []
    pad_w, pin_in = 1.6, b["row"] / 2 - .8
    for num, p, x, y, kind in allp:
        s = 1 if x > 0 else -1
        if kind == "header":
            xe = s * hw; xo = s * (b["row"] / 2 + b["edge_off"]); cuts += [disc(x, Y(y), r), disc(xo, Y(y), r)]
            if b.get("land"):                                    # round pad with a narrower neck to the edge
                d, w = b["land"]; land = disc(x, Y(y), d / 2).fuse(Part.Face(rrect((x + s * (hw + 1)) / 2, Y(y), abs(x - s * (hw + 1)), w, .01))).removeSplitter()
            else: land = Part.Face(rrect(s * (pin_in + hw + 1.2) / 2, Y(y), hw + 1.2 - pin_in, pad_w, .8))
            cu.append(land.common(f).cut(disc(x, Y(y), r)).cut(disc(xo, Y(y), r)))
        elif kind == "hole": cuts.append(disc(x, Y(y), .46)); cu.append(disc(x, Y(y), .72).cut(disc(x, Y(y), .46)))
    for s in (-1, 1):
        for y, l in zip((b["usb_slot"], b["usb_slot"] + 4.18), b.get("usb_slots", (1.1, 1.6))): cuts.append(Part.Face(rrect(s * 4.32, Y(y), .6, l, .3)))
        cuts.append(disc(s * 2.89, Y(b["usb_slot"] + 3.65), .33))
    cuts += [disc(x, Y(y), q) for x, y, q in b.get("holes", [])]
    f = f.cut(cuts)
    base = doc.addObject("Part::Feature", "Board_outline"); base.Label = "Board outline (2D)"; base.Shape = f
    top = group(doc, "Top side"); bot = group(doc, "Underside"); brd = group(doc, "Board")
    pcb = doc.addObject("Part::Extrusion", "PCB"); pcb.Label = "PCB FR4 " + b.get("mask", "black"); pcb.Base = base; pcb.DirMode = "Custom"; pcb.Dir = V(0, 0, 1); pcb.Solid = True; pcb.setExpression("LengthFwd", "Dimensions.pcb_thickness")
    # plated walls of all holes, following the board thickness
    ring = []
    for num, p, x, y, kind in allp:
        s = 1 if x > 0 else -1
        if kind == "header":
            ring.append(disc(x, Y(y), r).cut(disc(x, Y(y), r - .03))); xo = s * (b["row"] / 2 + b["edge_off"])
            ring.append(disc(xo, Y(y), r).cut(disc(xo, Y(y), r - .03)).common(blank))
        elif kind == "hole": ring.append(disc(x, Y(y), .46).cut(disc(x, Y(y), .43)))
    rb = doc.addObject("Part::Feature", "Barrels_2D"); rb.Label = "Hole plating (2D)"; rb.Shape = Part.makeCompound([q for c in ring for q in c.Faces])
    bar = doc.addObject("Part::Extrusion", "Barrels"); bar.Label = "Hole plating"; bar.Base = rb; bar.DirMode = "Custom"; bar.Dir = V(0, 0, 1); bar.Solid = True; bar.setExpression("LengthFwd", "Dimensions.pcb_thickness")
    for o in (base, rb, pcb, bar): brd.addObject(o)
    top.setExpression("Placement.Base.z", "Dimensions.pcb_thickness")
    doc.recompute()
    if App.GuiUp:
        base.ViewObject.Visibility = rb.ViewObject.Visibility = False
        for o, c in ((pcb, mask), (bar, "gold")): o.ViewObject.ShapeColor = COL[c]; o.ViewObject.LineWidth = 1
    # --- copper and print, top side (z = 0 is the board face inside this group)
    add(doc, top, "Header pads top", [(c.extrude(V(0, 0, CU)), "gold") for c in cu])
    if b["silk"]: add(doc, top, "Silkscreen top", [(text(s, x, Y(y), 0, rot, h, SILK), "silk") for s, x, y, rot, h in b["silk"]])
    if b.get("lines"): add(doc, top, "Silkscreen lines top", [(q.extrude(V(0, 0, SILK)), "silk") for q in strokes(b["lines"], b["dots"], b["rings"], L).Faces])
    # --- underside
    under = [(c.extrude(V(0, 0, -CU)), "gold") for c in cu]
    for num, p, x, y, kind in allp:
        if kind == "pad": under.append((cyl(x, Y(y), -CU, b.get("pad_d", 1.25) / 2, CU), "gold"))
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
    if b.get("linesb"): add(doc, bot, "Silkscreen lines underside", [(q.extrude(V(0, 0, -SILK)), "silk") for q in strokes(b["linesb"], b["dotsb"], b["rings"], L).Faces])
    # --- USB connector
    u = usb_c(); [s.translate(V(0, Y(b["usb_slot"]), 0)) for s, c in u]; add(doc, top, "USB1 USB-C 16-pin receptacle", u)
    legs = usb_legs(b); [s.translate(V(0, Y(b["usb_slot"]), -T)) for s, c in legs]; add(doc, top, "USB1 shell legs and solder", legs)
    # --- all other parts
    seen = {}
    for side, (kind, x, y, rot, label, mark) in [(top, q) for q in b["parts"]] + [(bot, q) for q in b.get("partsb", [])]:
        if kind == "ANT": it = antenna(b["ant"]["size"], b["ant"]["color"], mark, rot)
        elif kind.startswith("QFN"): n, s, p = kind[3:].split("_"); it = qfn(int(n), float(s.split("x")[0]), float(p[1:]), .85, mark)
        else: it = globals()["part_" + kind](mark)
        for s, c in it: s.rotate(V(), V(0, 0, 1), rot)
        if side is bot: underside(it)
        for s, c in it: s.translate(V(x, Y(y), 0))
        base_l = label or {"C": "Capacitor ", "R": "Resistor ", "L": "Inductor "}.get(kind[0], "") + kind[1:]
        seen[base_l] = seen.get(base_l, 0) + 1
        add(doc, side, base_l if label and seen[base_l] == 1 and kind[:2] != "PA" and label != "C 0402" else "%s #%d" % (base_l, seen[base_l]), it)
    doc.recompute(); return doc, [brd, top, bot]


def build_header(n, thick=1.0):
    """Pin header under a module: origin on pin 1 at the face of the carrier board, pins run towards -y."""
    global T
    T = thick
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
                if o.TypeId == "Part::Extrusion": put(o.Label, o.Shape.copy(), pcb_colour[doc.Name] if o.Name == "PCB" else "gold")
                continue
            by = {}
            for s, c in its:
                for q in s.Solids:
                    if q.Volume < 0: q.reverse()
                    q.translate(V(0, 0, z)); by.setdefault(c, []).append(q)
            for c, q in by.items(): put("%s, %s" % (o.Label, c), q[0] if len(q) == 1 else Part.makeCompound(q), c)
    flat.recompute(); ImportGui.export(out, d + "/%s.step" % name); App.closeDocument(flat.Name)


def main():
    want = [w for w in os.environ.get("SUPERMINI_BOARDS", "C3,S3,C6,H2,C5,S31,8,9,10,S31-header").split(",") if w]
    for k in want:
        t0 = time.time()
        if k in BOARDS: b = BOARDS[k]; doc, tops = build(b); name = b["name"]
        elif k.endswith("-header"): b = BOARDS[k[:-7]]; doc, tops = build_header(len(b["left"]), b["T"]); name = b["header"]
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
