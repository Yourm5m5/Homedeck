"""HomeDeck desk-stand enclosure — example parametric model (CadQuery).

All sizes in mm. The SCREEN_* values are PLACEHOLDERS — replace them with the
real numbers from the Sunton ESP32-8048S070C drawing before printing.

Coordinates: X = width, Y = height (up), Z = depth (front face at Z=0, back is +Z).
"""
import math
import cadquery as cq

# ---------------- PARAMETERS (edit these) ----------------
SCREEN_W, SCREEN_H = 165.0, 100.0   # display module outline  (PLACEHOLDER)
SCREEN_T = 13.0                     # glass + PCB + parts stack  (PLACEHOLDER)
VIEW_W, VIEW_H = 155.0, 88.0        # visible screen opening  (PLACEHOLDER)
CLEAR = 0.5                         # fit clearance around the module
WALL = 2.5                          # wall thickness
FRONT = 2.0                         # front face thickness (lip over the glass)
TOP_EXTRA = 22.0                    # top bezel strip: houses the sensor bay
BOT_EXTRA = 9.0                     # bottom strip: room for the lower screw bosses, and
                                    # keeps the screen's view area above the base slot
CORNER_R = 8.0                      # outer corner radius
BACK_DEPTH = 14.0                   # back shell depth (room for cables)
SENSOR_W, SENSOR_H = 10.0, 5.0      # light-sensor window slot (over the BH1750)

# Sensor modules (breakout boards)                       w  x  h  x  t
LD2410_SIZE = (22.0, 16.0, 3.0)    # HLK-LD2410C (radar sees through 2 mm plastic)
BH1750_SIZE = (18.5, 13.9, 3.0)    # GY-302 BH1750 module
SHT40_SIZE  = (25.4, 17.8, 2.5)    # SHT40 breakout
LD2410_X, BH1750_X = -35.0, 0.0    # positions across the top bezel
SHT40_XY = (62.0, 0.0)             # in the back shell, behind its own vents (y set below)

TILT = 20.0                         # display lean-back angle (deg)
BASE_W, BASE_D, BASE_H = 190.0, 120.0, 24.0
SLOT_DEPTH = 14.0                   # how deep the display sits into the base

ADDON_W, ADDON_H = 60.0, 45.0       # add-on PCB size (from KiCad)
ADDON_HOLE_INSET = 4.0              # M3 hole distance from PCB edges

M3_CLEAR, M3_INSERT, BOSS_D = 3.4, 4.0, 8.0   # M3 clearance / heat-set insert / boss
# ---------------------------------------------------------

OUT_W = SCREEN_W + 2 * (CLEAR + WALL)
OUT_H = SCREEN_H + 2 * (CLEAR + WALL) + TOP_EXTRA + BOT_EXTRA
FRONT_DEPTH = FRONT + SCREEN_T
BODY_DEPTH = FRONT_DEPTH + BACK_DEPTH
# screen pocket is centred horizontally, shifted by the top/bottom strips
POCKET_Y = (BOT_EXTRA - TOP_EXTRA) / 2
BOSS_X = OUT_W / 2 - WALL - BOSS_D / 2 + 1
BOSS_Y = OUT_H / 2 - WALL - BOSS_D / 2 + 1
SENSOR_Y = (POCKET_Y + SCREEN_H / 2 + CLEAR + OUT_H / 2 - WALL) / 2   # centre of top strip
BOSS_PTS = [(sx * BOSS_X, sy * BOSS_Y) for sx in (-1, 1) for sy in (-1, 1)]


def rounded_box(w, h, d, r):
    return cq.Workplane("XY").rect(w, h).extrude(d).edges("|Z").fillet(r)


