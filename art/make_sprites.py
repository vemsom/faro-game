"""Generate Oskar sprite sheets (RGBA, transparent) and the grog mug overlay for the web game."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from scumm import Sc, oskar  # noqa: E402
import scene5_grog  # noqa: E402

OUT = os.path.join(HERE, "sprites")
os.makedirs(OUT, exist_ok=True)

dummy = Sc()
POSES = ["stand", "walkA", "walkB", "think", "point", "hips", "hold"]
for pose in POSES:
    for face, tag in (("right", "R"), ("left", "L")):
        layer = oskar(dummy, 0, 0, pose=pose, face=face, as_layer=True)
        p = os.path.join(OUT, f"oskar_{pose}_{tag}.png")
        layer.save(p)
        print("wrote", p, layer.size)

# preview sheet (dark background) to eyeball the sprites
prev = Image.new("RGB", (len(POSES) * 90 * 2, 2 * 100), (86, 112, 118))
for i, pose in enumerate(POSES):
    for j, tag in enumerate(("R", "L")):
        im = Image.open(os.path.join(OUT, f"oskar_{pose}_{tag}.png"))
        prev.paste(im, (i * 180 + j * 90 + 5, 6), im)
prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(
    "/var/folders/cn/t59nl_qd2fqcbvlp4rqcjfvr0000gn/T/opencode/oskar_sprites.png")

# ---- grog mug overlay (magenta key -> RGBA), mug top-left at (4, 8) inside a 24x24 sprite
sc = Sc()
sc.d.rectangle([0, 0, 320, 200], fill=(255, 0, 255))
sc.sync()
scene5_grog.grog_mug(sc, 10, 20, w=11, h=11, glow=False)
arr = np.asarray(sc.im).copy()
key = (arr[..., 0] == 255) & (arr[..., 1] == 0) & (arr[..., 2] == 255)
alpha = np.where(key, 0, 255).astype(np.uint8)
rgba = np.dstack([arr, alpha])
img = Image.fromarray(rgba, "RGBA").crop((6, 12, 6 + 24, 12 + 24))
img.save(os.path.join(OUT, "mug.png"))
print("wrote", os.path.join(OUT, "mug.png"), img.size)
img.resize((img.width * 8, img.height * 8), Image.NEAREST).save(
    "/var/folders/cn/t59nl_qd2fqcbvlp4rqcjfvr0000gn/T/opencode/mug_sprite.png")

# ---- animated family patches for the grog scene (opaque crops from full renders)
FAM_RECTS = {"hakan": (123, 58, 59, 45), "mannie": (182, 57, 51, 46), "mannen": (233, 68, 50, 42)}
for _st in ("sip", "aww"):
    fam_sc = scene5_grog.build(with_oskar=False, mug=False, family={"hakan": _st, "mannie": _st, "mannen": _st})
    for _cid, (_x, _y, _w, _h) in FAM_RECTS.items():
        fp = os.path.join(OUT, f"fam_{_cid}_{_st}.png")
        fam_sc.im.crop((_x, _y, _x + _w, _y + _h)).save(fp)
        print("wrote", fp, (_w, _h))

# ---- the gull (five frames: standing, looking, pecking, flying up/down) ----
def gull_layer(pose):
    L = Image.new("RGBA", (34, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    cx, fy = 17, 29
    WHITE = (246, 242, 232)
    WHITE_S = (208, 206, 198)
    GREY = (150, 152, 164)
    GREY_L = (186, 188, 198)
    GREY_D = (104, 106, 122)
    DARK = (44, 40, 46)
    BEAK = (238, 166, 64)
    BEAK_D = (184, 100, 54)
    LEG = (230, 148, 72)
    if pose in ("stand", "look", "peck"):
        # legs + feet
        d.line([(cx - 2, fy - 5), (cx - 2, fy)], fill=LEG, width=1)
        d.line([(cx + 2, fy - 5), (cx + 2, fy)], fill=LEG, width=1)
        d.line([(cx - 4, fy), (cx - 1, fy)], fill=LEG, width=1)
        d.line([(cx + 1, fy), (cx + 4, fy)], fill=LEG, width=1)
        # tail
        d.polygon([(cx - 8, fy - 9), (cx - 14, fy - 11), (cx - 13, fy - 7)], fill=GREY_D)
        # body
        d.ellipse([cx - 10, fy - 15, cx + 6, fy - 5], fill=WHITE)
        d.ellipse([cx - 8, fy - 13, cx + 4, fy - 6], fill=GREY)
        d.ellipse([cx - 6, fy - 13, cx + 1, fy - 9], fill=GREY_L)
        d.line([(cx - 8, fy - 6), (cx + 4, fy - 6)], fill=WHITE_S, width=1)
        if pose == "peck":
            hx, hy = cx + 5, fy - 6
        elif pose == "look":
            hx, hy = cx - 3, fy - 19
        else:
            hx, hy = cx + 5, fy - 16
        d.line([(cx + 1, fy - 8), (hx, hy + 2)], fill=WHITE, width=3)          # neck
        d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=WHITE)
        d.point((hx + 1, hy - 2), fill=DARK)
        if pose == "peck":
            d.polygon([(hx + 2, hy), (hx + 7, hy + 3), (hx + 2, hy + 2)], fill=BEAK)
            d.point((hx + 6, hy + 3), fill=BEAK_D)
        elif pose == "look":
            d.polygon([(hx - 2, hy), (hx - 7, hy + 1), (hx - 2, hy + 2)], fill=BEAK)
            d.point((hx - 6, hy + 1), fill=BEAK_D)
        else:
            d.polygon([(hx + 2, hy - 1), (hx + 8, hy), (hx + 2, hy + 1)], fill=BEAK)
            d.point((hx + 7, hy), fill=BEAK_D)
    else:
        by = 15
        d.polygon([(cx - 9, by), (cx - 15, by - 2), (cx - 14, by + 2)], fill=GREY_D)
        if pose == "flyA":
            d.polygon([(cx - 1, by - 2), (cx + 6, by - 13), (cx + 11, by - 11), (cx + 4, by)], fill=GREY)
            d.polygon([(cx - 1, by - 2), (cx + 6, by - 13), (cx + 2, by - 8)], fill=GREY_L)
            d.polygon([(cx - 3, by - 1), (cx - 8, by - 9), (cx - 5, by)], fill=GREY_D)
        else:
            d.polygon([(cx - 1, by + 1), (cx + 5, by + 10), (cx + 10, by + 8), (cx + 4, by)], fill=GREY)
            d.polygon([(cx - 1, by + 1), (cx + 5, by + 10), (cx + 2, by + 6)], fill=GREY_L)
            d.polygon([(cx - 3, by + 1), (cx - 7, by + 7), (cx - 4, by)], fill=GREY_D)
        d.ellipse([cx - 9, by - 4, cx + 6, by + 4], fill=WHITE)
        d.ellipse([cx - 6, by - 2, cx + 3, by + 3], fill=(226, 224, 218))
        d.ellipse([cx + 4, by - 6, cx + 10, by], fill=WHITE)
        d.point((cx + 8, by - 3), fill=DARK)
        d.polygon([(cx + 9, by - 3), (cx + 14, by - 2), (cx + 9, by - 1)], fill=BEAK)
        d.point((cx + 13, by - 2), fill=BEAK_D)
        d.line([(cx - 3, by + 4), (cx - 7, by + 5)], fill=LEG, width=1)
    return L


gull_prev = Image.new("RGB", (5 * 34 * 5, 32 * 5), (240, 190, 140))
for _i, _pose in enumerate(["stand", "look", "peck", "flyA", "flyB"]):
    _g = gull_layer(_pose)
    _g.save(os.path.join(OUT, "gull_" + _pose + ".png"))
    print("wrote", os.path.join(OUT, "gull_" + _pose + ".png"), _g.size)
    _big = _g.resize((34 * 5, 32 * 5), Image.NEAREST)
    gull_prev.paste(_big, (_i * 34 * 5, 0), _big)
gull_prev.save("/var/folders/cn/t59nl_qd2fqcbvlp4rqcjfvr0000gn/T/opencode/gull_sprites.png")


# ============================================================================
# Item icons (16x16, MI2-style inventory pictures)
# ============================================================================
def item_icon(name):
    L = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    A = lambda c: c + (255,)
    OUT = (46, 34, 36)

    def R(x0, y0, x1, y1, c):
        d.rectangle([x0, y0, x1, y1], fill=A(c))

    def E(x0, y0, x1, y1, c):
        d.ellipse([x0, y0, x1, y1], fill=A(c))

    def P(pts, c):
        d.polygon(pts, fill=A(c))

    def LN(pts, c, w=1):
        d.line(pts, fill=A(c), width=w)

    if name == "karta":
        P([(1, 4), (5, 2), (9, 4), (14, 2), (14, 12), (10, 14), (6, 12), (2, 14)], (206, 186, 140))
        P([(1, 4), (5, 2), (5, 11), (2, 14)], (224, 206, 162))
        P([(9, 4), (14, 2), (14, 12), (10, 14)], (188, 166, 120))
        LN([(5, 3), (5, 11)], (140, 112, 76))
        LN([(9, 5), (9, 13)], (140, 112, 76))
        d.point((7, 7), fill=A((188, 56, 44))); d.point((8, 7), fill=A((188, 56, 44)))
        d.point((10, 9), fill=A((188, 56, 44))); d.point((11, 9), fill=A((188, 56, 44)))
        LN([(2, 5), (4, 4)], (156, 130, 90))
        LN([(11, 12), (13, 11)], (156, 130, 90))
        LN([(1, 14), (14, 12)], OUT)
    elif name == "apple":
        E(2, 5, 13, 15, (176, 40, 40))
        E(3, 5, 12, 14, (214, 58, 52))
        E(4, 6, 8, 10, (244, 128, 108))
        d.point((6, 7), fill=A((250, 190, 160))); d.point((5, 8), fill=A((250, 190, 160)))
        LN([(8, 5), (8, 2)], (104, 70, 44), 1)
        E(9, 2, 13, 5, (96, 140, 70))
        E(10, 2, 12, 4, (140, 178, 96))
    elif name == "grogapple":
        E(2, 5, 13, 15, (70, 130, 60))
        E(3, 5, 12, 14, (130, 208, 80))
        E(4, 6, 8, 10, (196, 240, 120))
        d.point((6, 7), fill=A((240, 252, 190)))
        LN([(8, 5), (8, 2)], (104, 70, 44), 1)
        E(9, 2, 13, 5, (96, 140, 70))
        d.point((13, 7), fill=A((214, 250, 150))); d.point((2, 11), fill=A((214, 250, 150)))
        d.point((12, 13), fill=A((90, 160, 70)))
    elif name == "aror":
        # two oars leaning side by side
        for (ox, oy) in [(3, 0), (8, 1)]:
            LN([(ox + 2, oy + 4), (ox + 5, oy + 14)], (104, 74, 50), 2)
            LN([(ox + 1, oy + 4), (ox + 4, oy + 14)], (206, 168, 112), 2)
            LN([(ox + 1, oy + 4), (ox + 4, oy + 13)], (238, 208, 152), 1)
            P([(ox, oy), (ox + 4, oy), (ox + 4, oy + 6), (ox + 1, oy + 6)], (150, 112, 78))
            P([(ox + 1, oy + 1), (ox + 3, oy + 1), (ox + 3, oy + 5), (ox + 1, oy + 5)], (212, 176, 120))
            LN([(ox + 2, oy + 6), (ox + 3, oy + 6)], (120, 86, 60))
        LN([(4, 6), (12, 15)], OUT)
    elif name == "rep":
        # coiled rope
        for i, (rx, ry, col) in enumerate([(6, 5, (150, 120, 78)), (5, 4, (200, 168, 112)), (3.2, 2.4, (166, 134, 86)),
                                           (1.6, 1.0, (222, 194, 140))]):
            d.ellipse([8 - rx, 8 - ry, 8 + rx, 8 + ry], outline=A(col))
        LN([(9, 9), (12, 12), (14, 12)], (200, 168, 112), 1)
        LN([(10, 8), (13, 11), (15, 11)], (128, 102, 72), 1)
        d.arc([2, 3, 14, 13], 200, 340, fill=A((236, 210, 160)))
    elif name == "eka":
        P([(1, 8), (3, 6), (13, 6), (15, 7), (15, 9), (13, 12), (3, 12)], (52, 84, 104))
        P([(2, 8), (4, 7), (13, 7), (14, 8), (12, 11), (3, 11)], (74, 114, 134))
        LN([(3, 8), (13, 8)], (236, 230, 212))
        LN([(3, 10), (12, 10)], (46, 78, 100))
        P([(6, 9), (10, 8), (11, 11), (7, 11)], (206, 170, 116))
        LN([(6, 9), (10, 8)], (238, 208, 152))
        LN([(1, 9), (2, 12)], OUT); LN([(2, 12), (13, 12)], OUT)
        LN([(14, 6), (15, 5)], (196, 182, 160))
    elif name == "plankor":
        for (pts, c, h) in [([(1, 6), (12, 1), (14, 4), (3, 9)], (190, 154, 104), (224, 192, 136)),
                            ([(1, 11), (12, 6), (14, 9), (3, 14)], (206, 170, 116), (238, 208, 152)),
                            ([(4, 3), (9, 1), (11, 3), (6, 5)], (172, 138, 94), (212, 180, 124))]:
            P(pts, c); LN([pts[0], pts[1]], h)
        d.point((4, 7), fill=A((84, 62, 48))); d.point((10, 4), fill=A((84, 62, 48)))
        d.point((5, 12), fill=A((84, 62, 48))); d.point((11, 9), fill=A((84, 62, 48)))
        LN([(2, 14), (13, 9)], (110, 82, 58))
    elif name == "drivved":
        LN([(1, 11), (4, 9), (8, 8), (14, 5)], (124, 112, 104), 4)
        LN([(1, 11), (4, 9), (8, 8), (14, 5)], (194, 182, 160), 3)
        LN([(2, 10), (5, 8), (9, 7), (13, 5)], (232, 222, 204), 1)
        LN([(7, 8), (10, 11), (14, 12)], (184, 172, 152), 2)
        LN([(7, 7), (10, 10)], (228, 218, 200), 1)
        d.point((9, 7), fill=A((116, 102, 96))); d.point((10, 8), fill=A((138, 122, 110)))
        LN([(3, 13), (9, 12)], (170, 156, 138), 2)
    elif name == "ved":
        # bundle of firewood, tied
        for (cx, cy, r) in [(5, 6, 3), (10, 5, 3), (7, 9, 3), (11, 10, 3), (5, 11, 2)]:
            E(cx - r, cy - r, cx + r, cy + r, (74, 52, 44))
            E(cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1, (156, 108, 70))
            E(cx - 1, cy - 1, cx + 1, cy + 1, (208, 164, 112))
        LN([(3, 8), (13, 8)], (120, 90, 60))
        LN([(3, 9), (13, 9)], (196, 164, 112))
        R(7, 7, 8, 10, (70, 50, 40))
    elif name == "bulle":
        # cinnamon bun
        E(2, 4, 14, 14, (120, 76, 44))
        E(2, 3, 13, 13, (186, 128, 72))
        E(3, 4, 12, 12, (226, 170, 102))
        LN([(5, 10), (6, 8), (8, 7), (10, 8), (10, 10), (8, 11), (7, 10)], (126, 80, 46))
        d.point((6, 6), fill=A((246, 206, 150))); d.point((9, 6), fill=A((242, 196, 136)))
        d.point((5, 9), fill=A((246, 214, 164)))
        d.point((11, 11), fill=A((150, 100, 58)))
        LN([(4, 4), (10, 4)], (244, 198, 140))
    elif name == "glass":
        # ice cream cone
        P([(5, 8), (11, 8), (8, 15)], (196, 150, 92))
        P([(6, 8), (8, 8), (8, 15)], (226, 182, 118))
        LN([(6, 10), (10, 10)], (150, 108, 68)); LN([(7, 12), (9, 12)], (150, 108, 68))
        E(2, 3, 9, 9, (244, 238, 222))
        E(7, 3, 14, 9, (246, 240, 226))
        E(4, 5, 12, 10, (240, 232, 212))
        E(5, 1, 11, 6, (250, 246, 234))
        E(6, 2, 8, 4, (255, 252, 244))
        d.point((4, 7), fill=A((232, 150, 170))); d.point((11, 6), fill=A((232, 150, 170)))
        d.point((8, 8), fill=A((228, 140, 160)))
        LN([(2, 9), (6, 11)], (180, 170, 158))
    elif name == "nyckel":
        # old iron key
        d.ellipse([1, 2, 8, 9], outline=A(OUT))
        d.ellipse([2, 3, 7, 8], outline=A((170, 160, 146)))
        d.ellipse([3, 4, 6, 7], outline=A((104, 96, 92)))
        LN([(6, 8), (12, 14)], OUT, 3)
        LN([(6, 8), (12, 14)], (196, 186, 170), 2)
        LN([(6, 8), (10, 12)], (236, 228, 212), 1)
        R(10, 13, 14, 14, (104, 96, 92)); R(12, 11, 13, 12, (104, 96, 92))
        d.point((12, 14), fill=A((232, 224, 208))); d.point((13, 12), fill=A((170, 160, 146)))
    elif name == "ordbok":
        # thick dictionary
        R(2, 2, 13, 14, (58, 72, 84))
        R(1, 2, 12, 13, (76, 96, 74))
        R(2, 3, 11, 12, (96, 118, 88))
        R(2, 2, 3, 13, (52, 68, 56))
        R(4, 4, 11, 8, (236, 226, 200))
        LN([(5, 5), (10, 5)], (150, 60, 50)); LN([(5, 6), (9, 6)], (150, 60, 50))
        d.point((6, 7), fill=A((60, 50, 50))); d.point((8, 7), fill=A((60, 50, 50))); d.point((10, 7), fill=A((60, 50, 50)))
        R(12, 4, 13, 13, (232, 220, 192))
        LN([(12, 5), (13, 5)], (170, 156, 130)); LN([(12, 8), (13, 8)], (170, 156, 130))
        LN([(12, 11), (13, 11)], (170, 156, 130))
        LN([(2, 14), (13, 14)], OUT)
    return L


ITEM_ICON_FILES = {
    "Karta": "karta", "Äpple": "apple", "Grogäpple": "grogapple", "Åror": "aror", "Rep": "rep",
    "Trasig eka": "eka", "Plankor": "plankor", "Drivved": "drivved", "Ved": "ved",
    "Kanelbulle": "bulle", "Glass": "glass", "Nyckel": "nyckel", "Tysk ordbok": "ordbok",
}
_prev_items = Image.new("RGB", (len(ITEM_ICON_FILES) * 18 * 5, 16 * 5), (30, 26, 36))
for _i, (_nm, _f) in enumerate(ITEM_ICON_FILES.items()):
    _ic = item_icon(_f)
    _ic.save(os.path.join(OUT, "item_" + _f + ".png"))
    _big = _ic.resize((16 * 5, 16 * 5), Image.NEAREST)
    _prev_items.paste(_big, (_i * 18 * 5 + 5, 0), _big)
_prev_items.save("/var/folders/cn/t59nl_qd2fqcbvlp4rqcjfvr0000gn/T/opencode/item_icons.png")
print("item icons written:", len(ITEM_ICON_FILES))
