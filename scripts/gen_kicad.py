#!/usr/bin/env python3
"""Write the KiCad symbol library and footprints from boards.py (KiCad 8 file format, opens in 8, 9 and 10)."""
import os, re, sys, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boards import BOARDS, PITCH, pins

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LIB = "ESP32-SuperMini"
M3D = "${ESP32_SUPERMINI_DIR}/3dmodels/ESP32-SuperMini.3dshapes/"
URL = "https://github.com/Zektopic/esp32-unified-supermini-kicad"
DATASHEET = {k: "https://documentation.espressif.com/esp32-s31_datasheet_en.pdf" if k == "S31" else "https://www.espressif.com/sites/default/files/documentation/esp32-%s_datasheet_en.pdf" % k.lower() for k in BOARDS}
RADIO = dict(C3="Wi-Fi 4, Bluetooth 5 LE, RISC-V", S3="Wi-Fi 4, Bluetooth 5 LE, dual-core Xtensa LX7, 2 MB PSRAM", C6="Wi-Fi 6, Bluetooth 5 LE, 802.15.4 (Zigbee/Thread), RISC-V",
             H2="Bluetooth 5 LE, 802.15.4 (Zigbee/Thread), no Wi-Fi, RISC-V", C5="dual-band 2.4/5 GHz Wi-Fi 6, Bluetooth 5 LE, 802.15.4 (Zigbee/Thread), RISC-V",
             S31="Wi-Fi 6 (2.4 GHz), Bluetooth 5.4 LE and Classic, 802.15.4 (Zigbee/Thread), dual-core RISC-V, 16 or 32 MB PSRAM")
f = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"
uid = lambda *a: str(uuid.uuid5(uuid.NAMESPACE_URL, URL + "/" + "/".join(map(str, a))))


def pin_name(p):
    m = re.search(r"labelled (\w+)", p[3])
    if m: return "%s/%s" % (p[0], m.group(1))
    m = re.match(r"UART0 (TX|RX)", p[3])
    return "%s/%s" % (p[0], m.group(1)) if m else p[0]


def alternates(p):
    return re.findall(r"ADC\d_CH\d(?:_[PN])?|DAC_CH\d|TOUCH_CH\d|USB_D[-+]|MT(?:MS|DI|DO|CK)", p[3].replace("USB D", "USB_D"))