# ---------- 1. FRONT BEZEL ----------
def front_bezel():
    body = rounded_box(OUT_W, OUT_H, FRONT_DEPTH, CORNER_R)
    # pocket for the module (open at the back)
    pocket = (cq.Workplane("XY").workplane(offset=FRONT)
              .center(0, POCKET_Y).rect(SCREEN_W + 2 * CLEAR, SCREEN_H + 2 * CLEAR)
              .extrude(SCREEN_T + 1))
    body = body.cut(pocket)
    # viewing window through the front face
    window = (cq.Workplane("XY").center(0, POCKET_Y)
              .rect(VIEW_W, VIEW_H).extrude(FRONT + 0.1)
              .edges("|Z").fillet(2))
    body = body.cut(window)
    # sensor window in the top bezel
    sensor = (cq.Workplane("XY").center(BH1750_X, SENSOR_Y)
              .slot2D(SENSOR_W, SENSOR_H).extrude(FRONT_DEPTH + 1))
    body = body.cut(sensor)
    # sensor bay: hollow behind the top bezel strip, open to the back
    s_bot = POCKET_Y + SCREEN_H / 2 + CLEAR + 1.0
    s_top = OUT_H / 2 - WALL
    body = body.cut(cq.Workplane("XY").workplane(offset=FRONT)
                    .center(0, (s_bot + s_top) / 2).rect(120, s_top - s_bot)
                    .extrude(SCREEN_T + 1))
    # cradles that locate the LD2410C and BH1750 against the front wall
    for (w, h, t), x in ((LD2410_SIZE, LD2410_X), (BH1750_SIZE, BH1750_X)):
        outer = cq.Workplane("XY").workplane(offset=FRONT).center(x, SENSOR_Y).rect(w + 2.8, h + 2.8).extrude(t + 1)
        inner = cq.Workplane("XY").workplane(offset=FRONT).center(x, SENSOR_Y).rect(w + 0.4, h + 0.4).extrude(t + 1)
        gap = cq.Workplane("XY").workplane(offset=FRONT).center(x, SENSOR_Y - h / 2).rect(8, 4).extrude(t + 1)
        body = body.union(outer.cut(inner).cut(gap))   # gap = wire exit
    # corner bosses that the back shell screws into (heat-set inserts)
    for x, y in BOSS_PTS:
        boss = (cq.Workplane("XY").workplane(offset=FRONT)
                .center(x, y).circle(BOSS_D / 2).extrude(SCREEN_T))
        body = body.union(boss)
        hole = (cq.Workplane("XY").workplane(offset=FRONT + 2)
                .center(x, y).circle(M3_INSERT / 2).extrude(SCREEN_T))
        body = body.cut(hole)
    return body


# ---------- 2. BACK SHELL ----------
def back_shell():
    shell = rounded_box(OUT_W, OUT_H, BACK_DEPTH, CORNER_R)
    inner = (cq.Workplane("XY").rect(OUT_W - 2 * WALL, OUT_H - 2 * WALL)
             .extrude(BACK_DEPTH - WALL).edges("|Z").fillet(CORNER_R - WALL))
    shell = shell.cut(inner)
    # screw holes + counterbores through the back
    for x, y in BOSS_PTS:
        post = (cq.Workplane("XY").center(x, y).circle(BOSS_D / 2)
                .extrude(BACK_DEPTH))
        shell = shell.union(post)
        shell = shell.cut(cq.Workplane("XY").center(x, y)
                          .circle(M3_CLEAR / 2).extrude(BACK_DEPTH + 1))
        shell = shell.cut(cq.Workplane("XY").workplane(offset=BACK_DEPTH - 3.2)
                          .center(x, y).circle(3.2).extrude(3.5))   # screw heads sit flush
    # vent slots (upper back, for the temperature sensor & screen heat)
    for i in range(7):
        x = (i - 3) * 14
        v = (cq.Workplane("XY").workplane(offset=BACK_DEPTH - WALL - 0.5)
             .center(x, OUT_H / 4).slot2D(30, 4, angle=90).extrude(WALL + 1))
        shell = shell.cut(v)
    # SHT40 corner: its own vents + a cradle holding the sensor against them
    sx, sy = SHT40_XY[0], OUT_H / 4
    for dx in (-7, 0, 7):
        shell = shell.cut(cq.Workplane("XY").workplane(offset=BACK_DEPTH - WALL - 0.5)
                          .center(sx + dx, sy).slot2D(16, 3, angle=90).extrude(WALL + 1))
    w, h, t = SHT40_SIZE
    z0 = BACK_DEPTH - WALL - t - 1
    outer = cq.Workplane("XY").workplane(offset=z0).center(sx, sy).rect(w + 2.8, h + 2.8).extrude(t + 1)
    inner = cq.Workplane("XY").workplane(offset=z0).center(sx, sy).rect(w + 0.4, h + 0.4).extrude(t + 1)
    gap = cq.Workplane("XY").workplane(offset=z0).center(sx - w / 2, sy).rect(4, 8).extrude(t + 1)
    shell = shell.union(outer.cut(inner).cut(gap))
    # cable exit at the bottom (into the base)
    cable = (cq.Workplane("XZ").workplane(offset=OUT_H / 2)
             .center(0, BACK_DEPTH / 2).rect(30, 8).extrude(WALL + 2))
    shell = shell.cut(cable)
    return shell


