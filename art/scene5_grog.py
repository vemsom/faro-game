"""Scene 5 - Grogkvällen i hagen: familjen ska dricka grog och Oskar måste klara Grogprovet.

Famous Monkey Island flavour: the grog is glowing green, steaming and clearly lethal.
Variants (for the game): build() = full art, build(mug=False) = Oskar's mug gone,
build(apple=True) = apple on the grass + lamb distracted, build(wilted=True) = rose bush dead.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

import scene2_hagen as s2
import scene3_kutens as s3
import scene4_stranden as s4
from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, tufts, birds, draw_text,
                   oskar, oskar_shadow, sheep, finish, draw_ui, MONACO, ROCKWELL,
                   lerp, shade, SKIN, SKIN_S, SKIN_H, HAIR, INK, gotland_flag)

GRASS_L = (154, 156, 84)
GRASS_M = (116, 132, 74)
GRASS_D = (82, 104, 68)
GRASS_DD = (56, 82, 62)

PEWTER = (124, 120, 132)
PEWTER_H = (190, 186, 194)
PEWTER_D = (70, 68, 86)
GROG_D = (72, 148, 64)
GROG_M = (150, 232, 88)
GROG_H = (224, 252, 152)


def sun_glow(sc, sx, sy, strength=0.85):
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    yf = ys.astype(np.float32)
    xf = xs.astype(np.float32)
    dist = np.sqrt((xf - sx) ** 2 + (yf - sy) ** 2)
    a = sc.arr()
    glow = np.exp(-(dist / 22.0) ** 2) * strength + np.exp(-(dist / 55.0) ** 2) * 0.22
    warm = np.array([255, 214, 150], dtype=np.float32)
    g = np.clip(glow, 0, 0.9)[..., None]
    blend = a * (1 - g) + warm * g
    blend = blend + (BAYER[..., None] - 0.5) * 16
    blend = np.round(blend / 12) * 12
    sky = (yf < 68) & (xf >= 0)
    a[sky] = np.clip(blend[sky], 0, 255)
    sc.put(a)


def grog_mug(sc, x, y, w=9, h=10, glow=True, steam=True, tilt=False):
    """A pewter mug of glowing green grog. (x, y) = top-left of the body (liquid rim at y)."""
    d = sc.d
    if glow:
        m = sc.mask(lambda dd: dd.ellipse([x - 4, y - 4, x + w + 4, y + h + 3], fill=255))
        sc.fill(m, (124, 204, 92), alpha=0.20, seed=x * 3 + y)
    # handle
    if not tilt:
        d.arc([x + w - 4, y + 3, x + w + 3, y + h - 1], 270, 90, fill=PEWTER_D, width=2)
        d.arc([x + w - 4, y + 3, x + w + 3, y + h - 1], 280, 70, fill=PEWTER, width=1)
    # body
    d.rounded_rectangle([x, y + 2, x + w - 1, y + h], radius=2, fill=PEWTER_D)
    d.rounded_rectangle([x, y + 2, x + w - 2, y + h - 1], radius=2, fill=PEWTER)
    d.line([(x + w - 3, y + 4), (x + w - 3, y + h - 2)], fill=PEWTER_H)
    d.line([(x + 1, y + 4), (x + 1, y + h - 2)], fill=PEWTER_D)
    d.line([(x + 2, y + 6), (x + w - 4, y + 6)], fill=(98, 94, 110))
    # glowing liquid surface
    d.ellipse([x, y - 1, x + w - 2, y + 4], fill=GROG_D)
    d.ellipse([x + 1, y, x + w - 3, y + 3], fill=GROG_M)
    d.ellipse([x + 2, y, x + w - 4, y + 2], fill=GROG_H)
    # drips over the rim + bubbles
    for i, dx in enumerate((2, w // 2, w - 4)):
        if i != 1 or w > 9:
            d.point((x + dx, y + 4), fill=(196, 246, 124))
            d.point((x + dx, y + 5), fill=(128, 208, 84))
    d.point((x + w // 2 + 1, y + 3), fill=(70, 140, 64))
    if steam:
        sy = y - 3
        for (dx, dy, c) in [(2, 0, (228, 244, 214)), (3, -1, (228, 244, 214)), (2, -2, (200, 226, 190)),
                            (w - 4, -1, (228, 244, 214)), (w - 3, -2, (228, 244, 214)), (w - 2, -3, (200, 226, 190)),
                            (w - 5, -4, (188, 214, 178))]:
            d.point((x + dx, sy + dy), fill=c)


def jug_of_grog(sc, x, y, steam=True):
    """Big glass jug of grog on the table. (x, y) = bottom-left."""
    d = sc.d
    w, h = 17, 19
    m = sc.mask(lambda dd: dd.ellipse([x - 2, y - h + 2, x + w + 2, y + 1], fill=255))
    sc.fill(m, (124, 204, 92), alpha=0.22, seed=77)
    GLASS = (188, 210, 204)
    GLASS_H = (236, 246, 240)
    GLASS_D = (110, 138, 140)
    # body glass
    d.rounded_rectangle([x + 1, y - 13, x + w - 2, y - 1], radius=4, fill=GLASS_D)
    d.rounded_rectangle([x + 2, y - 13, x + w - 3, y - 2], radius=4, fill=GLASS)
    # green grog inside
    d.rounded_rectangle([x + 3, y - 10, x + w - 4, y - 3], radius=2, fill=GROG_D)
    d.rounded_rectangle([x + 4, y - 10, x + w - 5, y - 4], radius=2, fill=GROG_M)
    d.ellipse([x + 5, y - 9, x + w - 7, y - 5], fill=GROG_H)
    d.point((x + 6, y - 6), fill=(70, 140, 64))
    d.point((x + 8, y - 4), fill=(88, 170, 70))
    d.point((x + 10, y - 7), fill=(246, 255, 200))
    # glass highlights
    d.line([(x + 3, y - 12), (x + 3, y - 4)], fill=GLASS_H)
    d.line([(x + w - 4, y - 11), (x + w - 4, y - 4)], fill=GLASS_H)
    # neck + cork
    d.rectangle([x + 6, y - 17, x + w - 8, y - 13], fill=GLASS_D)
    d.rectangle([x + 7, y - 17, x + w - 9, y - 13], fill=GLASS)
    d.rectangle([x + 6, y - 20, x + w - 7, y - 17], fill=(156, 112, 72))
    d.line([(x + 7, y - 20), (x + w - 8, y - 20)], fill=(206, 160, 110))
    # wisp of steam from the cork
    if steam:
        for (px, py, c) in [(x + 8, y - 23, (226, 244, 214)), (x + 9, y - 25, (226, 244, 214)),
                            (x + 8, y - 27, (198, 224, 190)), (x + 10, y - 29, (190, 216, 184))]:
            d.point((px, py), fill=c)
    # spout
    d.polygon([(x + 1, y - 11), (x - 2, y - 14), (x + 2, y - 12)], fill=GLASS)
    # handle
    d.arc([x - 6, y - 12, x + 4, y - 2], 90, 270, fill=GLASS_D, width=2)
    d.arc([x - 6, y - 12, x + 4, y - 2], 100, 260, fill=GLASS_H, width=1)


def diners(sc, states=None):
    """Håkan (clean-shaven), Mannie and Mannen i hagen behind the long table.
    states: {'hakan': 'watch'|'sip'|'aww', 'mannie': ..., 'mannen': ...} (default watch).
    watch = staring at Oskar, mug raised; sip = eyes closed, mug at the mouth (drinking);
    aww = eyes squeezed shut, laughing/delighted."""
    st = {'hakan': 'watch', 'mannie': 'watch', 'mannen': 'watch'}
    if states:
        st.update(states)
    d = sc.d
    CLOSED = (84, 56, 46)
    MOUTH = (132, 76, 66)
    LIT = (246, 204, 164)

    def E(x0, y0, x1, y1, c):
        d.ellipse([x0, y0, x1, y1], fill=c)

    def R(x0, y0, x1, y1, c):
        d.rectangle([x0, y0, x1, y1], fill=c)

    def P(pts, c):
        d.polygon(pts, fill=c)

    def LN(pts, c, w=1):
        d.line(pts, fill=c, width=w)

    # ============================== HÅKAN (left, NO beard) =============================
    hst = st['hakan']
    # torso: blue checked shirt (sleeves rolled up) - a plain Fårö guy, not Bavarian
    P([(153, 112), (153, 93), (158, 88), (174, 88), (180, 93), (180, 112)], (106, 138, 164))
    P([(153, 112), (153, 95), (156, 90), (159, 90), (159, 112)], (76, 104, 132))
    P([(168, 112), (168, 94), (173, 92), (177, 96), (177, 112)], (142, 168, 188))
    for py_ in (95, 100, 105, 110):
        LN([(154, py_), (178, py_)], (72, 102, 128))
    for px_ in (161, 168, 175):
        LN([(px_, 96), (px_, 111)], (72, 102, 128))
    P([(158, 89), (165, 95), (172, 89), (169, 88), (165, 92), (161, 88)], (226, 232, 232))
    LN([(165, 95), (165, 111)], (222, 230, 232))
    for by_ in (98, 103, 108):
        d.point((165, by_), fill=(240, 226, 190))
    if hst != 'sip':
        # raised arm holding the mug (up-left)
        d.line([(156, 94), (148, 90), (141, 82)], fill=SKIN_S, width=6, joint="curve")
        d.line([(156, 94), (148, 90), (141, 82)], fill=SKIN, width=4, joint="curve")
        d.line([(157, 96), (150, 93)], fill=(106, 138, 164), width=7, joint="curve")
        d.line([(157, 94), (151, 91)], fill=(156, 184, 202), width=2, joint="curve")
        grog_mug(sc, 131, 66, w=10, h=11)
        E(136, 77, 144, 84, SKIN)
        E(137, 82, 142, 84, SKIN_S)
    # neck + clean-shaven face
    R(163, 88, 170, 96, (196, 146, 112))
    E(157, 70, 175, 91, SKIN)
    E(169, 73, 176, 87, LIT)
    E(154, 78, 159, 85, SKIN_S)                                                           # ear
    E(160, 83, 173, 92, SKIN)                                                             # chin / jaw
    R(164, 91, 170, 91, (206, 152, 116))
    LN([(159, 86), (160, 89)], (198, 148, 114))
    E(170, 79, 176, 85, SKIN_H)                                                           # nose
    E(170, 83, 175, 86, SKIN_S)
    d.point((160, 83), fill=(226, 148, 122))
    d.point((174, 82), fill=(226, 148, 122))
    R(160, 76, 164, 76, (92, 62, 42))
    R(168, 76, 172, 76, (92, 62, 42))
    if hst == 'watch':
        R(161, 78, 163, 78, (44, 36, 42))
        R(168, 78, 170, 78, (44, 36, 42))
        R(162, 79, 163, 79, (44, 36, 42))
        R(169, 79, 170, 79, (44, 36, 42))
        R(163, 86, 169, 86, MOUTH)
        d.point((162, 85), fill=(154, 94, 76))
        d.point((170, 85), fill=(154, 94, 76))
        R(165, 87, 168, 87, (226, 168, 130))
    elif hst == 'sip':
        R(161, 80, 164, 80, CLOSED)
        R(168, 80, 171, 80, CLOSED)
        d.point((160, 79), fill=CLOSED)
        d.point((172, 79), fill=CLOSED)
    else:  # aww
        for (px, py) in [(161, 80), (162, 79), (163, 79), (164, 80), (168, 80), (169, 79), (170, 79), (171, 80)]:
            d.point((px, py), fill=CLOSED)
        E(162, 84, 171, 92, (116, 56, 54))
        E(165, 88, 169, 91, (204, 106, 98))
        R(164, 85, 170, 85, (244, 236, 222))
        R(164, 86, 170, 86, (236, 226, 210))
    # short brown hair (no hat)
    E(155, 65, 176, 76, (98, 66, 44))
    E(163, 64, 176, 71, (140, 98, 60))
    P([(156, 73), (161, 75), (165, 73), (169, 75), (173, 73), (176, 75), (176, 68), (156, 68)], (98, 66, 44))
    LN([(158, 70), (165, 67)], (140, 98, 60))
    LN([(167, 67), (173, 69)], (140, 98, 60))
    P([(154, 73), (157, 72), (158, 85), (155, 86)], (98, 66, 44))
    P([(173, 72), (176, 73), (176, 83), (174, 84)], (98, 66, 44))
    if hst == 'sip':
        # mug at the mouth (drawn over the face)
        d.line([(156, 96), (160, 93), (169, 90)], fill=SKIN_S, width=5, joint="curve")
        d.line([(156, 96), (160, 93), (169, 90)], fill=SKIN, width=3, joint="curve")
        d.line([(157, 98), (161, 95)], fill=(106, 138, 164), width=7, joint="curve")
        d.line([(157, 96), (161, 94)], fill=(156, 184, 202), width=2, joint="curve")
        grog_mug(sc, 159, 82, w=10, h=11, steam=False)
        E(168, 87, 176, 94, SKIN)
        E(169, 92, 175, 94, SKIN_S)

    # ============================== MANNIE (middle) ====================================
    mst = st['mannie']
    P([(203, 112), (204, 97), (208, 92), (220, 92), (225, 97), (226, 112)], (192, 88, 80))
    P([(203, 112), (204, 98), (207, 94), (209, 94), (208, 112)], (152, 62, 64))
    LN([(224, 99), (224, 110)], (224, 126, 110))
    # white collar + polka dots (summer dress)
    P([(208, 92), (214, 100), (220, 92), (217, 92), (214, 96), (211, 92)], (242, 228, 210))
    for (dx_, dy_) in [(211, 101), (218, 103), (214, 106), (221, 108), (209, 109), (217, 110), (223, 101), (212, 112), (222, 112)]:
        d.point((dx_, dy_), fill=(246, 230, 206))
    if mst != 'sip':
        # raised arm + puffed sleeve
        d.line([(205, 95), (198, 91), (193, 84)], fill=SKIN_S, width=5, joint="curve")
        d.line([(205, 95), (198, 91), (193, 84)], fill=SKIN, width=3, joint="curve")
        E(200, 89, 210, 99, (206, 106, 94))
        E(202, 91, 208, 97, (170, 76, 74))
        grog_mug(sc, 185, 68, w=10, h=11)
        E(190, 80, 197, 86, SKIN)
    # neck + head
    R(211, 89, 217, 96, (198, 148, 114))
    E(205, 73, 222, 92, (240, 192, 152))
    E(217, 76, 222, 89, (250, 210, 172))
    E(202, 80, 206, 86, SKIN_S)
    E(218, 81, 224, 87, SKIN_H)
    E(218, 85, 223, 88, SKIN_S)
    d.point((208, 85), fill=(232, 140, 124))
    d.point((221, 84), fill=(232, 140, 124))
    R(208, 78, 211, 78, (104, 62, 40))
    R(216, 78, 219, 78, (104, 62, 40))
    if mst == 'watch':
        R(209, 80, 211, 80, (44, 36, 42))
        R(216, 80, 218, 80, (44, 36, 42))
        R(210, 81, 211, 81, (44, 36, 42))
        R(217, 81, 218, 81, (44, 36, 42))
        R(211, 87, 217, 87, (160, 78, 70))
        R(210, 86, 210, 86, (160, 78, 70))
        R(218, 86, 218, 86, (160, 78, 70))
        R(212, 88, 215, 88, (214, 140, 124))
    elif mst == 'sip':
        R(208, 81, 211, 81, CLOSED)
        R(216, 81, 219, 81, CLOSED)
        d.point((207, 80), fill=CLOSED)
        d.point((220, 80), fill=CLOSED)
    else:  # aww
        for (px, py) in [(208, 81), (209, 80), (210, 80), (211, 81), (215, 81), (216, 80), (217, 80), (218, 81)]:
            d.point((px, py), fill=CLOSED)
        E(210, 85, 219, 92, (118, 58, 56))
        E(212, 88, 217, 91, (206, 108, 98))
        R(211, 86, 218, 86, (244, 236, 222))
    # loose auburn hair, shoulder length (no bun)
    E(204, 69, 222, 79, (150, 78, 48))
    E(202, 76, 208, 94, (150, 78, 48))
    E(222, 76, 229, 92, (150, 78, 48))
    E(202, 90, 209, 99, (136, 68, 44))
    E(221, 91, 229, 99, (136, 68, 44))
    P([(206, 77), (210, 74), (217, 75), (222, 78), (221, 79), (216, 79), (212, 78), (207, 79)], (164, 90, 56))
    LN([(208, 72), (216, 70)], (200, 120, 74))
    LN([(215, 71), (221, 74)], (190, 110, 66))
    LN([(224, 80), (227, 87)], (190, 110, 66))
    d.point((211, 75), fill=(226, 152, 94))
    if mst == 'sip':
        # mug at the mouth + arm across
        d.line([(205, 97), (207, 93), (214, 90)], fill=SKIN_S, width=5, joint="curve")
        d.line([(205, 97), (207, 93), (214, 90)], fill=SKIN, width=3, joint="curve")
        E(200, 90, 210, 100, (206, 106, 94))
        E(202, 92, 208, 98, (170, 76, 74))
        grog_mug(sc, 207, 83, w=10, h=11, steam=False)
        E(215, 88, 222, 94, SKIN)
        E(216, 92, 221, 94, SKIN_S)

    # ============================== MANNEN I HAGEN (right) ============================
    fst = st['mannen']
    # olive work jacket (Fårö farmer), seated lower behind the table
    P([(252, 112), (253, 99), (259, 94), (274, 94), (280, 99), (280, 112)], (96, 104, 76))
    P([(252, 112), (253, 100), (257, 96), (259, 96), (259, 112)], (68, 76, 62))
    P([(272, 112), (272, 97), (277, 98), (280, 101), (280, 112)], (140, 140, 102))
    P([(260, 95), (268, 95), (265, 102)], (222, 212, 190))                                # shirt front
    LN([(262, 97), (266, 99)], (150, 86, 72))
    LN([(266, 97), (262, 99)], (150, 86, 72))
    d.point((263, 100), fill=(70, 58, 52))
    d.point((265, 104), fill=(70, 58, 52))
    if fst != 'sip':
        # arm holding the mug
        d.line([(256, 101), (252, 103), (251, 99)], fill=(96, 104, 76), width=5, joint="curve")
        d.line([(256, 101), (252, 103)], fill=(140, 140, 102), width=2, joint="curve")
        grog_mug(sc, 239, 88, w=10, h=11)
        E(247, 95, 254, 101, SKIN)
        E(248, 99, 253, 101, SKIN_S)
    # neck + head
    R(263, 93, 270, 99, (196, 146, 112))
    E(258, 79, 275, 96, (234, 184, 144))
    E(268, 82, 275, 93, (244, 202, 162))
    E(255, 85, 259, 91, SKIN_S)
    E(268, 86, 273, 92, SKIN_H)
    E(266, 90, 271, 92, SKIN_S)
    R(260, 83, 264, 83, (238, 234, 224))
    R(268, 83, 273, 83, (238, 234, 224))
    d.point((260, 90), fill=(224, 142, 122))
    d.point((273, 89), fill=(224, 142, 122))
    if fst == 'watch':
        R(262, 85, 264, 85, (40, 34, 40))
        R(269, 85, 271, 85, (40, 34, 40))
        R(263, 86, 264, 86, (40, 34, 40))
        R(270, 86, 271, 86, (40, 34, 40))
    elif fst == 'sip':
        R(261, 86, 264, 86, CLOSED)
        R(268, 86, 271, 86, CLOSED)
        d.point((260, 85), fill=CLOSED)
        d.point((272, 85), fill=CLOSED)
    else:  # aww
        for (px, py) in [(261, 86), (262, 85), (263, 85), (264, 86), (268, 86), (269, 85), (270, 85), (271, 86)]:
            d.point((px, py), fill=(70, 50, 48))
    # white beard + moustache
    P([(258, 89), (261, 87), (267, 92), (272, 87), (275, 89), (278, 96), (274, 102), (270, 99),
       (266, 103), (262, 100), (257, 97), (254, 93)], (238, 232, 222))
    P([(262, 92), (266, 94), (270, 96), (274, 94), (278, 96), (274, 102), (270, 99), (266, 103),
       (262, 100), (260, 96)], (200, 194, 190))
    P([(262, 89), (266, 90), (270, 89), (274, 90), (272, 93), (268, 92), (266, 94), (263, 92), (260, 91)],
      (252, 248, 240))
    LN([(260, 95), (263, 99)], (184, 178, 176))
    LN([(272, 95), (271, 99)], (184, 178, 176))
    if fst != 'aww':
        d.point((269, 92), fill=(214, 136, 116))                                          # mouth
    else:
        R(265, 95, 271, 96, (112, 56, 58))
        R(266, 94, 270, 95, (244, 238, 228))
        d.point((264, 94), fill=(112, 56, 58))
        d.point((272, 94), fill=(112, 56, 58))
    # brown tweed cap
    E(255, 73, 277, 84, (100, 82, 62))
    E(262, 71, 277, 80, (146, 120, 86))
    R(257, 81, 276, 82, (68, 56, 46))
    P([(252, 82), (271, 81), (278, 83), (258, 86), (251, 85)], (80, 66, 52))
    LN([(253, 82), (271, 81)], (132, 108, 78))
    if fst == 'sip':
        # mug at the mouth (in front of the beard)
        d.line([(255, 102), (258, 98), (266, 96)], fill=(96, 104, 76), width=5, joint="curve")
        d.line([(255, 102), (258, 98)], fill=(140, 140, 102), width=2, joint="curve")
        grog_mug(sc, 262, 89, w=10, h=11, steam=False)
        E(270, 94, 277, 101, SKIN)
        E(271, 99, 276, 101, SKIN_S)


def rose_bush(sc, wilted=False):
    """The rose bush right behind Oskar - the hiding place for the grog."""
    d = sc.d
    rng = random.Random(23)
    if not wilted:
        blob_cols = [(48, 86, 58), (70, 108, 66), (38, 72, 56), (90, 126, 74)]
        leaf_cols = [(80, 120, 70), (58, 94, 62), (104, 136, 80), (44, 78, 56)]
        rose_cols = [(214, 70, 86), (240, 130, 140), (246, 180, 174), (190, 50, 72)]
    else:
        blob_cols = [(98, 86, 58), (122, 98, 62), (74, 66, 54), (140, 108, 68)]
        leaf_cols = [(110, 94, 62), (84, 76, 56), (134, 102, 66), (66, 60, 52)]
        rose_cols = [(116, 62, 70), (96, 52, 64), (132, 74, 76), (78, 46, 58)]
    blobs = [(64, 130, 15), (76, 120, 12), (54, 120, 11), (80, 134, 11), (60, 140, 11), (72, 141, 9),
             (50, 131, 9), (86, 126, 8), (68, 114, 9)]
    for i, (bx, by, br) in enumerate(blobs):
        ry = br * (0.70 if not wilted else 0.82)
        dy = 0 if not wilted else (i % 3)
        d.ellipse([bx - br, by - ry + dy, bx + br, by + ry + dy], fill=blob_cols[i % len(blob_cols)])
        d.ellipse([bx - br + 3, by - ry + dy, bx + br - 5, by + dy - 1], fill=blob_cols[(i + 1) % len(blob_cols)])
    for _ in range(70):
        px = rng.randint(42, 92)
        py = rng.randint(110, 146)
        d.point((px, py), fill=rng.choice(leaf_cols))
    for _ in range(30):
        px = rng.randint(46, 90)
        py = rng.randint(112, 144)
        c = rng.choice(rose_cols)
        d.ellipse([px - 1.7, py - 1.7, px + 1.7, py + 1.7], fill=c)
        d.point((px, py), fill=shade(c, 1.25 if not wilted else 1.1))
    # tall stems reaching up
    for (sx, sy, tx, ty) in [(56, 122, 46, 108), (66, 116, 60, 104), (74, 118, 82, 107), (50, 126, 40, 118)]:
        if not wilted:
            d.line([(sx, sy), (tx, ty)], fill=(56, 94, 60))
            d.ellipse([tx - 2.5, ty - 2.5, tx + 2.5, ty + 2.5], fill=rng.choice(rose_cols))
        else:
            d.line([(sx, sy), (tx, ty + 6)], fill=(96, 84, 58))
            d.ellipse([tx - 2, ty + 4, tx + 2, ty + 8], fill=(104, 58, 66))
    if wilted:
        # green grog puddle + sizzling splatter at the foot of the bush
        d.ellipse([50, 139, 88, 146], fill=(60, 110, 62))
        d.ellipse([52, 139, 86, 145], fill=(118, 198, 82))
        d.ellipse([57, 139, 80, 143], fill=(172, 238, 112))
        d.ellipse([62, 140, 72, 142], fill=(226, 252, 164))
        for (px, py, c) in [(46, 138, (150, 226, 96)), (92, 141, (150, 226, 96)), (40, 143, (110, 188, 80)),
                            (95, 137, (110, 188, 80)), (70, 136, (196, 244, 130))]:
            d.point((px, py), fill=c)
        # the mug lying on its side in the bush, dripping
        d.rounded_rectangle([64, 125, 74, 136], radius=2, fill=PEWTER_D)
        d.rounded_rectangle([65, 125, 73, 135], radius=2, fill=PEWTER)
        d.line([(71, 127), (71, 133)], fill=PEWTER_H)
        d.ellipse([65, 122, 73, 127], fill=GROG_M)
        d.ellipse([67, 123, 72, 125], fill=GROG_H)
        d.point((69, 128), fill=GROG_M)
        d.point((69, 131), fill=GROG_M)
        d.point((68, 135), fill=GROG_M)
        d.arc([73, 126, 80, 134], 270, 90, fill=PEWTER_D)
        # a few lazy bubbles above the puddle
        for (px, py) in [(62, 137), (76, 135), (84, 139)]:
            d.point((px, py), fill=(214, 250, 152))


def build(mug=True, apple=False, wilted=False, with_oskar=True, family=None, ved=True):
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    yf = ys.astype(np.float32)
    xf = xs.astype(np.float32)

    # ------------------------------------------------------------------ sky
    vgrad(sc, 0, 69, [(0.0, (66, 90, 150)), (0.24, (108, 104, 162)), (0.48, (168, 122, 162)),
                      (0.70, (224, 150, 140)), (0.87, (250, 190, 126)), (1.0, (255, 222, 152))],
          step=16, noise=16)
    sun_glow(sc, 284, 60, 0.8)
    # sun disc low on the right, above the lake
    for (r_, c_) in [(10, (254, 210, 142)), (8, (255, 228, 170)), (6, (255, 242, 204)), (4, (255, 250, 226))]:
        d.ellipse([284 - r_, 60 - r_, 284 + r_, 60 + r_], fill=c_)

    s4.sunset_cloud(sc, 70, 20, 92, 13, (118, 106, 148), (248, 186, 138), seed=31)
    s4.sunset_cloud(sc, 196, 12, 70, 11, (112, 102, 146), (246, 180, 136), seed=33)
    s4.sunset_cloud(sc, 34, 42, 54, 8, (184, 134, 150), (252, 200, 144), seed=35)
    s4.sunset_cloud(sc, 158, 34, 50, 7, (178, 132, 150), (253, 204, 148), seed=37)
    s4.sunset_cloud(sc, 244, 40, 56, 7, (166, 128, 148), (252, 196, 142), seed=39)

    # ------------------------------------------------------------ far horizon (fields left)
    vgrad(sc, 66, 100, [(0.0, (252, 212, 154)), (0.24, (214, 180, 118)), (0.5, (156, 154, 92)),
                        (0.78, (116, 130, 80)), (1.0, (90, 110, 72))], step=16, noise=14)
    # far tree belt behind the lake
    rr = random.Random(11)
    x = 186
    while x < 322:
        h = rr.uniform(6, 12)
        s2.far_pine(sc, x, 65 + rr.uniform(-1, 1), h, (54, 70, 76), (74, 90, 84), (126, 116, 88),
                    seed=rr.randrange(999), spread=1.25)
        x += rr.uniform(4, 8)
    d.line([(0, 68), (100, 70), (186, 69)], fill=(250, 206, 146))
    d.line([(0, 74), (90, 77), (186, 75)], fill=(206, 174, 114))
    d.line([(0, 82), (86, 85), (186, 84)], fill=(132, 142, 84))

    # ====================================================== TRÄSKET (seen from behind the house)
    lake = sc.mask(lambda dd: dd.polygon([(186, 68), (200, 64), (232, 61), (270, 60), (304, 61), (320, 62),
                                          (320, 87), (302, 90), (264, 91), (226, 89), (202, 84), (188, 78)], fill=255))
    a = sc.arr()
    stops_w = [(60, (255, 220, 160)), (66, (250, 198, 146)), (72, (206, 148, 138)), (80, (128, 112, 142)),
               (92, (78, 86, 124))]
    wy = np.interp(yf[:, 0], [q[0] for q in stops_w], [q[1][0] for q in stops_w])
    wg = np.interp(yf[:, 0], [q[0] for q in stops_w], [q[1][1] for q in stops_w])
    wb = np.interp(yf[:, 0], [q[0] for q in stops_w], [q[1][2] for q in stops_w])
    water = np.zeros((H, W, 3), dtype=np.float32)
    water[..., 0] = wy[:, None]
    water[..., 1] = wg[:, None]
    water[..., 2] = wb[:, None]
    water += (BAYER[..., None] - 0.5) * 14
    water = np.round(water / 14) * 14
    a[lake] = np.clip(water[lake], 0, 255)
    sc.put(a)
    # sun path + ripples on the träsk
    glit = sc.mask(lambda dd: dd.polygon([(268, 62), (300, 62), (312, 88), (258, 88)], fill=255)) & lake
    dash_texture(sc, glit, [(255, 242, 198), (254, 216, 150), (250, 176, 136), (255, 250, 224)], 110, seed=17,
                 lmin=2, lmax=9, weights=[4, 4, 2, 1])
    dash_texture(sc, lake, [(250, 190, 144), (224, 150, 134), (120, 108, 140), (70, 78, 116)], 150, seed=19,
                 lmin=2, lmax=10, weights=[2, 2, 3, 3])
    # the islet with the tall pine (the German's tree, far out in the marsh)
    ix_, iy_ = 252, 80
    d.ellipse([ix_ - 14, iy_ - 3, ix_ + 13, iy_ + 3], fill=(70, 96, 64))
    d.ellipse([ix_ - 12, iy_ - 3, ix_ + 10, iy_ + 1], fill=(116, 128, 76))
    d.line([(ix_ - 12, iy_ + 3), (ix_ + 12, iy_ + 3)], fill=(48, 74, 74))
    # reflection of the islet and tree
    refl = sc.mask(lambda dd: dd.polygon([(ix_ - 11, iy_ + 4), (ix_ + 11, iy_ + 4), (ix_ + 8, iy_ + 12), (ix_ - 6, iy_ + 12)], fill=255)) & lake
    a = sc.arr()
    wob_ = ((xs + (np.sin(ys * 0.9) * 1.2).astype(int)) % 5) < 3
    a[refl & wob_] = (60, 74, 92)
    a[refl & ~wob_ & (((xs + ys) % 3) == 0)] = (140, 116, 128)
    sc.put(a)
    # the windswept pine
    d.line([(ix_ + 2, iy_ - 1), (ix_ + 1, iy_ - 16), (ix_ - 1, iy_ - 30), (ix_ + 1, iy_ - 36)], fill=(62, 44, 44), width=2)
    d.line([(ix_ + 1, iy_ - 2), (ix_, iy_ - 16)], fill=(110, 74, 52), width=1)
    pads = [(ix_ - 2, iy_ - 12, 12, 4), (ix_ + 6, iy_ - 17, 11, 4), (ix_ - 6, iy_ - 20, 12, 4),
            (ix_ + 3, iy_ - 25, 13, 5), (ix_ - 5, iy_ - 30, 11, 4), (ix_ + 1, iy_ - 35, 12, 5),
            (ix_ - 8, iy_ - 35, 8, 3)]
    for (px_, py_, rx_, ry_) in pads:
        d.ellipse([px_ - rx_, py_ - ry_, px_ + rx_, py_ + ry_], fill=(38, 64, 52))
        d.ellipse([px_ - rx_ + 2, py_ - ry_, px_ + rx_ - 4, py_ - 1], fill=(58, 88, 60))
        d.ellipse([px_ - rx_ + 3, py_ - ry_, px_ - rx_ + 8, py_ - 1], fill=(98, 120, 70))
    # Hans waving from the top (a tiny white cloth)
    d.point((ix_ + 7, iy_ - 36), fill=(250, 246, 234))
    d.point((ix_ + 8, iy_ - 37), fill=(250, 246, 234))
    d.point((ix_ + 7, iy_ - 37), fill=(238, 190, 148))
    # reeds along the near shore
    rngr = random.Random(61)
    for _ in range(46):
        rx_ = rngr.randint(190, 318)
        ry_top = int(np.interp(rx_, [186, 202, 226, 264, 302, 320], [78, 84, 89, 91, 90, 87]))
        ry_ = ry_top + rngr.randint(-2, 2)
        hh_ = rngr.randint(3, 7)
        d.line([(rx_, ry_), (rx_ + rngr.choice([-1, 0, 1]), ry_ - hh_)],
               fill=rngr.choice([(64, 96, 62), (90, 118, 70), (132, 130, 80), (48, 82, 62)]))

    # ====================================================== the BACK of the house
    hx0, hx1, hy0, hy1 = 38, 172, 58, 100
    d.rectangle([hx0, hy0, hx1, hy1], fill=(212, 202, 186))
    a = sc.arr()
    wallm = (xs >= hx0) & (xs <= hx1) & (ys >= hy0) & (ys <= hy1)
    nrng = np.random.default_rng(41)
    a[wallm & (nrng.random((H, W)) < 0.10)] = (198, 188, 172)
    a[wallm & (nrng.random((H, W)) < 0.06)] = (228, 218, 200)
    a[wallm & (ys < hy0 + 9)] = (170, 160, 148)
    a[wallm & (xs > hx1 - 26)] = (240, 222, 192)
    a[wallm & (ys > hy1 - 7)] = (180, 168, 154)
    a[wallm & ((ys % 5) == 0)] = (186, 176, 160)
    a[wallm & ((ys % 5) == 1)] = (224, 214, 198)
    sc.put(a)
    for (sx_, L_) in [(60, 5), (84, 8), (100, 4), (128, 6), (150, 5)]:
        d.line([(sx_, hy0 + 9), (sx_, hy0 + 9 + L_)], fill=(186, 174, 158))
    # red tiled roof
    s3.tiled_roof(sc, [(24, 64), (50, 32), (160, 32), (186, 64)], seed=12, top_y=32,
                  base=(168, 86, 62), hi=(214, 122, 82), dark=(118, 54, 46), moss=(150, 116, 76))
    d.line([(50, 31), (160, 31)], fill=(226, 142, 94), width=1)
    d.line([(49, 32), (161, 32)], fill=(96, 44, 40), width=1)
    d.line([(24, 64), (186, 64)], fill=(58, 40, 42), width=1)
    d.line([(26, 65), (185, 65)], fill=(74, 58, 56), width=1)
    d.line([(27, 66), (184, 66)], fill=(238, 226, 206), width=2)
    d.line([(27, 68), (184, 68)], fill=(128, 116, 108), width=1)
    d.line([(27, 69), (184, 69)], fill=(196, 182, 166), width=1)
    # chimney + smoke drifting right
    d.rectangle([112, 22, 124, 40], fill=(142, 82, 64))
    d.rectangle([112, 22, 114, 40], fill=(176, 110, 84))
    d.rectangle([119, 22, 120, 40], fill=(112, 64, 54))
    d.rectangle([110, 20, 126, 23], fill=(92, 72, 68))
    d.rectangle([110, 20, 126, 21], fill=(150, 124, 106))
    sm = sc.mask(lambda dd: (dd.ellipse([116, 12, 130, 24], fill=255), dd.ellipse([126, 6, 142, 18], fill=255),
                             dd.ellipse([138, 2, 156, 14], fill=255)))
    sc.fill(sm, (240, 222, 204), alpha=0.5, seed=3)
    # back door (the way back round to the front)
    dx0, dx1, dy0, dy1 = 58, 72, 78, 98
    d.rectangle([dx0 - 2, dy0 - 2, dx1 + 2, dy1], fill=(236, 226, 206))
    d.rectangle([dx0 - 2, dy0 - 2, dx1 + 2, dy1], outline=(96, 84, 82))
    d.rectangle([dx0, dy0, dx1, dy1], fill=(132, 70, 54))
    for lx_ in range(dx0, dx1 + 1, 5):
        d.line([(lx_, dy0), (lx_, dy1)], fill=(96, 48, 42))
        d.line([(lx_ + 1, dy0), (lx_ + 1, dy1)], fill=(158, 92, 70))
    d.rectangle([dx0 + 2, dy0 + 3, dx0 + 5, dy0 + 8], fill=(246, 200, 112))
    d.rectangle([dx0 + 8, dy0 + 3, dx0 + 11, dy0 + 8], fill=(246, 200, 112))
    d.point((dx1 - 3, dy0 + 12), fill=(238, 206, 116))
    d.rectangle([dx0 - 4, dy1, dx1 + 4, dy1 + 3], fill=(192, 180, 162))
    d.line([(dx0 - 4, dy1 + 3), (dx1 + 4, dy1 + 3)], fill=(106, 96, 90))
    # small warm window
    wx_, wy_, ww_, wh_ = 96, 76, 15, 12
    d.rectangle([wx_ - 2, wy_ - 2, wx_ + ww_ + 2, wy_ + wh_ + 2], fill=(70, 58, 58))
    d.rectangle([wx_ - 1, wy_ - 1, wx_ + ww_ + 1, wy_ + wh_ + 1], fill=(236, 226, 206))
    d.rectangle([wx_, wy_, wx_ + ww_, wy_ + wh_], fill=(246, 196, 104))
    d.rectangle([wx_ + 1, wy_ + 1, wx_ + ww_ - 1, wy_ + wh_ - 1], fill=(252, 214, 126))
    d.rectangle([wx_ + 2, wy_ + wh_ - 4, wx_ + ww_ - 2, wy_ + wh_ - 1], fill=(255, 236, 168))
    d.line([(wx_ + ww_ // 2, wy_), (wx_ + ww_ // 2, wy_ + wh_)], fill=(236, 226, 206), width=2)
    d.line([(wx_, wy_ + wh_ // 2), (wx_ + ww_, wy_ + wh_ // 2)], fill=(236, 226, 206), width=1)
    d.rectangle([wx_ - 3, wy_ + wh_ + 3, wx_ + ww_ + 3, wy_ + wh_ + 4], fill=(172, 138, 94))
    d.line([(wx_ - 2, wy_ + wh_ + 5), (wx_ + ww_ + 2, wy_ + wh_ + 5)], fill=(108, 96, 92))
    gm = sc.mask(lambda dd: dd.ellipse([wx_ - 6, wy_ - 5, wx_ + ww_ + 6, wy_ + wh_ + 6], fill=255))
    gm &= wallm & ~((xs >= wx_ - 2) & (xs <= wx_ + ww_ + 2) & (ys >= wy_ - 2) & (ys <= wy_ + wh_ + 2))
    sc.fill(gm, (252, 208, 130), alpha=0.28, seed=wx_)
    # firewood stacked against the wall (right part)
    if ved:
        rngw = random.Random(73)
        for row_, yy_ in enumerate((93, 88, 83, 78)):
            x_ = 126 + (row_ % 2) * 2
            while x_ < 158:
                r_ = rngw.choice([2, 3, 3])
                c_ = rngw.choice([(150, 104, 68), (166, 118, 78), (132, 90, 62), (176, 132, 86)])
                d.ellipse([x_ - r_, yy_ - r_, x_ + r_, yy_ + r_], fill=(70, 48, 40))
                d.ellipse([x_ - r_ + 1, yy_ - r_ + 1, x_ + r_ - 1, yy_ + r_ - 1], fill=c_)
                d.point((x_, yy_), fill=(206, 164, 112))
                x_ += r_ * 2 + 1
        d.line([(124, 79), (124, 96)], fill=(84, 66, 56))
        d.line([(159, 79), (159, 96)], fill=(84, 66, 56))
    else:
        # empty firewood spot: bare wall, a couple of bark specks and an axe block
        rngw = random.Random(73)
        for (px_, py_) in [(128, 95), (136, 97), (146, 96), (154, 95), (132, 90), (150, 89), (140, 93),
                           (157, 91), (126, 87), (143, 86)]:
            d.point((px_, py_), fill=(120, 104, 90))
            d.point((px_ + 1, py_), fill=(150, 132, 112))
        # a small chopping block with the axe left behind
        d.ellipse([146, 95, 160, 101], fill=(64, 46, 40))
        d.ellipse([146, 94, 160, 99], fill=(150, 112, 74))
        d.ellipse([148, 95, 158, 98], fill=(178, 138, 92))
        d.line([(150, 94), (155, 86)], fill=(150, 112, 74), width=2)
        d.line([(155, 86), (158, 88)], fill=(170, 170, 178), width=2)
        d.point((154, 87), fill=(214, 214, 222))
    # rain barrel at the left corner
    s3.soft_shadow(sc, 50, 95, 11, 3, alpha=0.4, seed=9)
    d.rectangle([40, 82, 54, 96], fill=(92, 66, 48))
    d.rectangle([42, 82, 52, 96], fill=(124, 90, 62))
    d.rectangle([45, 82, 48, 96], fill=(150, 112, 76))
    d.rectangle([40, 85, 54, 86], fill=(64, 60, 64))
    d.rectangle([40, 91, 54, 92], fill=(64, 60, 64))
    d.ellipse([40, 79, 54, 85], fill=(70, 52, 44))
    d.ellipse([41, 79, 53, 83], fill=(96, 122, 134))
    d.point((45, 80), fill=(170, 196, 204))
    # stone foundation
    r = random.Random(7)
    d.rectangle([36, 96, 174, 102], fill=(112, 102, 96))
    x = 37
    while x < 173:
        w = r.randint(6, 11)
        h = r.randint(4, 6)
        c = r.choice([(162, 152, 138), (180, 168, 152), (140, 132, 124), (194, 180, 160), (150, 138, 128)])
        d.rounded_rectangle([x, 97 + r.randint(0, 1), min(173, x + w), 97 + h], radius=2, fill=c)
        d.line([(x + 1, 97), (min(172, x + w - 2), 97)], fill=shade(c, 1.13), width=1)
        d.line([(x, 98 + h), (min(173, x + w), 98 + h)], fill=shade(c, 0.72), width=1)
        x += w + 1
    # a little ivy/weed at the corners (nothing garden-like)
    for (cx_, cy_, cr_) in [(40, 90, 5), (38, 84, 4), (162, 92, 4), (170, 88, 4)]:
        d.ellipse([cx_ - cr_, cy_ - cr_ * 0.75, cx_ + cr_, cy_ + cr_ * 0.75], fill=shade((58, 92, 62), 0.9))
    # flagpole on the LEFT side of the house (seen from the back: the other side)
    fx, fbot, ftop = 22, 108, 18
    d.line([(fx, fbot), (fx, ftop)], fill=(214, 204, 192), width=2)
    d.line([(fx - 1, fbot), (fx - 1, ftop)], fill=(250, 242, 228), width=1)
    d.line([(fx + 1, fbot), (fx + 1, ftop - 2)], fill=(132, 122, 122), width=1)
    d.ellipse([fx - 2, ftop - 4, fx + 2, ftop], fill=(244, 200, 92))
    d.ellipse([fx - 1, ftop - 4, fx, ftop - 2], fill=(255, 238, 166))
    gotland_flag(sc, fx, ftop)
    # juniper bush at the far left
    for (bx_, by_, br_, c_) in [(-2, 94, 9, (48, 80, 56)), (8, 98, 7, (60, 92, 62)), (2, 101, 8, (40, 70, 56))]:
        d.ellipse([bx_ - br_, by_ - br_ * 0.8, bx_ + br_, by_ + br_ * 0.8], fill=c_)

    # --------------------------------------------------------- pasture + shadows
    yb = 92 + (1.4 * np.sin(xs * 0.06 + 0.6) + 0.8 * np.sin(xs * 0.13))
    gr = (ys >= yb) & (ys <= SH - 1)
    a = sc.arr()
    t = np.clip((ys - 92) / 54.0, 0, 1)
    noise = (BAYER - 0.5) * 0.42
    a[gr] = GRASS_M
    a[gr & (t * 0.9 + noise < 0.26)] = GRASS_L
    a[gr & ((t * 1.2 - noise) > 0.66)] = GRASS_D
    a[gr & ((t * 1.1 - noise) > 1.02)] = GRASS_DD
    # warm evening rim at the top of the grass
    rim = gr & (ys < yb + 1)
    a[rim] = (176, 172, 96)
    sc.put(a)

    # distant sheep behind the fence (warm lit)
    sheep(sc, 300, 97, s=0.62, face="left", pose="graze", seed=13, wool=(240, 220, 184))
    s3.soft_shadow(sc, 314, 99, 10, 2, color=(40, 44, 62), alpha=0.35, seed=6)
    sheep(sc, 314, 99, s=0.58, face="left", pose="look", seed=14, wool=(236, 220, 190))

    # fence behind the table
    s2.fence(sc, 196, 101, 330, 96, posts=6, h=14, seed=8)

    # grass tufts + flowers (drawn before the shadows/objects)
    tufts(sc, gr & (ys < 108), 70, [GRASS_L, GRASS_D, (136, 146, 82), (176, 168, 96)], seed=31, hmin=2, hmax=4)
    tufts(sc, gr & (ys >= 106) & (ys < 130), 120, [GRASS_L, GRASS_D, (100, 122, 72), (152, 150, 86)],
          seed=32, hmin=2, hmax=5)
    tufts(sc, gr & (ys >= 126), 130, [GRASS_D, (100, 122, 72), GRASS_L, (68, 94, 66), GRASS_DD],
          seed=33, hmin=2, hmax=7)
    fr = random.Random(41)
    for _ in range(52):
        px, py = fr.randint(2, 318), fr.randint(98, 144)
        if fr.random() < 0.55:
            d.point((px, py), fill=(250, 204, 84))
            d.point((px + 1, py), fill=(226, 170, 60))
        else:
            d.point((px, py), fill=(250, 242, 224))
            d.point((px, py + 1), fill=(236, 194, 84))
    # a dirt path at the bottom-left (exit back to the hagen)
    path = sc.mask(lambda dd: dd.polygon([(0, 131), (24, 135), (44, 146), (0, 146)], fill=255))
    sc.fill(path, (170, 138, 106))
    a = sc.arr()
    prng = np.random.default_rng(5)
    a[path & (prng.random((H, W)) < 0.3)] = (146, 116, 96)
    a[path & (prng.random((H, W)) < 0.16)] = (200, 170, 132)
    sc.put(a)

    # long evening shadows falling to the left (sun is on the right)
    s3.soft_shadow(sc, 206, 137, 102, 7, color=(34, 38, 62), alpha=0.40, seed=2)
    sh = sc.mask(lambda dd: dd.polygon([(130, 112), (300, 110), (290, 140), (96, 146), (74, 136)], fill=255))
    sc.fill(sh, (34, 38, 62), alpha=0.26, seed=6)

    # ------------------------------------------------------------------ diners
    diners(sc, family)

    # -------------------------------------------------------------- long table
    # legs first (behind the cloth flap)
    for lx in (130, 207, 286):
        d.rectangle([lx, 110, lx + 8, 137], fill=(88, 54, 44))
        d.rectangle([lx + 5, 110, lx + 8, 137], fill=(168, 114, 74))
        d.line([(lx, 137), (lx + 8, 137)], fill=(64, 44, 44))
    # wooden table top
    d.rectangle([122, 104, 300, 112], fill=(96, 58, 46))
    d.rectangle([122, 104, 300, 110], fill=(164, 104, 64))
    d.line([(122, 104), (300, 104)], fill=(226, 162, 96))
    d.line([(124, 106), (298, 106)], fill=(190, 126, 78))
    d.line([(122, 111), (300, 111)], fill=(92, 56, 46))
    # cream tablecloth with red woven stripes
    cloth = [(134, 103), (292, 103), (292, 112), (294, 122), (284, 120), (274, 122), (264, 120), (254, 122),
             (244, 120), (234, 122), (224, 120), (214, 122), (204, 120), (194, 122), (184, 120), (174, 122),
             (164, 120), (154, 122), (144, 120), (134, 122), (134, 112)]
    cm = sc.mask(lambda dd: dd.polygon(cloth, fill=255))
    a = sc.arr()
    a[cm] = (242, 228, 200)
    a[cm & (ys >= 111)] = (220, 202, 176)
    a[cm & (ys >= 118)] = (204, 184, 160)
    sc.put(a)
    RED = (178, 62, 50)
    RED_D = (132, 44, 42)
    # top stripes (receding)
    for sx_ in range(142, 292, 24):
        d.line([(sx_, 103), (sx_, 112)], fill=RED, width=2)
        d.line([(sx_ + 2, 103), (sx_ + 2, 112)], fill=(214, 190, 164), width=1)
    # stripes running over the hanging flap
    for sx_ in range(142, 292, 24):
        yy_end = 120 if (sx_ - 134) % 48 == 8 else 118
        d.line([(sx_, 112), (sx_, 119)], fill=RED, width=2)
        if 0:
            pass
    for sx_ in range(154, 292, 24):
        d.line([(sx_, 112), (sx_, 117)], fill=RED_D, width=1)
    # hem stripe
    for hx_ in range(136, 292, 2):
        yy_ = 120 if ((hx_ - 134) // 10) % 2 == 0 else 121
        if (hx_ // 24) % 2 == 0:
            d.line([(hx_, yy_ - 1), (hx_ + 1, yy_ - 1)], fill=RED)
            d.line([(hx_, yy_), (hx_ + 1, yy_)], fill=RED_D)
    # fold shadows on the flap
    for fx_ in (150, 176, 200, 228, 252, 278):
        d.line([(fx_, 113), (fx_, 119)], fill=(196, 178, 154))

    # -------------------------------------------------------- things on the table
    # jug of grog, extra mugs, candle, bread
    jug_of_grog(sc, 281, 104)
    grog_mug(sc, 204, 92, w=10, h=11)
    # candle in a brass holder
    cg = sc.mask(lambda dd: dd.ellipse([222, 82, 242, 100], fill=255))
    sc.fill(cg, (254, 196, 110), alpha=0.25, seed=9)
    d.rectangle([230, 96, 234, 104], fill=(150, 112, 60))
    d.rectangle([232, 96, 234, 104], fill=(206, 164, 92))
    d.ellipse([226, 94, 238, 99], fill=(170, 126, 64))
    d.ellipse([227, 94, 237, 97], fill=(224, 180, 100))
    d.rectangle([230, 88, 233, 97], fill=(246, 236, 208))
    d.line([(232, 88), (232, 96)], fill=(206, 194, 170))
    d.ellipse([229, 83, 234, 89], fill=(250, 176, 86))
    d.ellipse([230, 84, 233, 88], fill=(255, 214, 120))
    d.point((231, 86), fill=(255, 248, 214))
    d.point((231, 81), fill=(255, 232, 160))
    # plate with bread, between Pappa and Mamma
    d.ellipse([169, 100, 197, 106], fill=(70, 60, 70))
    d.ellipse([170, 99, 196, 104], fill=(228, 214, 190))
    d.ellipse([173, 100, 193, 103], fill=(206, 190, 166))
    d.ellipse([175, 95, 189, 102], fill=(196, 134, 76))
    d.ellipse([176, 94, 188, 99], fill=(224, 168, 98))
    d.line([(179, 96), (182, 98)], fill=(168, 112, 66))
    d.line([(184, 96), (186, 99)], fill=(168, 112, 66))

    # ------------------------------------------------------- foreground things
    # rose bush behind Oskar
    rose_bush(sc, wilted=wilted)

    # the lamb, eyeing the table (and the apple)
    s3.soft_shadow(sc, 150, 145, 17, 3, color=(34, 38, 60), alpha=0.42, seed=5)
    sheep(sc, 149, 145, s=0.86, face="left", pose="look", seed=21, wool=(250, 244, 228))
    if apple:
        # a red apple on the grass, half eaten
        d.ellipse([119, 141, 127, 145], fill=(118, 160, 84))
        d.ellipse([122, 139, 130, 146], fill=(190, 44, 46))
        d.ellipse([121, 139, 129, 145], fill=(222, 60, 54))
        d.ellipse([123, 140, 126, 143], fill=(248, 156, 128))
        d.line([(126, 139), (127, 137)], fill=(110, 72, 46))
        d.ellipse([127, 136, 131, 139], fill=(104, 150, 78))
        d.ellipse([129, 141, 133, 145], fill=(126, 94, 68))      # bitten notch (ground colour)

    # Oskar in the foreground, holding his mug of grog
    if with_oskar:
        osk_sh = sc.mask(lambda dd: dd.polygon([(88, 137), (100, 136), (96, 146), (52, 146), (60, 140)], fill=255))
        sc.fill(osk_sh, (32, 36, 60), alpha=0.42, seed=4)
        oskar_shadow(sc, 98, 145, w=26, color=(34, 36, 60), alpha=0.4)
        oskar(sc, 100, 145, pose="hold", face="right")
        if mug:
            grog_mug(sc, 106, 108, w=11, h=11)
            # Oskar's hand wraps around the mug's side
            d.ellipse([110, 113, 116, 119], fill=SKIN)
            d.ellipse([111, 116, 116, 119], fill=SKIN_S)
            d.point((113, 114), fill=SKIN_H)

    # foreground grass tufts, right corner
    extra = sc.mask(lambda dd: dd.rectangle([0, 138, 320, SH - 1], fill=255)) & gr
    tufts(sc, extra, 34, [GRASS_D, GRASS_M, (96, 120, 72)], seed=71, hmin=2, hmax=5)
    for i, (rx, ry, rh) in enumerate([(304, 147, 26), (314, 148, 32), (296, 148, 18), (320, 148, 24)]):
        for k in range(4):
            d.line([(rx + k * 2 - 3, ry), (rx + k * 3 - 4 + i, ry - rh * (0.6 + 0.1 * k))], fill=[(48, 78, 58), (70, 98, 64), (100, 118, 72), (132, 130, 80)][(k + i) % 4])

    # a couple of birds against the evening sky
    birds(sc, [(64, 14), (82, 9), (112, 20)], (58, 54, 84), size=2)

    draw_ui(sc, [("Titta på", True), ("groggen", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "05_grogprovet.png", out))
