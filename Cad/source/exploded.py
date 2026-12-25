"""HomeDeck exploded assembly: every printed part + electronics + screws.

Writes out/explode/<mode>/*.stl and parts.json (colour, label, anchor) for
mode = "exploded" and "assembled".  Units mm, world Z = up, screen faces +Y.
"""
import json
import os
import cadquery as cq
import enclosure as E

# ---------- display-local helpers (front face z=0, back = +z) ----------
def box(w, h, t, x=0, y=0, z=0):
    return cq.Workplane("XY").workplane(offset=z).center(x, y).rect(w, h).extrude(t)


def screw(length, head_d=5.5, head_h=3.0, d=3.0):
    """M3 socket-head screw pointing +z, head at z=0..head_h."""
    head = cq.Workplane("XY").circle(head_d / 2).extrude(head_h)
    shank = cq.Workplane("XY").workplane(offset=head_h).circle(d / 2).extrude(length)
    return head.union(shank)


def to_world_display(shape):
    """Display-local frame -> world frame (same chain as enclosure.py)."""
    return (shape.translate((0, E.OUT_H / 2, 0))
                 .rotate((0, 0, 0), (1, 0, 0), 90)
                 .translate((0, E.BODY_DEPTH / 2, 0))
                 .rotate((0, 0, 0), (1, 0, 0), E.TILT)
                 .translate((0, E.SLOT_Y, E.BASE_H - E.SLOT_DEPTH)))


# ---------- components (assembled positions) ----------
def display_module():
    body = box(E.SCREEN_W, E.SCREEN_H, E.SCREEN_T - 0.6, 0, E.POCKET_Y, E.FRONT + 0.6)
    return body


def display_glass():
    return box(E.VIEW_W + 4, E.VIEW_H + 4, 0.6, 0, E.POCKET_Y, E.FRONT)


def ld2410():
    w, h, t = E.LD2410_SIZE
    return box(w, h, t, E.LD2410_X, E.SENSOR_Y, E.FRONT)


def bh1750():
    w, h, t = E.BH1750_SIZE
    return box(w, h, t, E.BH1750_X, E.SENSOR_Y, E.FRONT)


def sht40():
    w, h, t = E.SHT40_SIZE
    z = E.FRONT_DEPTH + E.BACK_DEPTH - E.WALL - t
    return box(w, h, t, E.SHT40_XY[0], E.OUT_H / 4, z)


def shell_screws():
    out = None
    for x, y in E.BOSS_PTS:
        s = screw(16).rotate((0, 0, 0), (1, 0, 0), 180).translate((x, y, E.BODY_DEPTH))   # head flush in the counterbore
        out = s if out is None else out.union(s)
    return out


# Base-frame parts (world coords already)
PCB_Z = E.PLATE_T + E.POST_H
PCB_CY = E.CAV_BACK + 1 + E.ADDON_W / 2


PCB_STEP = "../../pcb/homedeck_pcb.step"   # exported from KiCad (pcb/pcb.kicad_pcb)


def real_pcb():
    """The KiCad PCB export (board + parts), moved onto the plate standoffs."""
    import os
    f = os.environ.get("HOMEDECK_PCB_STEP", PCB_STEP)
    p = cq.importers.importStep(f)
    return (p.rotate((0, 0, 0), (0, 0, 1), 90)          # (kx, -ky) -> (ky, kx)
             .translate((-50.0, E.CAV_BACK + 1 - 78.5, PCB_Z)))


def addon_pcb():
    pcb = box(E.ADDON_H, E.ADDON_W, 1.6, E.USB_X, PCB_CY, PCB_Z)     # rotated 90°
    usb = box(9, 7.5, 3.3, E.USB_X, PCB_CY - E.ADDON_W / 2 + 3.5, PCB_Z + 1.6)
    hdrs = None
    for i, (dx, dy, w, h) in enumerate(((-12, 8, 13, 3), (12, 8, 13, 3), (0, 20, 16, 3))):
        hd = box(w, h, 6, E.USB_X + dx, PCB_CY + dy, PCB_Z + 1.6)
        hdrs = hd if hdrs is None else hdrs.union(hd)
    return pcb, usb.union(hdrs)


def plate_screws():
    out = None
    for x, y in E.plate_screw_pts():
        s = screw(6, head_d=5.5, head_h=1.8).translate((x, y, -1.8))
        out = s if out is None else out.union(s)
    return out