# ---------- 3. BASE / STAND ----------
# +Y = front (screen side), -Y = back (USB-C). Display leans back toward -Y.
SLOT_Y = BASE_D / 2 - 28                       # where the display sits
SLOT_TH = BODY_DEPTH + 0.6
CAV_FRONT = SLOT_Y - 22                        # cavity stops before the slot
CAV_BACK = -BASE_D / 2 + WALL + 2
# Real add-on PCB (pcb/pcb.kicad_pcb, 60 x 45 mm). KiCad (kx, ky) -> base frame:
#   X = ky - 50,  Y = kx - 78.5 + CAV_BACK + 1   (USB-C edge towards the back wall)
PCB_K_HOLES = [(83.5, 32.5), (133.5, 32.5), (83.5, 68.0), (133.5, 68.0)]   # M3 holes
J1_KY = 42.82                                  # USB-C connector J1
USB_X = J1_KY - 50.0                           # = -7.18: J1 is off-centre
PLATE_T = 2.5                                  # bottom plate thickness
POST_H = 5.0                                   # PCB standoff height on the plate


def slot_solid(extra=0.0):
    """Tilted block matching the display's footprint, bottom at z=0."""
    return (cq.Workplane("XY")
            .box(OUT_W + 1 + extra, SLOT_TH + extra, SLOT_DEPTH * 2, centered=(True, True, False))
            .rotate((0, 0, 0), (1, 0, 0), TILT))


def base():
    b = (cq.Workplane("XY").rect(BASE_W, BASE_D).extrude(BASE_H)
         .edges("|Z").fillet(10).faces(">Z").edges().fillet(3))
    # rear cavity (open underneath) for the add-on PCB
    cav_d = CAV_FRONT - CAV_BACK
    cav = (cq.Workplane("XY").center(0, (CAV_FRONT + CAV_BACK) / 2)
           .rect(BASE_W - 2 * WALL - 4, cav_d).extrude(BASE_H - 3)
           .edges("|Z").fillet(6))
    b = b.cut(cav)
    # tilted slot the display drops into (has a solid floor)
    b = b.cut(slot_solid().translate((0, SLOT_Y, BASE_H - SLOT_DEPTH)))
    # cable tunnel from the slot floor back into the cavity
    tun_len = SLOT_Y - CAV_FRONT + 2
    b = b.cut(cq.Workplane("XY").workplane(offset=BASE_H - SLOT_DEPTH - 2)
              .center(0, CAV_FRONT + tun_len / 2 - 1).rect(30, tun_len).extrude(9))
    # corner bosses for the bottom plate screws (heat-set inserts)
    for x, y in plate_screw_pts():
        # bosses start above the bottom plate, which fits into the cavity opening
        b = b.union(cq.Workplane("XY").workplane(offset=PLATE_T).center(x, y).circle(4).extrude(BASE_H - 3 - PLATE_T))
        b = b.cut(cq.Workplane("XY").workplane(offset=PLATE_T).center(x, y).circle(M3_INSERT / 2).extrude(8))
    # USB-C opening in the back wall
    usb_z = PLATE_T + POST_H + 1.6 + 1.6
    b = b.cut(cq.Workplane("XZ").workplane(offset=BASE_D / 2 + 1)
              .center(USB_X, usb_z).rect(13, 7).extrude(WALL + 6))
    return b