# ------------------------------------------------------------------ symbols
def symbol(b, variant):
    allp = [q for q in pins(b) if variant == "" or q[4] == "header"]
    hdr = [q for q in allp if q[4] == "header"]; extra = [q for q in allp if q[4] != "header"]
    n = len(b["left"]); name = b["name"] + variant
    left = hdr[:n]; right = hdr[n:][::-1]
    el = [q for q in extra if q[4] != "batt"]; batt = [q for q in extra if q[4] == "batt"]
    half = (len(el) + 1) // 2; el, er = el[:half], el[half:]
    if len(er) and er[-1][1][0] in ("IO12", "IO13", "IO26", "IO27"): pass
    left += ([None] + el if el else []); right += ([None] + er if er else [])
    while len(left) < len(right): left.append(None)
    while len(right) < len(left): right.append(None)
    if batt: left += [None, batt[0]]; right += [None, batt[1]]
    rows = len(left); H = (rows + 1) * 2.54; top = round(H / 2 / 2.54) * 2.54; W = 12.7
    fp = "%s:%s_THT%s" % (LIB, b["name"], variant)
    eff = "(effects (font (size 1.27 1.27))%s)"
    o = ['\t(symbol "%s" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)' % name]
    def prop(k, v, x, y, extra=""): o.append('\t\t(property "%s" "%s" (at %s %s 0) %s)' % (k, v, f(x), f(y), eff % extra))
    prop("Reference", "U", -W, top + 1.27, " (justify left bottom)")
    prop("Value", name, W, top - H - 1.27, " (justify right top)")
    prop("Footprint", fp, 0, top - H - 5.08, " (hide yes)")
    prop("Datasheet", DATASHEET[b["key"]], 0, top - H - 7.62, " (hide yes)")
    d = "%s development board, %s, USB-C, %s mm, header pins%s" % (b["title"], RADIO[b["key"]], b["nominal"], " only" if variant else (" plus every inner and underside pad" if extra else ""))
    prop("Description", d, 0, top - H - 10.16, " (hide yes)")
    prop("ki_keywords", "ESP32 %s %s Espressif module dev board %s" % (b["chip"], b.get("words", "SuperMini Super Mini"), "Zigbee Thread BLE" if b["key"] in ("H2", "C6", "C5") else "WiFi BLE Zigbee Thread" if b["key"] == "S31" else "WiFi BLE"), 0, 0, " (hide yes)")
    prop("ki_fp_filters", b["name"] + "*", 0, 0, " (hide yes)")
    o.append('\t\t(symbol "%s_0_1"\n\t\t\t(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))' % (name, f(-W), f(top), f(W), f(top - H)))
    o.append('\t\t\t(text "%s\\n%s" (at 0 %s 0) (effects (font (size 1.27 1.27) bold)))\n\t\t)' % (b["chip"], b.get("short", "SuperMini"), f(top - H / 2 if not extra else top - (n + 1) * 2.54 / 2)))
    o.append('\t\t(symbol "%s_1_1"' % name)
    for col, x, a in ((left, -W - 2.54, 0), (right, W + 2.54, 180)):
        for i, q in enumerate(col):
            if q is None: continue
            num, p = q[0], q[1]
            alt = "".join(' (alternate "%s" %s line)' % (t, "input" if t.startswith("ADC") else "bidirectional") for t in alternates(p))
            o.append('\t\t\t(pin %s line (at %s %s %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.27 1.27))))%s)'
                     % (p[2], f(x), f(top - (i + 1) * 2.54), a, pin_name(p), num, alt))
    o.append("\t\t)\n\t)")
    return "\n".join(o)


