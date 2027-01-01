"""Pixel-art toolkit + SCUMM-style UI + shared sprites for the Faro game mockups.

Everything is drawn at 320x200 (scene area 320x146 + verb panel 54px) and
upscaled with nearest neighbour, like Monkey Island 1 on a VGA monitor.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, SH = 320, 200, 146

_BAYER = np.array([[0, 8, 2, 10],
                   [12, 4, 14, 6],
                   [3, 11, 1, 9],
                   [15, 7, 13, 5]], dtype=np.float32) / 16.0
BAYER = np.tile(_BAYER, (H // 4 + 2, W // 4 + 2))[:H, :W]

MONACO = "/System/Library/Fonts/Monaco.ttf"
TYPEWRITER = "/System/Library/Fonts/Supplemental/AmericanTypewriter.ttc"
ROCKWELL = "/System/Library/Fonts/Supplemental/Rockwell.ttc"
DIN = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
GEORGIA_B = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
CHALK = "/System/Library/Fonts/Supplemental/Chalkboard.ttc"


def lerp(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


def tint(c, other, t):
    return tuple(int(round(c[i] + (other[i] - c[i]) * t)) for i in range(3))


class Sc:
    """A 320x200 RGB canvas with helpers for PIL drawing and numpy pixel work."""

    def __init__(self):
        self.im = Image.new("RGB", (W, H), (0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def sync(self):
        self.d = ImageDraw.Draw(self.im)

    def arr(self):
        return np.asarray(self.im).astype(np.float32).copy()

    def put(self, a):
        self.im.paste(Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)))
        self.sync()

    def mask(self, fn):
        m = Image.new("L", (W, H), 0)
        fn(ImageDraw.Draw(m))
        return np.asarray(m) > 127

    def fill(self, mask, color, alpha=1.0, seed=0):
        a = self.arr()
        if alpha >= 1.0:
            a[mask] = color
        else:
            rng = np.random.default_rng(seed)
            a[mask & (rng.random((H, W)) < alpha)] = color
        self.put(a)

    def paste_layer(self, layer, x, y, flip=False):
        if flip:
            layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
        self.im.paste(layer, (int(x), int(y)), layer)
        self.sync()


# ----------------------------------------------------------------------------
# gradients, sky, clouds, water
# ----------------------------------------------------------------------------

def vgrad(sc, y0, y1, stops, x0=0, x1=W, step=16, noise=16):
    """Vertical dithered gradient. stops = [(t, (r,g,b)), ...]."""
    a = sc.arr()
    ys = np.arange(y0, y1, dtype=np.float32)
    t = (ys - y0) / max(1, (y1 - 1 - y0))
    ts = [s[0] for s in stops]
    cols = np.zeros((len(ys), 3), dtype=np.float32)
    for c in range(3):
        cols[:, c] = np.interp(t, ts, [s[1][c] for s in stops])
    band = BAYER[y0:y1, x0:x1, None]
    cols = cols[:, None, :] + (band - 0.5) * noise
    if step:
        cols = np.round(cols / step) * step
    a[y0:y1, x0:x1] = np.clip(cols, 0, 255)
    sc.put(a)


def cloud(sc, cx, cy, w, h, hi, sh, seed=0, shadow_frac=0.45, flat_y=None):
    rng = random.Random(seed)

    def draw(d):
        for i in range(5):
            fx = (i - 2) / 5.0
            rx = w * (0.15 + 0.10 * rng.random()) * (1.35 if i in (1, 2, 3) else 0.85)
            ry = h * (0.26 + 0.14 * rng.random()) * (1.35 if i in (1, 2, 3) else 0.8)
            ex = cx + fx * w * 0.82
            ey = cy - ry * 0.30 * rng.random() + (h * 0.12 if i in (1, 3) else 0)
            d.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=255)
        d.rectangle([cx - w * 0.44, cy - h * 0.04, cx + w * 0.44, cy + h * 0.25], fill=255)

    m = sc.mask(draw)
    ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return
    yy = np.arange(H)[:, None]
    top, bot = ys.min(), ys.max()
    if flat_y is not None:
        m &= yy <= flat_y
        ys, xs = np.nonzero(m)
        top, bot = ys.min(), ys.max()
    frac = (yy - top) / max(1, bot - top)
    a = sc.arr()
    a[m] = hi
    dith = (BAYER - 0.5) * 0.30
    lower = m & (frac > (1.0 - shadow_frac) + dith)
    a[lower] = sh
    rim = m & (frac < 0.14)
    a[rim] = tuple(min(255, int(v + 14)) for v in hi)
    # soft dithered bottom fade
    rim2 = m & (frac > (1.0 - shadow_frac) - 0.14) & (frac <= (1.0 - shadow_frac) + dith)
    a[rim2] = tuple((hi[i] + sh[i]) // 2 for i in range(3))
    sc.put(a)


def dash_texture(sc, mask, colors, n, seed, lmin=3, lmax=14, th=1, weights=None):
    """Horizontal dashes (water ripples, sparkle) scattered inside mask."""
    rng = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return
    for _ in range(n):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        L = rng.randint(lmin, lmax)
        c = rng.choices(colors, weights=weights)[0] if weights else rng.choice(colors)
        sc.d.line([(x, y), (x + L, y + rng.choice([0, 0, 0, 1, -1]))], fill=c, width=th)


def scatter_points(mask, n, seed):
    rng = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return []
    return [(int(xs[rng.randrange(len(xs))]), int(ys[rng.randrange(len(ys))])) for _ in range(n)]


def tufts(sc, mask, n, colors, seed, hmin=2, hmax=6, width=1):
    """Grass blades growing up from scattered points inside mask."""
    rng = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return
    for _ in range(n):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        h = rng.randint(hmin, hmax)
        c = rng.choice(colors)
        mid = (x + rng.choice([-1, 0, 1]), y - h // 2)
        top = (x + rng.choice([-2, -1, 0, 1, 2]) // (2 if h < 4 else 1), y - h)
        sc.d.line([(x, y), mid, top], fill=c, width=width)


def birds(sc, pts, color, size=2):
    for x, y in pts:
        s = size
        sc.d.line([(x - s, y - s // 2 + 1), (x, y), (x + s, y - s // 2 + 1)], fill=color)
        sc.d.line([(x - s // 2, y - 1), (x, y), (x + s // 2, y - 1)], fill=color)


# ----------------------------------------------------------------------------
# text (aliased bitmap stamps)
# ----------------------------------------------------------------------------

_font_cache = {}


def _font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_mask(text, path, size, threshold=110, spacing=0):
    font = _font(path, size)
    l, t, r, b = font.getbbox(text)
    pad = 2
    m = Image.new("L", (max(1, r - l + pad * 2), max(1, b - t + pad * 2)), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=font, fill=255)
    return np.asarray(m) > threshold


def stamp_mask(sc, mask, x, y, color):
    a = sc.arr()
    h, w = mask.shape
    x, y = int(x), int(y)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    a[y0:y1, x0:x1][sub] = color
    sc.put(a)


def draw_text(sc, text, x, y, path, size, color, anchor="lt", shadow=None,
              outline=None, threshold=110, spacing=0):
    m = text_mask(text, path, size, threshold, spacing)
    h, w = m.shape
    if anchor == "mt" or anchor == "mm":
        x = x - w // 2
    if anchor == "rt" or anchor == "rm":
        x = x - w
    if "m" in anchor[1:]:
        y = y - h // 2
    if "b" in anchor[1:]:
        y = y - h
    if outline is not None:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, 1), (1, 1), (-1, -1), (1, -1)):
            stamp_mask(sc, m, x + dx, y + dy, outline)
    if shadow is not None:
        stamp_mask(sc, m, x + 1, y + 1, shadow)
    stamp_mask(sc, m, x, y, color)
    return w, h


# ----------------------------------------------------------------------------
# Oskar, the 10-year-old hero
# ----------------------------------------------------------------------------

SKIN = (238, 190, 148)
SKIN_S = (198, 148, 110)
SKIN_H = (250, 216, 176)
HAIR = (98, 64, 40)
HAIR_H = (140, 96, 54)
HAIR_D = (64, 42, 30)
SHIRT = (240, 234, 218)
SHIRT_S = (186, 182, 172)
STRIPE = (190, 58, 48)
DENIM = (58, 94, 152)
DENIM_H = (92, 130, 184)
DENIM_D = (36, 58, 104)
SHOE = (234, 229, 212)
SHOE_S = (150, 146, 140)
BROW = (70, 46, 34)
INK = (42, 34, 42)
MOUTH = (150, 74, 64)


def _rgba(c):
    return c + (255,)


def oskar(sc, x, y, pose="stand", face="right", as_layer=False):
    """Draw Oskar with his feet at (x, y).
    pose: stand, hips, point, think, hold, wave, walkA, walkB.
    as_layer=True returns the RGBA sprite layer instead of pasting it (anchor 40, 82)."""
    LW, LH = 81, 90
    ax, fy = 40, 82
    L = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)

    def R(x0, y0, x1, y1, c):
        d.rectangle([ax + x0, fy + y0, ax + x1, fy + y1], fill=_rgba(c))

    def E(x0, y0, x1, y1, c):
        d.ellipse([ax + x0, fy + y0, ax + x1, fy + y1], fill=_rgba(c))

    def P(pts, c):
        d.polygon([(ax + px, fy + py) for px, py in pts], fill=_rgba(c))

    def LN(pts, c, w=1):
        d.line([(ax + px, fy + py) for px, py in pts], fill=_rgba(c), width=w)

    def limb(pts, c, w, caps=True):
        d.line([(ax + px, fy + py) for px, py in pts], fill=_rgba(c), width=w, joint="curve")
        if caps:
            r = (w - 1) / 2.0
            for px, py in (pts[0], pts[-1]):
                d.ellipse([ax + px - r, fy + py - r, ax + px + r, fy + py + r], fill=_rgba(c))

    def arm(path, sleeve_idx):
        limb(path, SKIN_S, 4)
        limb([(px + 0, py + 0) for px, py in path], SKIN, 3, caps=False)
        sp = path[:sleeve_idx + 1]
        limb(sp, SHIRT, 5)
        # red cuff stripe at the sleeve end
        ex, ey = sp[-1]
        px, py = sp[-2] if len(sp) > 1 else (ex, ey + 1)
        dx, dy = ex - px, ey - py
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        d.line([(ax + ex - nx * 2, fy + ey - ny * 2), (ax + ex + nx * 2, fy + ey + ny * 2)],
               fill=_rgba(STRIPE), width=1)
        hx, hy = path[-1]
        E(hx - 2, hy - 2, hx + 2, hy + 2, SKIN)
        R(hx - 2, hy + 1, hx + 1, hy + 2, SKIN_S)

    # --- feet + legs -------------------------------------------------------
    if pose == "walkA":
        # stride: far leg back, near leg forward
        P([(-7, -18), (-3, -18), (-6, -8), (-10, -8)], SKIN_S)
        P([(-8, -9), (-4, -9), (-8, -4), (-12, -4)], SHIRT_S)
        d.rounded_rectangle([ax - 17, fy - 5, ax - 6, fy], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax - 17, fy - 5, ax - 6, fy - 1], radius=2, fill=_rgba(SHOE))
        R(-17, -2, -6, -1, SHOE_S)
        P([(1, -18), (5, -18), (8, -8), (4, -8)], SKIN)
        P([(4, -9), (8, -9), (8, -4), (4, -4)], SHIRT)
        d.rounded_rectangle([ax + 3, fy - 5, ax + 14, fy], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax + 3, fy - 5, ax + 14, fy - 1], radius=2, fill=_rgba(SHOE))
        R(3, -2, 14, -1, SHOE_S)
        R(11, -4, 13, -3, (255, 252, 240))
    elif pose == "walkB":
        # passing: far leg lifted, near leg under the body
        P([(-5, -18), (-1, -18), (-2, -10), (-6, -10)], SKIN_S)
        P([(-6, -10), (-2, -10), (-3, -5), (-7, -5)], SHIRT_S)
        d.rounded_rectangle([ax - 11, fy - 7, ax - 2, fy - 2], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax - 11, fy - 7, ax - 2, fy - 3], radius=2, fill=_rgba(SHOE))
        R(-11, -4, -2, -3, SHOE_S)
        P([(1, -18), (5, -18), (5, -8), (1, -8)], SKIN)
        P([(1, -9), (5, -9), (5, -4), (1, -4)], SHIRT)
        d.rounded_rectangle([ax - 1, fy - 5, ax + 10, fy], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax - 1, fy - 5, ax + 10, fy - 1], radius=2, fill=_rgba(SHOE))
        R(-1, -2, 10, -1, SHOE_S)
        R(7, -4, 9, -3, (255, 252, 240))
    else:
        d.rounded_rectangle([ax - 12, fy - 5, ax - 1, fy], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax - 12, fy - 5, ax - 1, fy - 1], radius=2, fill=_rgba(SHOE))
        R(-12, -2, -1, -1, SHOE_S)
        d.rounded_rectangle([ax - 1, fy - 5, ax + 10, fy], radius=2, fill=_rgba(SHOE_S))
        d.rounded_rectangle([ax - 1, fy - 5, ax + 10, fy - 1], radius=2, fill=_rgba(SHOE))
        R(-1, -2, 10, -1, SHOE_S)
        R(7, -4, 9, -3, (255, 252, 240))

        R(-7, -17, -4, -8, SKIN_S)
        R(-7, -11, -4, -9, SKIN)
        R(2, -17, 5, -8, SKIN)
        R(2, -8, 5, -4, SHIRT)
        R(-7, -8, -4, -4, SHIRT_S)
        LN([(3, -13), (4, -13)], SKIN_S)

    # shorts
    R(-8, -30, 8, -22, DENIM)
    R(-8, -22, -1, -17, DENIM)
    R(1, -22, 8, -17, DENIM)
    R(-8, -24, -8, -17, DENIM_D)
    R(7, -29, 8, -17, DENIM_H)
    R(-7, -19, -2, -18, DENIM_H)
    R(2, -19, 7, -18, DENIM_H)

    # torso / striped shirt
    P([(-6, -43), (6, -43), (7, -40), (7, -28), (-7, -28), (-7, -40)], SHIRT)
    for yy in (-41, -38, -35, -32, -29):
        R(-6, yy, 6, yy, STRIPE)
    R(6, -42, 6, -29, SHIRT_S)
    R(-7, -33, -7, -29, SHIRT_S)

    # overalls bib + straps + waist
    R(-4, -36, 4, -28, DENIM)
    R(-4, -36, -4, -28, DENIM_H)
    R(4, -36, 4, -28, DENIM_D)
    R(-5, -43, -4, -35, DENIM)
    R(4, -43, 5, -35, DENIM)
    R(-5, -43, -4, -42, DENIM_H)
    R(-1, -33, 2, -31, DENIM_H)
    R(-8, -31, 8, -29, DENIM_D)
    R(-8, -30, 8, -29, DENIM)
    E(-5, -31, -3, -29, (236, 200, 96))
    E(3, -31, 5, -29, (236, 200, 96))

    # far arm (behind body, viewer-left)
    if pose == "hips":
        arm([(0, -40), (-10, -36), (-4, -29)], 1)
    elif pose == "think":
        arm([(-1, -40), (-8, -33), (-4, -26)], 1)
    elif pose == "walkA":
        arm([(-2, -40), (3, -35), (5, -30)], 1)
    elif pose == "walkB":
        arm([(-2, -40), (-7, -35), (-7, -30)], 1)
    else:
        arm([(-2, -40), (-7, -35), (-7, -29)], 1)

    # neck + head
    R(-1, -47, 1, -43, SKIN_S)
    E(-5, -57, 7, -44, SKIN)
    E(-5, -54, -3, -49, SKIN)  # cheek/ear side
    R(2, -46, 5, -45, SKIN_S)  # chin shade
    # nose
    P([(6, -52), (9, -49), (9, -47), (6, -46)], SKIN)
    R(8, -48, 9, -47, SKIN_S)
    # mouth
    R(3, -46, 5, -45, MOUTH)
    R(3, -46, 4, -46, (120, 56, 50))
    # eye
    R(2, -52, 4, -51, (250, 248, 240))
    R(4, -52, 4, -51, INK)
    R(1, -53, 4, -53, BROW)
    R(6, -49, 7, -48, (232, 168, 128))  # nose highlight/cheek

    # hair: cap + back + fringe + cowlick
    E(-8, -60, 6, -49, HAIR)
    E(-8, -56, -3, -46, HAIR)
    R(-8, -55, -5, -48, HAIR)
    P([(-4, -56), (6, -56), (6, -54), (4, -54), (4, -53), (2, -53), (2, -54), (0, -54),
       (0, -53), (-2, -53), (-2, -54), (-4, -54), (-4, -52), (-6, -52)], HAIR)
    LN([(-6, -51), (-4, -51)], HAIR_D)
    LN([(-6, -57), (-3, -59), (-1, -59)], HAIR_H)
    LN([(-3, -57), (0, -58)], HAIR_H)
    P([(-5, -59), (-2, -64), (-1, -59)], HAIR)
    P([(0, -60), (3, -64), (2, -59)], HAIR_H)
    LN([(-1, -58), (2, -59)], HAIR_D)

    # near arm
    if pose == "hips":
        arm([(2, -40), (11, -35), (5, -29)], 1)
    elif pose == "point":
        arm([(2, -40), (9, -39), (15, -38)], 1)
        R(17, -38, 19, -37, SKIN)
        R(15, -39, 17, -36, SKIN)
        R(13, -41, 16, -40, SKIN_S)
    elif pose == "think":
        arm([(2, -40), (9, -34), (3, -55)], 1)
        E(0, -59, 6, -54, SKIN)
        R(1, -59, 4, -58, SKIN_H)
    elif pose == "hold":
        arm([(2, -40), (7, -34), (11, -31)], 1)
    elif pose == "wave":
        arm([(2, -40), (10, -45), (11, -56)], 1)
        R(9, -59, 13, -56, SKIN)
    elif pose == "walkA":
        arm([(2, -40), (-2, -35), (-4, -30)], 1)
    elif pose == "walkB":
        arm([(2, -40), (7, -35), (9, -30)], 1)
    else:
        arm([(2, -40), (6, -34), (6, -29)], 1)

    # ground-contact shading is added by the scenes
    flip = face == "left"
    if as_layer:
        return L.transpose(Image.FLIP_LEFT_RIGHT) if flip else L
    sc.paste_layer(L, x - ax, y - fy, flip=flip)


def oskar_shadow(sc, x, y, w=22, color=(30, 40, 38), alpha=0.35):
    m = sc.mask(lambda d: d.ellipse([x - w // 2, y - 2, x + w // 2, y + 3], fill=255))
    sc.fill(m, color, alpha=alpha, seed=1)


# ----------------------------------------------------------------------------
# the German in the tree
# ----------------------------------------------------------------------------

def german(sc, x, y, phase=0):
    """Seated Bavarian tourist, waving. (x, y) = hip/seat point of the sprite."""
    LW, LH = 64, 64
    cx, hy = 30, 52
    L = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)

    def R(x0, y0, x1, y1, c):
        d.rectangle([cx + x0, hy + y0, cx + x1, hy + y1], fill=_rgba(c))

    def E(x0, y0, x1, y1, c):
        d.ellipse([cx + x0, hy + y0, cx + x1, hy + y1], fill=_rgba(c))

    def P(pts, c):
        d.polygon([(cx + px, hy + py) for px, py in pts], fill=_rgba(c))

    def LN(pts, c, w=1):
        d.line([(cx + px, hy + py) for px, py in pts], fill=_rgba(c), width=w)

    WHITE = (242, 238, 224)
    WS = (192, 188, 176)
    LEDER = (128, 84, 48)
    LEDER_D = (86, 54, 34)
    LEDER_H = (166, 116, 68)
    HAIRG = (150, 126, 110)
    HATG = (62, 104, 64)
    HATG_D = (38, 70, 46)
    HAT_H = (104, 146, 84)

    # dangling legs (behind torso): lederhosen thigh, white sock, brown shoe
    E(-9, 0, 3, 12, LEDER)
    R(-9, 6, 2, 12, LEDER_D)
    R(-8, 10, -3, 19, (236, 232, 216))
    R(-6, 13, -4, 19, WS)
    d.rounded_rectangle([cx - 11, hy + 18, cx - 1, hy + 23], radius=2, fill=_rgba((104, 66, 40)))
    R(-11, 21, -2, 22, (64, 40, 30))
    E(1, 3, 12, 13, LEDER)
    R(3, 11, 8, 19, (236, 232, 216))
    R(6, 13, 7, 19, WS)
    d.rounded_rectangle([cx + 2, hy + 18, cx + 12, hy + 23], radius=2, fill=_rgba((104, 66, 40)))
    R(2, 21, 12, 22, (64, 40, 30))

    # torso: white shirt
    P([(-7, -18), (7, -18), (8, -8), (6, 2), (-6, 2), (-8, -8)], WHITE)
    R(6, -16, 7, -4, WS)
    R(-7, -4, 6, -2, LEDER_D)  # belt
    R(-7, -1, 6, 2, LEDER)
    R(-2, -1, 1, 2, LEDER_H)
    # lederhosen bib + suspenders
    R(-4, -10, 4, -2, LEDER)
    R(-4, -10, -3, -2, LEDER_H)
    R(-5, -17, -4, -9, LEDER_D)
    R(4, -17, 5, -9, LEDER_D)
    E(-5, -10, -3, -8, (232, 200, 110))
    E(3, -10, 5, -8, (232, 200, 110))

    # arms raised, waving (both), with white handkerchief
    def wrist_arm(path, side=1):
        d.line([(cx + px, hy + py) for px, py in path], fill=_rgba(SKIN_S), width=4, joint="curve")
        d.line([(cx + px, hy + py) for px, py in path], fill=_rgba(SKIN), width=2, joint="curve")
        sl = path[:2]
        d.line([(cx + px, hy + py) for px, py in sl], fill=_rgba(WHITE), width=5, joint="curve")
        ex, ey = path[1]
        d.line([(cx + ex - 2, hy + ey), (cx + ex + 2, hy + ey)], fill=_rgba(WS), width=1)
        hx, hyy = path[-1]
        E(hx - 2, hyy - 3, hx + 2, hyy + 1, SKIN)

    wrist_arm([(-5, -16), (-12, -22), (-11, -29)])
    wrist_arm([(5, -16), (13, -23), (12 + (1 if phase else 0), -31)])
    # handkerchief in the raised hand
    kx = 12 + (1 if phase else 0)
    P([(kx - 1, -32), (kx + 6, -35), (kx + 8, -31), (kx + 5, -30), (kx + 7, -27),
       (kx + 2, -28), (kx, -25)], WHITE)
    LN([(kx + 2, -31), (kx + 5, -32)], WS)
    LN([(kx + 2, -28), (kx + 5, -29)], WS)

    # head
    E(-5, -31, 6, -18, SKIN)
    E(-5, -25, -3, -21, SKIN)  # ear
    E(-3, -22, 5, -18, (226, 170, 130))  # jaw shading
    # hair at the sides
    E(-7, -30, -3, -22, HAIRG)
    E(4, -30, 7, -23, HAIRG)
    # glasses: round lenses
    for gx in (-3, 2):
        E(gx, -28, gx + 5, -23, (44, 40, 46))
        E(gx + 1, -27, gx + 4, -24, (226, 236, 240))
        R(gx + 2, -26, gx + 3, -25, INK)
    R(-1, -26, 2, -26, (44, 40, 46))
    # nose
    E(-1, -25, 3, -21, (238, 178, 136))
    E(-1, -22, 2, -20, (208, 142, 106))
    # big moustache
    P([(-5, -21), (-1, -22), (3, -22), (6, -21), (5, -18), (2, -19), (0, -18), (-2, -19), (-5, -18)], (92, 62, 44))
    LN([(-4, -20), (-1, -20)], (126, 90, 64))
    LN([(2, -20), (4, -20)], (126, 90, 64))
    R(-2, -18, 1, -17, (120, 60, 56))  # mouth
    # alpine hat
    E(-9, -35, 9, -31, HATG_D)  # brim
    E(-6, -41, 6, -32, HATG)    # crown
    E(-5, -41, 2, -36, HAT_H)
    R(-6, -35, 6, -33, (170, 60, 52) if False else (60, 84, 52))  # band
    LN([(3, -40), (7, -46)], (232, 222, 190), 2)  # feather
    LN([(3, -41), (6, -45)], (110, 140, 90))

    sc.paste_layer(L, x - cx, y - hy)


# ----------------------------------------------------------------------------
# sheep / lambs (Gotland style: white wool, dark heads and legs)
# ----------------------------------------------------------------------------

WOOL = (244, 240, 226)
WOOL_H = (255, 252, 240)
WOOL_S = (200, 194, 176)
WOOL_SS = (164, 158, 144)
WOOL_OUT = (118, 108, 98)
SHP_DARK = (84, 70, 60)
SHP_DARK_L = (118, 100, 86)
SHP_EYE = (30, 24, 26)


def sheep(sc, x, y, s=1.0, face="left", pose="look", lamb=False, seed=0, wool=WOOL):
    """Sheep with ground point (x, y) under the middle of the body."""
    LW, LH = 70, 64
    gx, gy = 35, 56  # ground anchor in layer
    L = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    wool_h = tuple(min(255, int(v + 12)) for v in wool)
    wool_s = shade(wool, 0.82)
    wool_ss = shade(wool, 0.68)

    def T(px, py):
        return (gx + px * s, gy + py * s)

    def E(x0, y0, x1, y1, c):
        a = T(x0, y0)
        b = T(x1, y1)
        d.ellipse([a[0], a[1], b[0], b[1]], fill=_rgba(c))

    def R(x0, y0, x1, y1, c):
        a = T(x0, y0)
        b = T(x1, y1)
        d.rectangle([a[0], a[1], b[0], b[1]], fill=_rgba(c))

    def P(pts, c):
        d.polygon([T(px, py) for px, py in pts], fill=_rgba(c))

    hs = 1.18 if lamb else 1.0  # lambs have proportionally bigger heads

    # legs (dark, with hooves) -- far pair first
    for lx0, lx1, far in ((-8, -5, True), (6, 9, True), (-5, -2, False), (9, 12, False)):
        c = shade(SHP_DARK, 0.82) if far else SHP_DARK
        R(lx0, -9, lx1, -2, c)
        R(lx0, -2, lx1, 0, (48, 40, 38))
        R(lx1, -9, lx1, -2, shade(c, 0.78))

    # grazing head goes under the wool
    if pose == "graze":
        hx = -14 * hs
        hy = -9
        E(hx - 6 * hs, hy - 7 * hs, hx + 5 * hs, hy + 5 * hs, SHP_DARK)
        E(hx - 9 * hs, hy - 2 * hs, hx - 2 * hs, hy + 4 * hs, SHP_DARK_L)
        E(hx - 7 * hs, hy - 8 * hs, hx - 2 * hs, hy - 4 * hs, wool_s)  # forelock
        P([(hx + 2 * hs, hy - 7 * hs), (hx + 8 * hs, hy - 10 * hs), (hx + 6 * hs, hy - 4 * hs)], SHP_DARK)
        P([(hx - 5 * hs, hy - 7 * hs), (hx - 8 * hs, hy - 11 * hs), (hx - 2 * hs, hy - 8 * hs)], SHP_DARK_L)
        E(hx - 9 * hs, hy + 1 * hs, hx - 7 * hs, hy + 4 * hs, (60, 48, 46))

    # woolly body: union of bumps
    bumps = [(-13, -21, 12, -8), (-10, -23, -2, -12), (-2, -24, 6, -12), (5, -22, 13, -10),
             (-13, -16, -7, -8), (8, -16, 13, -8), (-4, -15, 4, -7)]
    body = Image.new("L", (LW, LH), 0)
    bd = ImageDraw.Draw(body)
    for bx0, by0, bx1, by1 in bumps:
        a = T(bx0, by0)
        b = T(bx1, by1)
        bd.ellipse([a[0], a[1], b[0], b[1]], fill=255)
    bm = np.asarray(body).astype(np.float32) / 255.0
    # outline via max filter
    from PIL import ImageFilter
    dil = np.asarray(body.filter(ImageFilter.MaxFilter(3))).astype(np.int16)
    outline = (dil > 127) & (bm < 0.5)
    la = np.asarray(L).astype(np.uint8).copy()
    la[outline] = WOOL_OUT + (255,)
    # wool base with dithered shading towards the belly and right side
    yy, xx = np.mgrid[0:LH, 0:LW]
    ty = (yy - (gy - 22 * s)) / (16 * s)
    tx = (xx - gx) / (15 * s)
    sel = bm > 0.5
    base = np.zeros((LH, LW, 3), dtype=np.float32)
    base[:] = wool
    shade_amt = 0.55 * ty + 0.35 * tx
    noise = (BAYER[:LH, :LW] - 0.5) * 0.5
    m_s = sel & (shade_amt + noise > 0.45)
    m_ss = sel & (shade_amt + noise > 0.85)
    m_h = sel & (shade_amt + noise < -0.55)
    base[m_s] = wool_s
    base[m_ss] = wool_ss
    base[m_h] = wool_h
    la[sel, :3] = np.clip(base[sel], 0, 255).astype(np.uint8)
    la[sel, 3] = 255
    L = Image.fromarray(la, "RGBA")
    d = ImageDraw.Draw(L)

    # wool curl marks
    rng = random.Random(seed)
    for _ in range(7 if not lamb else 5):
        px = rng.uniform(-10, 10)
        py = rng.uniform(-20, -10)
        a = T(px, py)
        b = T(px + 2.2, py + 1.8)
        d.arc([a[0], a[1], b[0], b[1]], start=20, end=250, fill=_rgba(wool_ss))

    # tail
    E(12, -18, 17, -12, wool)
    E(14, -15, 17, -12, wool_s)

    # head (looking / bleating)
    if pose in ("look", "bleat"):
        hx, hy = -15 * hs, -16
        # neck shadow under wool
        E(hx + 3 * hs, hy - 2 * hs, hx + 10 * hs, hy + 6 * hs, SHP_DARK)
        # ears behind
        P([(hx + 2 * hs, hy - 4 * hs), (hx + 9 * hs, hy - 5 * hs), (hx + 9 * hs, hy - 2 * hs), (hx + 4 * hs, hy - 1 * hs)], SHP_DARK)
        P([(hx - 2 * hs, hy - 4 * hs), (hx - 9 * hs, hy - 5 * hs), (hx - 9 * hs, hy - 2 * hs), (hx - 4 * hs, hy - 1 * hs)], SHP_DARK_L)
        E(hx + 3 * hs, hy - 4 * hs, hx + 8 * hs, hy - 2 * hs, (66, 54, 50))
        E(hx - 8 * hs, hy - 4 * hs, hx - 3 * hs, hy - 2 * hs, (96, 80, 70))
        # head (3/4 view, looking left and a little at the viewer)
        E(hx - 6 * hs, hy - 6 * hs, hx + 5 * hs, hy + 5 * hs, SHP_DARK)
        E(hx - 6 * hs, hy - 1 * hs, hx - 1 * hs, hy + 5 * hs, SHP_DARK_L)  # muzzle
        E(hx + 2 * hs, hy - 6 * hs, hx + 6 * hs, hy + 0 * hs, SHP_DARK)   # far cheek
        # wool forelock
        E(hx - 6 * hs, hy - 8 * hs, hx + 3 * hs, hy - 2 * hs, wool)
        E(hx - 5 * hs, hy - 7 * hs, hx - 1 * hs, hy - 4 * hs, wool_h)
        E(hx - 4 * hs, hy - 5 * hs, hx - 1 * hs, hy - 3 * hs, wool_s)
        # eyes: two little whites with pupils
        for ex in (hx - 2 * hs, hx + 2 * hs):
            E(ex, hy - 2 * hs, ex + 2.4 * hs, hy + 0.4 * hs, (246, 242, 232))
            R(ex + 0.9 * hs, hy - 1.4 * hs, ex + 1.8 * hs, hy - 0.2 * hs, SHP_EYE)
        # nose + mouth
        E(hx - 6 * hs, hy + 1.5 * hs, hx - 3.5 * hs, hy + 3.5 * hs, (52, 42, 44))
        if lamb or pose == "bleat":
            E(hx - 5 * hs, hy + 3.5 * hs, hx - 2.5 * hs, hy + 5.5 * hs, (120, 64, 64))
            R(hx - 5 * hs, hy + 4 * hs, hx - 3 * hs, hy + 4.5 * hs, (60, 40, 44))

    flip = face == "right"
    sc.paste_layer(L, x - gx, y - gy, flip=flip)


# ----------------------------------------------------------------------------
# rauks (limestone sea stacks)
# ----------------------------------------------------------------------------

def rauk(sc, x, base_y, h, w, seed=0, lit=(240, 228, 202), mid=(182, 172, 156),
         dark=(112, 104, 114), cap=(208, 158, 76), cap_d=(160, 108, 56),
         light_side=-1, grass=None):
    """Irregular limestone stack with strata, lichen cap, lit from light_side."""
    rng = random.Random(seed)
    # profile: half-width fraction as function of height t (0 base .. 1 top)
    keys = [(0.0, 0.52), (0.12, 0.46), (0.3, 0.40), (0.5, 0.36), (0.68, 0.40),
            (0.82, 0.50), (0.93, 0.58), (1.0, 0.40)]
    ks = [k[0] + rng.uniform(-0.03, 0.03) for k in keys]
    ks[0], ks[-1] = 0.0, 1.0
    ks = sorted(max(0.0, min(1.0, k)) for k in ks)
    kw = [k[1] * rng.uniform(0.85, 1.12) for k in keys]
    kw[0] *= 1.15
    lean = rng.uniform(-0.10, 0.10) * w
    wav = rng.uniform(0, 6.28)
    a = sc.arr()

    rows = []
    for i in range(h):
        t = 1.0 - i / max(1, h - 1)  # 0 at top row? t=0 base, 1 top
        f = np.interp(t, ks, kw)
        cx = x + lean * t + math.sin(t * 5.0 + wav) * w * 0.05
        half = w * 0.5 * f
        # ragged edge
        jl = rng.uniform(-0.06, 0.06) * w
        jr = rng.uniform(-0.06, 0.06) * w
        if i == 0:
            jl = jr = 0
        rows.append((base_y - h + 1 + i, cx - half - jl, cx + half + jr, i, t))

    for (yy, xl, xr, i, t) in rows:
        if yy < 0 or yy >= H:
            continue
        xli, xri = int(round(xl)), int(round(xr))
        if xri <= xli:
            continue
        xli = max(0, xli)
        xri = min(W - 1, xri)
        xs = np.arange(xli, xri + 1)
        u = (xs - xl) / max(1.0, (xr - xl))  # 0 lit side .. 1 shadow side if light_side=-1
        if light_side > 0:
            u = 1.0 - u
        noise = (BAYER[yy % H, xs % W] - 0.5)
        # base 3 tones with dithered transitions
        col = np.zeros((len(xs), 3), dtype=np.float32)
        col[:] = mid
        sel_lit = (u + noise * 0.28) < 0.34
        sel_dark = (u + noise * 0.28) > 0.66
        col[sel_lit] = lit
        col[sel_dark] = dark
        # horizontal strata bands
        band = math.sin(t * h * 0.9 + wav) + 0.6 * math.sin(t * h * 0.37 + 1.7 * wav)
        if band > 0.85:
            col = np.clip(col * 0.80, 0, 255)
        elif band < -0.95:
            col = np.clip(col * 1.10 + 6, 0, 255)
        # vertical cracks
        if rng.random() < 0.16 and len(xs) > 5:
            cx_i = rng.randint(xli + 1, xri - 1)
            col[max(0, cx_i - xli)] = dark
        # lichen cap on the top rows
        if t > 0.90:
            capmix = (t - 0.90) / 0.10
            cm = np.array(cap, dtype=np.float32)
            cm2 = np.array(cap_d, dtype=np.float32)
            csel = (noise + 0.5) < capmix * 0.95
            col[csel] = cm + noise[csel, None] * 30
            col[(noise + 0.5) > 0.72] = cm2
        a[yy, xs] = np.clip(col, 0, 255)
    sc.put(a)

    if grass:
        # grass on the cap
        tufts(sc, sc.mask(lambda d: d.rectangle([x - w * 0.3, base_y - h - 3, x + w * 0.3, base_y - h + 1], fill=255)),
              6, grass, seed + 5, hmin=2, hmax=4)


# ----------------------------------------------------------------------------
# the eka (small wooden rowboat)
# ----------------------------------------------------------------------------

def eka(sc, cx, base_y, length=88, livery=(58, 104, 128), livery_d=(38, 70, 96),
        livery_h=(94, 144, 162), seed=0, oars=True):
    """Small clinker-built rowboat resting on the sand, bow to the left.
    (cx, base_y) is the centre of the keel line on the ground."""
    L = length
    x0 = cx - L // 2
    # hull silhouette (side view, slightly from above)
    top_y = base_y - 17
    gun = [(x0 + 1, top_y - 4), (x0 + 12, top_y), (x0 + L // 2, top_y + 2), (x0 + L - 8, top_y + 1),
           (x0 + L - 1, top_y - 5), (x0 + L + 1, top_y - 8)]
    bot = [(x0 + L - 5, base_y - 1), (x0 + L - 20, base_y), (x0 + L // 2, base_y + 1),
           (x0 + 16, base_y), (x0 + 5, base_y - 3)]
    hull = gun + bot
    hmask = sc.mask(lambda d: d.polygon(hull, fill=255))
    a = sc.arr()
    a[hmask] = (44, 36, 40)  # outline/underside
    sc.put(a)

    inner = sc.mask(lambda d: d.polygon(
        [(x0 + 4, top_y - 2), (x0 + 13, top_y + 2), (x0 + L // 2, top_y + 4), (x0 + L - 9, top_y + 3),
         (x0 + L - 2, top_y - 3), (x0 + L - 12, top_y + 5), (x0 + L // 2, top_y + 6),
         (x0 + 14, top_y + 5)], fill=255))
    sc.fill(inner, (40, 32, 34))

    # hull planks: stack of strakes clipped to the hull polygon
    strakes = [(0, 3, (52, 42, 44)), (3, 6, (96, 70, 52)), (6, 9, (120, 88, 62)),
               (9, 12, livery), (12, 15, livery_h), (15, 18, livery)]
    bands = Image.new("RGB", (W, H), (0, 0, 0))
    for (off0, off1, c) in strakes:
        bands.paste(c, [0, 0, W, H])
    # build via numpy: for each pixel in hull mask, compute distance below top edge
    ys, xs = np.nonzero(hmask)
    top_at = {}
    for xx in range(x0, x0 + L + 2):
        col_ys = ys[xs == xx]
        if len(col_ys):
            top_at[xx] = col_ys.min()
    a = sc.arr()
    for yy, xx in zip(ys, xs):
        ty = top_at.get(xx, yy)
        dy = yy - ty
        if dy < 3:
            c = (250, 244, 226) if dy == 2 else (48, 40, 44)  # white sheer stripe
        elif dy < 7:
            c = livery
        elif dy < 10:
            c = livery_h if (xx + 1) % 7 else livery_d
        elif dy < 14:
            c = livery
        elif dy < 17:
            c = livery_d
        else:
            c = (70, 54, 48)
        # plank seam every ~3.4 px: dark line
        seam = (yy - ty) in (3, 7, 11, 15)
        if seam:
            c = shade(c, 0.62)
        # subtle wood grain + rust specks
        if (xx * 7 + yy * 13) % 37 == 0:
            c = shade(c, 0.82)
        # bow/stern shading
        if xx < x0 + 16 or xx > x0 + L - 12:
            c = shade(c, 0.86)
        a[yy, xx] = c
    sc.put(a)
    # upper interior shadow along the gunwale
    m = sc.mask(lambda d: d.line([(x0 + 8, top_y - 1), (x0 + L // 2, top_y + 1), (x0 + L - 6, top_y - 1)],
                                 fill=255, width=2))
    sc.fill(m, (66, 52, 44), alpha=0.55, seed=3)

    # thwarts (seats)
    for fx in (0.30, 0.52, 0.74):
        tx = int(x0 + L * fx)
        sc.d.rectangle([tx, top_y - 1, tx + 6, top_y + 3], fill=(152, 112, 74))
        sc.d.line([(tx, top_y + 3), (tx + 6, top_y + 3)], fill=(88, 62, 44))
        sc.d.line([(tx, top_y - 1), (tx + 6, top_y - 1)], fill=(196, 154, 104))
    # ribs / frames inside
    for fx in (0.20, 0.40, 0.62, 0.84):
        tx = int(x0 + L * fx)
        sc.d.line([(tx, top_y + 2), (tx, top_y + 5)], fill=(92, 68, 50))

    # stem post (bow) and stern post
    sc.d.line([(x0 + 2, top_y - 5), (x0 + 5, base_y - 2)], fill=(58, 44, 40), width=2)
    sc.d.line([(x0 + L, top_y - 9), (x0 + L - 3, base_y)], fill=(58, 44, 40), width=2)
    sc.d.rectangle([x0 + L, top_y - 10, x0 + L + 1, top_y - 7], fill=(176, 130, 86))

    # oarlocks
    for fx in (0.36, 0.68):
        tx = int(x0 + L * fx)
        sc.d.line([(tx, top_y - 2), (tx + 1, top_y - 5)], fill=(70, 54, 44))
        sc.d.line([(tx + 1, top_y - 5), (tx + 3, top_y - 6)], fill=(70, 54, 44))

    if oars:
        # one oar lying across the boat, blade sticking out at the bow
        p0 = (x0 + 4, top_y - 9)
        p1 = (x0 + L * 0.62, top_y + 1)
        sc.d.line([p0, p1], fill=(190, 150, 98), width=3)
        sc.d.line([(p0[0], p0[1] - 1), (p1[0], p1[1] - 1)], fill=(224, 190, 132), width=1)
        sc.d.polygon([(x0 - 7, top_y - 13), (x0 + 9, top_y - 10), (x0 + 8, top_y - 5), (x0 - 6, top_y - 9)],
                     fill=(204, 164, 108))
        sc.d.line([(x0 - 7, top_y - 13), (x0 + 9, top_y - 10)], fill=(236, 204, 146))
        sc.d.line([(x0 - 6, top_y - 8), (x0 + 8, top_y - 5)], fill=(132, 98, 64))
        # rope coil at the bow
        for r in (5, 3):
            sc.d.ellipse([x0 + 12 - r, top_y + 1 - r // 2, x0 + 12 + r, top_y + 2 + r // 2], outline=(196, 170, 124))


# ----------------------------------------------------------------------------
# SCUMM-style verb panel (Monkey Island layout: 2 x 5 verbs + inventory)
# ----------------------------------------------------------------------------
import re as _re
_UI_FONT = None


def _ui_font():
    global _UI_FONT
    if _UI_FONT is None:
        import os
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "game.js")
        txt = open(path, encoding="utf-8").read()
        m = _re.search(r"const FONT = \{(.*?)\n\};", txt, _re.S)
        font = {}
        for mm in _re.finditer(r"[\"']([^\"']+)[\"']\s*:\s*'([^']*)'", m.group(1)):
            font[mm.group(1)] = mm.group(2)
        _UI_FONT = font
    return _UI_FONT


def _pnorm(text):
    return (str(text).replace("ß", "ss").replace("…", "...").replace("–", "-").replace("—", "-")
            .replace("×", "x").replace("·", ".").replace("Ê", "E").replace("ê", "e"))


def ptext_width(text, scale=1):
    return max(0, len(_pnorm(text)) * 6 * scale - scale)


def ptext(sc, text, x, y, color, scale=1):
    """Draw text with the same pixel font as the game (no antialiasing)."""
    font = _ui_font()
    a = sc.arr()
    cx = x
    for ch in _pnorm(text):
        rows = font.get(ch, font.get("?", "")).split("/")
        for r, row in enumerate(rows):
            for c, p in enumerate(row):
                if p == "X":
                    for sy in range(scale):
                        for sx in range(scale):
                            px = cx + c * scale + sx
                            py = y + r * scale + sy
                            if 0 <= px < W and 0 <= py < H:
                                a[py, px] = color
        cx += 6 * scale
    sc.put(a)


VERBS = [["Öppna", "Stäng"],
         ["Tryck på", "Dra i"],
         ["Gå till", "Plocka upp"],
         ["Prata med", "Ge"],
         ["Använd", "Titta på"]]
INVENTORY = ["Karta", "Rep", "Äpple"]

PANEL_Y = SH
SENT_BG = (16, 14, 22)
PANEL_BG = (30, 26, 36)
PANEL_DARK = (12, 10, 16)
PANEL_HI = (96, 82, 92)
TEXT_AMBER = (238, 184, 88)
TEXT_BRIGHT = (255, 238, 168)
TEXT_DIM = (150, 118, 84)
TEXT_SOFT = (226, 208, 160)


def draw_ui(sc, sentence, selected=None, inventory=None):
    """Draw the SCUMM panel: sentence line + 2x5 verbs + inventory."""
    if inventory is None:
        inventory = INVENTORY
    d = sc.d
    # --- sentence line
    d.rectangle([0, PANEL_Y, W - 1, PANEL_Y + 12], fill=SENT_BG)
    d.line([(0, PANEL_Y), (W - 1, PANEL_Y)], fill=(70, 58, 66))
    d.line([(0, PANEL_Y + 12), (W - 1, PANEL_Y + 12)], fill=TEXT_DIM)
    d.line([(0, PANEL_Y + 13), (W - 1, PANEL_Y + 13)], fill=PANEL_DARK)
    if isinstance(sentence, str):
        sentence = [(sentence, False)]
    x = 6
    for word, hi in sentence:
        ptext(sc, word, x, PANEL_Y + 1, TEXT_BRIGHT if hi else TEXT_AMBER)
        x += ptext_width(word) + 3
    d.rectangle([x + 2, PANEL_Y + 3, x + 5, PANEL_Y + 8], fill=TEXT_AMBER)

    # --- lower panel
    d.rectangle([0, PANEL_Y + 14, W - 1, H - 1], fill=PANEL_BG)
    d.line([(0, PANEL_Y + 14), (W - 1, PANEL_Y + 14)], fill=PANEL_HI)
    d.line([(0, PANEL_Y + 15), (W - 1, PANEL_Y + 15)], fill=(52, 44, 56))
    d.line([(0, H - 1), (W - 1, H - 1)], fill=PANEL_DARK)
    d.line([(0, PANEL_Y + 14), (0, H - 1)], fill=PANEL_HI)
    d.line([(W - 1, PANEL_Y + 14), (W - 1, H - 1)], fill=PANEL_DARK)

    # --- verbs: 2 columns x 5 rows (Monkey Island style)
    colx = [8, 104]
    for r, row in enumerate(VERBS):
        for c, verb in enumerate(row):
            bx, by = colx[c], PANEL_Y + 15 + r * 7
            is_sel = selected is not None and verb == selected
            col = TEXT_AMBER
            if is_sel:
                d.rectangle([bx - 4, by - 1, bx + 89, by + 6], fill=(76, 56, 34))
                d.line([(bx - 4, by - 1), (bx + 89, by - 1)], fill=(156, 114, 56))
                col = (255, 244, 196)
            ptext(sc, verb, bx, by, col)

    # --- inventory on the right (2 columns x 3 rows)
    ix0 = 196
    d.rectangle([ix0 - 3, PANEL_Y + 18, ix0 - 3, H - 6], fill=(70, 58, 66))
    d.rectangle([ix0 - 2, PANEL_Y + 18, ix0 - 2, H - 6], fill=PANEL_DARK)
    d.rectangle([ix0 + 2, PANEL_Y + 18, W - 7, H - 7], fill=(22, 20, 30))
    d.rectangle([ix0 + 2, PANEL_Y + 18, W - 7, H - 7], fill=PANEL_DARK, outline=None) if False else None
    d.rectangle([ix0 + 2, PANEL_Y + 18, W - 7, PANEL_Y + 18], fill=PANEL_DARK)
    d.rectangle([ix0 + 2, PANEL_Y + 18, ix0 + 2, H - 7], fill=PANEL_DARK)
    d.rectangle([ix0 + 3, H - 7, W - 7, H - 7], fill=PANEL_HI)
    d.rectangle([W - 7, PANEL_Y + 19, W - 7, H - 7], fill=PANEL_HI)
    for i, item in enumerate(inventory):
        r, c = divmod(i, 2)
        px = ix0 + 3 + c * 56
        py = PANEL_Y + 19 + r * 9
        ptext(sc, item, px, py, TEXT_SOFT)

    for (rx, ry) in ((3, PANEL_Y + 17), (W - 5, PANEL_Y + 17), (3, H - 4), (W - 5, H - 4)):
        d.rectangle([rx, ry, rx + 1, ry + 1], fill=(170, 132, 70))



def gotland_flag(sc, fx, ftop):
    """The flag of Gotland: a blue cloth with the white lamb (Agnus Dei) carrying a
    red-cross banner. Hangs to the right of a flagpole at x=fx, top at y=ftop."""
    d = sc.d

    def P(pts, c):
        d.polygon([(fx + px, ftop + py) for px, py in pts], fill=c)

    BLUE = (36, 86, 160)
    BLUE_H = (76, 126, 196)
    BLUE_D = (22, 58, 122)
    WOOL = (246, 242, 230)
    WOOL_S = (196, 192, 184)
    GOLD = (242, 204, 96)
    GOLD_D = (190, 148, 56)
    RED = (200, 52, 46)
    # waving cloth
    P([(1, 1), (9, 0), (18, 2), (26, 1), (25, 6), (27, 10), (18, 11), (9, 10), (1, 11)], BLUE)
    P([(1, 1), (9, 0), (18, 2), (26, 1), (25, 3), (18, 4), (9, 2), (1, 3)], BLUE_H)
    P([(1, 9), (9, 9), (18, 10), (26, 9), (27, 10), (18, 11), (9, 10), (1, 11)], BLUE_D)
    # the lamb, facing left: body, head, ear, legs
    P([(4, 6), (6, 5), (10, 5), (12, 7), (11, 9), (7, 9), (5, 8)], WOOL)
    P([(4, 4), (7, 4), (7, 6), (4, 6)], WOOL)
    P([(3, 4), (4, 4), (4, 5), (3, 5)], WOOL)
    P([(7, 3), (8, 3), (8, 4), (7, 4)], WOOL_S)
    P([(6, 9), (7, 9), (7, 11), (6, 11)], WOOL_S)
    P([(10, 9), (11, 9), (11, 11), (10, 11)], WOOL_S)
    P([(4, 7), (6, 7), (5, 9), (4, 9)], (218, 214, 204))
    P([(4, 2), (6, 2), (6, 3), (4, 3)], GOLD)                 # halo
    P([(3, 3), (7, 3), (7, 3), (3, 3)], GOLD)
    # the cross-staff with the white banner and red cross
    P([(13, 2), (14, 2), (14, 11), (13, 11)], GOLD_D)
    P([(13, 2), (13, 2), (13, 10), (13, 10)], GOLD)
    P([(15, 1), (21, 1), (21, 6), (15, 6)], WOOL)
    P([(15, 1), (21, 1), (21, 2), (15, 2)], (255, 250, 240))
    P([(18, 1), (19, 1), (19, 6), (18, 6)], RED)
    P([(15, 3), (21, 3), (21, 4), (15, 4)], RED)


def finish(sc, name, out_dir, scale=4):
    """Crop to the full 320x200 and save a 4x nearest-neighbour PNG."""
    import os
    im = sc.im.crop((0, 0, W, H))
    big = im.resize((W * scale, H * scale), Image.NEAREST)
    path = os.path.join(out_dir, name)
    big.save(path)
    return path