def pcb_hole_pts():
    return [(ky - 50.0, kx - 78.5 + CAV_BACK + 1) for kx, ky in PCB_K_HOLES]


def plate_screw_pts():
    x = BASE_W / 2 - WALL - 2 - 6
    return [(sx * x, sy) for sx in (-1, 1) for sy in (CAV_BACK + 6, CAV_FRONT - 6)]


# ---------- 4. BOTTOM PLATE (holds the add-on PCB) ----------
def bottom_plate():
    cav_d = CAV_FRONT - CAV_BACK
    cy = (CAV_FRONT + CAV_BACK) / 2
    p = (cq.Workplane("XY").center(0, cy)
         .rect(BASE_W - 2 * WALL - 4.6, cav_d - 0.6).extrude(PLATE_T)
         .edges("|Z").fillet(5.7))
    # PCB standoffs, at the real mounting holes of the add-on PCB
    for x, y in pcb_hole_pts():
        p = p.union(cq.Workplane("XY").center(x, y).circle(3.5).extrude(PLATE_T + POST_H))
        p = p.cut(cq.Workplane("XY").workplane(offset=PLATE_T)
                  .center(x, y).circle(M3_INSERT / 2).extrude(POST_H + 1))
    # countersunk screw holes into the base bosses
    for x, y in plate_screw_pts():
        p = p.cut(cq.Workplane("XY").center(x, y).circle(M3_CLEAR / 2).extrude(PLATE_T + 1))
        p = p.cut(cq.Workplane("XY").center(x, y).circle(3.2).extrude(1.2))
    # rubber-foot recesses
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cq.Workplane("XY").center(sx * (BASE_W / 2 - 25), cy + sy * (cav_d / 2 - 12))
                      .circle(5.5).extrude(0.8))
    return p


if __name__ == "__main__":
    import os
    out = "out"
    os.makedirs(out, exist_ok=True)
    parts = {"front_bezel": front_bezel(), "back_shell": back_shell(),
             "base": base(), "bottom_plate": bottom_plate()}
    for name, p in parts.items():
        cq.exporters.export(p, f"{out}/homedeck_{name}.step")
        cq.exporters.export(p, f"{out}/homedeck_{name}.stl")
        print(name, "ok")
    # ---- assembly preview ----
    disp = parts["front_bezel"].union(parts["back_shell"].translate((0, 0, FRONT_DEPTH)))
    # dummy display module (preview only) so the window doesn't look empty
    dummy = (cq.Workplane("XY").workplane(offset=FRONT).center(0, POCKET_Y)
             .rect(SCREEN_W, SCREEN_H).extrude(SCREEN_T - 1))
    disp = disp.union(dummy)
    disp = (disp.translate((0, OUT_H / 2, 0))                 # bottom edge at y=0
                .rotate((0, 0, 0), (1, 0, 0), 90)             # stand up; screen faces +Y
                .translate((0, BODY_DEPTH / 2, 0))            # centre depth on slot
                .rotate((0, 0, 0), (1, 0, 0), TILT)           # lean back
                .translate((0, SLOT_Y, BASE_H - SLOT_DEPTH)))
    asm = (parts["base"].union(disp).union(parts["bottom_plate"]))
    cq.exporters.export(asm, f"{out}/homedeck_assembly.step")
    cq.exporters.export(asm, f"{out}/homedeck_assembly.stl")
    print("assembly ok")