def pcb_screws():
    out = None
    for x, y in E.pcb_hole_pts():
        s = (screw(6, head_d=5.5, head_h=1.8).rotate((0, 0, 0), (1, 0, 0), 180)
             .translate((x, y, PCB_Z + 1.6 + 1.8)))
        out = s if out is None else out.union(s)
    return out


# ---------- parts table ----------
#  key, label, colour, frame ("disp" or "world"), builder, explode offset
#  display offsets are along the display's own depth axis (−z = towards viewer)
C_PRINT, C_PRINT2 = "#4a505a", "#5b636e"
PARTS = [
    ("bezel",   "1  Front bezel (printed)",              C_PRINT,  "disp",  lambda: E.front_bezel(),                       -95),
    ("glass",   "2  Sunton 7\" display (screen)",         "#121826", "disp",  display_glass,                                -38),
    ("display", "2  Sunton ESP32-8048S070C module",       "#2b3a55", "disp",  display_module,                               -38),
    ("ld2410",  "3  LD2410C mmWave radar",               "#1c7ed6", "disp",  ld2410,                                       -66),
    ("bh1750",  "4  BH1750 light sensor",                "#4dabf7", "disp",  bh1750,                                       -66),
    ("sht40",   "5  SHT40 temp/humidity sensor",         "#15aabf", "disp",  sht40,                                         22),
    ("shell",   "6  Back shell (printed)",               C_PRINT2, "disp",  lambda: E.back_shell().translate((0, 0, E.FRONT_DEPTH)), 48),
    ("sscrew",  "7  4× M3×16 screws (bezel ↔ shell)",     "#adb5bd", "disp",  shell_screws,                                  80),
    ("base",    "8  Weighted base (printed)",            C_PRINT,  "world", lambda: E.base(),                               0),
    ("pcb",     "9  HomeDeck add-on PCB (KiCad model)",  "#2f9e44", "world", real_pcb,                                     -75),
    ("pscrew",  "10 4× M3×6 (PCB → posts)",               "#adb5bd", "world", pcb_screws,                                   -42),
    ("plate",   "11 Bottom plate (printed)",             C_PRINT2, "world", lambda: E.bottom_plate(),                     -115),
    ("bscrew",  "12 4× M3×6 (plate → base)",              "#adb5bd", "world", plate_screws,                                -150),
]
DISPLAY_LIFT = 85.0     # exploded: lift the whole display stack out of the base

# which parts get a text label (skip duplicates)
NO_LABEL = {"glass", "pcbparts"}


def build(mode):
    outdir = f"out/explode/{mode}"
    os.makedirs(outdir, exist_ok=True)
    meta = []
    asm = cq.Assembly(name=f"homedeck_{mode}")
    for key, label, colour, frame, fn, off in PARTS:
        shape = fn()
        if mode == "exploded":
            if frame == "disp":
                lift = 42 if key in ("ld2410", "bh1750") else 0   # pop sensors up out of the bay
                shape = shape.translate((0, lift, off))
        if frame == "disp":
            shape = to_world_display(shape)
            if mode == "exploded":
                shape = shape.translate((0, 0, DISPLAY_LIFT))
        elif mode == "exploded":
            shape = shape.translate((0, 0, off))
        asm.add(shape, name=key, color=cq.Color(*[int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)], 1.0))
        path = f"{outdir}/{key}.stl"
        cq.exporters.export(shape, path, tolerance=0.05, angularTolerance=0.2)
        solids = shape.solids().vals()
        bb = shape.val().BoundingBox()
        # for screw groups, give every screw; the renderer labels the one nearest the camera
        cands = [[sd.BoundingBox().center.x, sd.BoundingBox().center.y, sd.BoundingBox().center.z]
                 for sd in solids] if "screw" in key else None
        meta.append({"file": f"{key}.stl", "color": colour,
                     "label": None if key in NO_LABEL else label,
                     "anchor": [bb.center.x, bb.center.y, bb.center.z],
                     "anchors": cands})
        print(mode, key, "ok")
    asm.save(f"out/homedeck_{mode}_assembly.step")
    json.dump(meta, open(f"{outdir}/parts.json", "w"), indent=1)


if __name__ == "__main__":
    build("assembled")
    build("exploded")