# --------------------------------------------------------------- footprints
def footprint(b, style, variant=""):
    """style THT = module on pin headers, SMD = module soldered flat by its castellated edge."""
    name = "%s_%s%s" % (b["name"], style, "" if style == "SMD" else variant); W, L, row, y1 = b["W"], b["L"], b["row"], b["y1"]
    ox, oy = (-row / 2, y1) if style == "THT" else (0, L / 2)     # board-frame point that becomes the footprint origin
    X = lambda x: x - ox
    Y = lambda y: y - oy
    allp = [q for q in pins(b) if variant == "" or q[4] == "header"]
    o = ['(footprint "%s" (version 20240108) (generator "esp32_supermini_gen") (generator_version "8.0") (layer "F.Cu")' % name]
    mount = "on 2.54 mm pin headers" if style == "THT" else "soldered flat by its castellated edge"
    desc = "%s (%s), %s mm, %s%s. Row spacing %s mm." % (b["title"], b["maker"], b["nominal"], mount, ", header pins only" if variant else "", f(row))
    cut = b.get("cutout") if style == "SMD" else None
    if cut: desc += " NEEDS A CUTOUT in your board: the module has parts on its underside. The area is drawn on the Dwgs.User layer, copy it to Edge.Cuts."
    o.append('\t(descr "%s See %s")\n\t(tags "ESP32 %s %s")' % (desc, URL, b["chip"], b.get("short", "SuperMini")))
    def prop(k, v, x, y, layer, hide=False, s=1.0):
        o.append('\t(property "%s" "%s" (at %s %s 0) (unlocked yes) (layer "%s")%s (uuid "%s") (effects (font (size %s %s) (thickness 0.15))))' % (k, v, f(x), f(y), layer, " (hide yes)" if hide else "", uid(name, k), s, s))
    prop("Reference", "REF**", X(0), Y(-2.9), "F.SilkS"); prop("Value", name, X(0), Y(L + 1.6), "F.Fab")
    prop("Footprint", "", X(0), Y(L / 2), "F.Fab", True); prop("Datasheet", DATASHEET[b["key"]], X(0), Y(L / 2), "F.Fab", True); prop("Description", desc, X(0), Y(L / 2), "F.Fab", True)
    o.append("\t(attr %s)" % ("through_hole" if style == "THT" else "smd"))
    k = [0]
    def line(x1, ya, x2, yb, layer, w):
        k[0] += 1; o.append('\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s") (uuid "%s"))' % (f(X(x1)), f(Y(ya)), f(X(x2)), f(Y(yb)), w, layer, uid(name, "l", k[0])))
    def rect(x1, ya, x2, yb, layer, w):
        k[0] += 1; o.append('\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill none) (layer "%s") (uuid "%s"))' % (f(X(x1)), f(Y(ya)), f(X(x2)), f(Y(yb)), w, layer, uid(name, "r", k[0])))
    def text(s, x, y, layer, size, rot=0, th=0.12, just=""):
        k[0] += 1; o.append('\t(fp_text user "%s" (at %s %s %d) (unlocked yes) (layer "%s") (uuid "%s") (effects (font (size %s %s) (thickness %s))%s))' % (s, f(X(x)), f(Y(y)), rot, layer, uid(name, "t", k[0]), size, size, th, just))
    def outline(g, layer, w):
        """Board outline grown by g, with the board's own corner radius if it has one."""
        R = b.get("radius", 0)
        if not R: return rect(-W / 2 - g, -g, W / 2 + g, L + g, layer, w)
        x, q = W / 2 + g, R + g; d = q * (1 - 2 ** -.5)
        line(-x + q, -g, x - q, -g, layer, w); line(x, -g + q, x, L + g - q, layer, w); line(x - q, L + g, -x + q, L + g, layer, w); line(-x, L + g - q, -x, -g + q, layer, w)
        for p in (((-x, -g + q), (-x + d, -g + d), (-x + q, -g)), ((x - q, -g), (x - d, -g + d), (x, -g + q)), ((x, L + g - q), (x - d, L + g - d), (x - q, L + g)), ((-x + q, L + g), (-x + d, L + g - d), (-x, L + g - q))): arc(p, layer, w)
    def arc(p, layer, w):
        k[0] += 1; o.append('\t(fp_arc %s (stroke (width %s) (type solid)) (layer "%s") (uuid "%s"))' % (" ".join("(%s %s %s)" % (n, f(X(a)), f(Y(c))) for n, (a, c) in zip(("start", "mid", "end"), p)), w, layer, uid(name, "a", k[0])))
    def circle(x, y, r, layer, w):
        k[0] += 1; o.append('\t(fp_circle (center %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill none) (layer "%s") (uuid "%s"))' % (f(X(x)), f(Y(y)), f(X(x + r)), f(Y(y)), w, layer, uid(name, "c", k[0])))
    usb_front = b["usb_slot"] - 2.6; usb_w = 8.94 / 2; e = 0.11; hw = W / 2
    # silkscreen: board outline, USB connector, pin 1 mark
    if style == "THT":
        outline(e, "F.SilkS", 0.12)
    else:
        ylast = y1 + (len(b["left"]) - 1) * PITCH
        for s in (-1, 1):
            if y1 - 1.05 > 0.1: line(s * (hw + e), -e, s * (hw + e), y1 - 1.05, "F.SilkS", 0.12)
            line(s * (hw + e), ylast + 1.05, s * (hw + e), L + e, "F.SilkS", 0.12)
            line(s * (hw + e), -e, s * (cut[0] + 0.2 if cut else usb_w + 0.1), -e, "F.SilkS", 0.12)
        line(-hw - e, L + e, hw + e, L + e, "F.SilkS", 0.12)
    e2 = -cut[1] + 0.2 if cut else e
    line(-usb_w, -e2, -usb_w, usb_front, "F.SilkS", 0.12); line(usb_w, -e2, usb_w, usb_front, "F.SilkS", 0.12); line(-usb_w, usb_front, usb_w, usb_front, "F.SilkS", 0.12)
    px = -hw - 0.75 if style == "THT" else -hw - 1.75
    k[0] += 1
    o.append('\t(fp_poly (pts (xy %s %s) (xy %s %s) (xy %s %s)) (stroke (width 0.1) (type solid)) (fill solid) (layer "F.SilkS") (uuid "%s"))' % (f(X(px)), f(Y(y1 - 0.4)), f(X(px)), f(Y(y1 + 0.4)), f(X(px + 0.5)), f(Y(y1)), uid(name, "p1")))
    # fabrication layer: true board size, connector, antenna, pin names
    outline(0, "F.Fab", 0.1); rect(-usb_w, usb_front, usb_w, usb_front + 7.35, "F.Fab", 0.1)
    ant = [p for p in b["parts"] if p[0] == "ANT"][0]; al, aw = b["ant"]["size"][:2]
    rect(ant[1] - al / 2, ant[2] - aw / 2, ant[1] + al / 2, ant[2] + aw / 2, "F.Fab", 0.1); text("ANT", ant[1], ant[2], "F.Fab", 0.8)
    for x, y, q in b.get("holes", []): circle(x, y, q, "F.Fab", 0.1); text("%.1f mm hole" % (2 * q), x, y + q + 0.6, "F.Fab", 0.5, 0, 0.08)
    if cut:
        cx, cy0, cy1 = cut; q, d = 1.0, 1 - 2 ** -.5
        line(-cx + q, cy0, cx - q, cy0, "Dwgs.User", 0.1); line(cx, cy0 + q, cx, cy1 - q, "Dwgs.User", 0.1); line(cx - q, cy1, -cx + q, cy1, "Dwgs.User", 0.1); line(-cx, cy1 - q, -cx, cy0 + q, "Dwgs.User", 0.1)
        for p in (((-cx, cy0 + q), (-cx + d, cy0 + d), (-cx + q, cy0)), ((cx - q, cy0), (cx - d, cy0 + d), (cx, cy0 + q)), ((cx, cy1 - q), (cx - d, cy1 - d), (cx - q, cy1)), ((-cx + q, cy1), (-cx + d, cy1 - d), (-cx, cy1 - q))): arc(p, "Dwgs.User", 0.1)
        text("CUT OUT", 0, 12.5, "Dwgs.User", 1.6, 0, 0.2); text("parts below the module", 0, 14.5, "Dwgs.User", 0.7, 0, 0.1)
    text("USB-C", 0, usb_front + 2.6, "F.Fab", 1); k[0] += 1
    o.append('\t(fp_text user "${REFERENCE}" (at %s %s 0) (layer "F.Fab") (uuid "%s") (effects (font (size 1 1) (thickness 0.15))))' % (f(X(0)), f(Y(b.get("ref_y", 9.2))), uid(name, "ref")))
    for num, p, x, y, kind in allp:
        t = pin_name(p).split("/")[0]
        if kind == "header": text(t, (hw + 1.4) * (1 if x > 0 else -1), y, "F.Fab", 0.8, 0, 0.12, " (justify %s)" % ("left" if x > 0 else "right"))
        else: text(t, x, y + (1.15 if kind != "batt" else 1.55), "F.Fab", 0.45, 0, 0.07)
    # courtyard: board, connector overhang and, for the flat version, the solder toes
    toe = 1.1 if style == "SMD" else 0; c = 0.25; hx = hw + toe + c
    rnd = lambda v: round(v * 100) / 100
    pts = [(-hx, -c), (-usb_w - c, -c), (-usb_w - c, usb_front - c), (usb_w + c, usb_front - c), (usb_w + c, -c), (hx, -c), (hx, L + c), (-hx, L + c)]
    k[0] += 1
    o.append('\t(fp_poly (pts %s) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd") (uuid "%s"))' % (" ".join("(xy %s %s)" % (f(rnd(X(x))), f(rnd(Y(y)))) for x, y in pts), uid(name, "cy")))
    # pads
    for num, p, x, y, kind in allp:
        u = uid(name, "pad", num); first = num == "1"
        if style == "THT":
            sh, sx, sy, dr = {"header": ("rect" if first else "oval", 1.9, 1.6, 1.0), "hole": ("circle", 1.4, 1.4, 1.0), "pad": ("circle", 1.3, 1.3, 0.8), "batt": ("circle", 2.2, 2.2, 1.5)}[kind]
            o.append('\t(pad "%s" thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "%s"))' % (num, sh, f(X(x)), f(Y(y)), sx, sy, dr, u))
        else:
            if kind == "header":
                a, z = row / 2 - 0.8, hw + 1.1; cx = (a + z) / 2 * (1 if x > 0 else -1); sh, sx, sy, rr = "roundrect", round(z - a, 3), 1.5 if cut else 1.6, " (roundrect_rratio 0.15)"
            elif kind == "batt": cx, sh, sx, sy, rr = x, "roundrect", 2.2, 2.2, " (roundrect_rratio 0.2)"
            else: cx, sh, sx, sy, rr = x, "circle", (1.4 if kind == "hole" else 1.25), (1.4 if kind == "hole" else 1.25), ""
            o.append('\t(pad "%s" smd %s (at %s %s) (size %s %s) (layers "F.Cu" "F.Paste" "F.Mask")%s%s (uuid "%s"))' % (num, sh, f(X(cx)), f(Y(y)), f(sx), f(sy), rr, " (thermal_gap 0.25)" if cut and p[0] == "GND" else "", u))
    # rule areas: antenna on every copper layer; for the flat version also the USB shell legs that poke through the module
    def keepout(tag, x1, ya, x2, yb, layers):
        q = " ".join("(xy %s %s)" % (f(X(x)), f(Y(y))) for x, y in ((x1, ya), (x2, ya), (x2, yb), (x1, yb)))
        o.append('\t(zone (net 0) (net_name "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no)\n\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))\n\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts %s)))' % (layers, uid(name, tag), tag, q))
    pad_in = row / 2 - (0.95 if style == "THT" else 0.8) - 0.2
    x1, x2, ya = ant[1] - al / 2 - 1, ant[1] + al / 2 + 1, ant[2] - aw / 2 - 0.6
    ylast = y1 + (len(b["left"]) - 1) * PITCH
    if ya < ylast + 1.0: x1, x2 = max(x1, -pad_in), min(x2, pad_in)
    else: x1, x2 = max(x1, -hw), min(x2, hw)
    keepout("ANTENNA", x1, ya, x2, L, '"*.Cu"')
    if cut: keepout("CUTOUT", -cut[0], cut[1], cut[0], cut[2], '"*.Cu"')
    elif style == "SMD":
        for s in (-1, 1):
            for i, (yy, hh) in enumerate(((b["usb_slot"], 1.05), (b["usb_slot"] + 4.18, 1.3))):
                keepout("USB_LEG", s * 4.32 - 0.65, max(yy - hh, 0), s * 4.32 + 0.65, yy + hh, '"F.Cu"')
    # 3D models
    def model(file, x, y, z):
        o.append('\t(model "%s%s"\n\t\t(offset (xyz %s %s %s)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))\n\t)' % (M3D, file, f(x), f(y), f(z)))
    model(b["name"] + ".step", X(0), -Y(L / 2), 2.54 if style == "THT" else 0)
    if style == "THT":
        n = len(b["left"])
        h = b.get("header", "SuperMini_PinHeader_1x%02d" % n) + ".step"; model(h, 0, 0, 0); model(h, row, 0, 0)
    o.append(")")
    return name, "\n".join(o) + "\n"


if __name__ == "__main__":
    os.makedirs(ROOT + "/symbols", exist_ok=True); fpdir = ROOT + "/footprints/%s.pretty" % LIB; os.makedirs(fpdir, exist_ok=True)
    syms = []
    for b in BOARDS.values():
        for v in ([""] if not b["inner"] else ["", "_Headers"]):
            syms.append(symbol(b, v))
            name, txt = footprint(b, "THT", v); open("%s/%s.kicad_mod" % (fpdir, name), "w").write(txt)
        name, txt = footprint(b, "SMD", "_Headers" if b.get("cutout") else ""); open("%s/%s.kicad_mod" % (fpdir, name), "w").write(txt)
    open(ROOT + "/symbols/%s.kicad_sym" % LIB, "w").write('(kicad_symbol_lib (version 20231120) (generator "esp32_supermini_gen") (generator_version "8.0")\n%s\n)\n' % "\n".join(syms))
    print(len(syms), "symbols;", len(os.listdir(fpdir)), "footprints")
