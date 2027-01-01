"""Build all eight Lambey Island scene mockups, a contact sheet and an HTML gallery."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import scene1_lake
import scene2_hagen
import scene3_kutens
import scene4_stranden
import scene5_grog
import scene6_broa
import scene7_lauters
import scene8_sylvis
from scumm import finish

OUT = os.path.join(HERE, "scenes")
NATIVE = os.path.join(OUT, "native")
os.makedirs(NATIVE, exist_ok=True)

SCENES = [
    ("01_tysken_i_tradet.png", "Träsket – tysken i tallen", scene1_lake.build,
     "Den lilla skogsjön med ön, tallen och tysken som vinkar. Oskar står på stranden."),
    ("02_hagen.png", "Hagen – framsidan av huset", scene2_hagen.build,
     "Fårö-kåken från framsidan med rött tegeltak, flocken med lamm – och tallskogen bakom huset."),
    ("03_kutens_bensin.png", "Kutens Bensin", scene3_kutens.build,
     "Den gamla macken med KUTENS BENSIN-skylten, KAFFE-kiosken, pumpar, rostbilar, en gammal trasig eka och skräp att leta i."),
    ("04_stranden.png", "Stranden – raukarna och båtbygget", scene4_stranden.build,
     "Kvällsljus vid Sudersandsviken: raukar, plankor, drivved, en båtplats – och den lagade ekan."),
    ("05_grogprovet.png", "Baksidan av huset – Grogprovet", scene5_grog.build,
     "Baksidan med långbordet: Håkan, Mannie och Mannen i hagen, flaggstången på andra sidan, vedtraven och träsket med tallen bakom."),
    ("06_broa.png", "Broa färjeläge – kiosken", scene6_broa.build,
     "Fåröfärjan vid kajen, bilkön, Broa Kiosken med glass och en fiskmås på kanten."),
    ("07_lauters.png", "Lauters fiskeläge – sjöboden", scene7_lauters.build,
     "Skärgårdsviken med Lauterhorns raukar, bryggan, salteriet, gistgårdet med nät och den låsta sjöboden."),
    ("08_sylvis.png", "Sylvis Döttrar – bageriet", scene8_sylvis.build,
     "Bageriet med systrarna i luckan, den vedeldade ugnen, uteserveringen under parasollet och lekplatsen."),
]

paths = []
for fname, title, build, note in SCENES:
    sc = build()
    path = finish(sc, fname, OUT, scale=4)
    native = sc.im.crop((0, 0, 320, 200))
    native.save(os.path.join(NATIVE, fname.replace(".png", "_320x200.png")))
    paths.append(path)
    print("wrote", path)

# Oskar-free backgrounds (the hero is a moving sprite in the web game)
BGS = [
    ("01_tysken_bg_0_320x200.png", scene1_lake.build, dict(with_oskar=False, with_rope=True)),
    ("01_tysken_bg_1_320x200.png", scene1_lake.build, dict(with_oskar=False, with_rope=False)),
    ("02_hagen_bg_0_320x200.png", scene2_hagen.build, dict(with_oskar=False, with_oars=True)),
    ("02_hagen_bg_1_320x200.png", scene2_hagen.build, dict(with_oskar=False, with_oars=False)),
    ("03_kutens_bg_0_320x200.png", scene3_kutens.build, dict(no_boat=False, with_oskar=False)),
    ("03_kutens_bg_1_320x200.png", scene3_kutens.build, dict(no_boat=True, with_oskar=False)),
    ("06_broa_bg_320x200.png", scene6_broa.build, dict(with_oskar=False)),
    ("07_lauters_bg_locked_320x200.png", scene7_lauters.build, dict(with_oskar=False, bod="locked")),
    ("07_lauters_bg_open_320x200.png", scene7_lauters.build, dict(with_oskar=False, bod="open")),
    ("07_lauters_bg_empty_320x200.png", scene7_lauters.build, dict(with_oskar=False, bod="empty")),
    ("08_sylvis_bg_320x200.png", scene8_sylvis.build, dict(with_oskar=False)),
]
# Grogkvällen: vedtrave kvar (v) x äpple kvar (a) x busken vissen (t)
for _v in (0, 1):
    for (_a, _t) in ((0, 0), (1, 0), (1, 1), (0, 1)):
        BGS.append((f"05_grog_bg_v{_v}_a{_a}_t{_t}_320x200.png", scene5_grog.build,
                    dict(mug=False, apple=bool(_a), wilted=bool(_t), with_oskar=False, ved=bool(_v))))
# Stranden: boat stage (none|broken|patched|done) x planks/driftwood still lying there
# (no gull and no fixed oar: both are handled by the game)
for _st in ("none", "broken", "patched", "done"):
    for _p in (0, 1):
        for _d in (0, 1):
            if _st == "patched" and _p:
                continue
            if _st == "done" and (_p or _d):
                continue
            BGS.append((f"04_stranden_bg_{_st}_p{_p}_d{_d}_320x200.png", scene4_stranden.build,
                        dict(boat=_st, planks=bool(_p), drift=bool(_d), with_oskar=False, with_gull=False)))
for fname, fn, kw in BGS:
    v = fn(**kw)
    vp = os.path.join(NATIVE, fname)
    v.im.crop((0, 0, 320, 200)).save(vp)
    print("wrote", vp)

# ---------------------------------------------------------------- contact sheet
PW, PH = 640, 400  # 2x scaled scenes
PAD = 28
CAP = 34
ROWS = (len(SCENES) + 1) // 2
SHEET_W = PAD * 3 + PW * 2
SHEET_H = PAD * 2 + (PH + CAP) * ROWS
sheet = Image.new("RGB", (SHEET_W, SHEET_H), (18, 16, 24))
ds = ImageDraw.Draw(sheet)
font = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 20)
font_s = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", 17)
for i, (fname, title, build, note) in enumerate(SCENES):
    im = Image.open(os.path.join(OUT, fname)).resize((PW, PH), Image.NEAREST)
    col, row = i % 2, i // 2
    x = PAD + col * (PW + PAD)
    y = PAD + row * (PH + CAP + PAD)
    ds.rectangle([x - 3, y - 3, x + PW + 2, y + PH + 2], fill=(70, 56, 66))
    sheet.paste(im, (x, y))
    ds.text((x + 2, y + PH + 8), f"{i + 1}. {title}", font=font, fill=(244, 196, 104))
# info card in the free slot
if len(SCENES) % 2:
    col, row = len(SCENES) % 2, len(SCENES) // 2
    x = PAD + col * (PW + PAD)
    y = PAD + row * (PH + CAP + PAD)
    ds.rectangle([x - 3, y - 3, x + PW + 2, y + PH + 2], fill=(70, 56, 66))
    ds.rectangle([x, y, x + PW - 1, y + PH - 1], fill=(30, 26, 36))
    ds.text((x + 34, y + 96), "Spelet är webbaserat!", font=font, fill=(255, 238, 168))
    for k, line in enumerate([
        "Öppna game/index.html i webbläsaren",
        "(eller kör:  python3 -m http.server i faro-game)",
        "",
        "8 scener, MI-verb (2x5, inkl. Gå till),",
        "ikonväska, Fårö-karta, Grogprovet, roddscen",
        "",
        "All grafik är ritad i Python/PIL:",
        "art/make_scenes.py + art/make_sprites.py",
    ]):
        ds.text((x + 34, y + 140 + k * 26), line, font=font_s, fill=(226, 208, 160) if line else (30, 26, 36))
sheet.save(os.path.join(OUT, "contact_sheet.png"))
print("wrote", os.path.join(OUT, "contact_sheet.png"))

# ---------------------------------------------------------------- HTML gallery
cards = []
for i, (fname, title, build, note) in enumerate(SCENES):
    cards.append(f'''    <figure>
      <img src="{fname}" alt="{title}">
      <figcaption><strong>{i + 1}. {title}</strong><br>{note}</figcaption>
    </figure>''')
html = f'''<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lambey Island – Jürgen's great escape (scenmockups)</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin: 0; background: #14121a; color: #e8e0d0; font-family: Georgia, 'Times New Roman', serif; }}
  header {{ padding: 28px 24px 8px; max-width: 1320px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 28px; color: #f4c468; letter-spacing: .5px; }}
  header p {{ margin: 0; color: #b9ae9c; max-width: 900px; line-height: 1.45; }}
  main {{ max-width: 1320px; margin: 0 auto; padding: 16px 24px 48px; display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
  figure {{ margin: 0; background: #1d1a26; border: 1px solid #3a3242; border-radius: 4px; overflow: hidden; }}
  figure img {{ display: block; width: 100%; height: auto; image-rendering: pixelated; }}
  figcaption {{ padding: 10px 14px 14px; font-size: 15px; line-height: 1.45; color: #cfc5b4; }}
  figcaption strong {{ color: #f4c468; }}
  @media (max-width: 900px) {{ main {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
  <header>
    <h1>Lambey Island – Jürgen's great escape</h1>
    <p>Åtta scenmockups till <em>Lambey Island – Jürgen's great escape</em> i SCUMM-anda (320&times;200, uppskalade 4&times; med skarp pixelgrafik): Oskar (13 år) på Fårö ska rädda en tysk som fastnat på en liten ö i träsket. Han måste klara familjens Grogprov i hagen, bygga en båt av den trasiga ekan, lura måsen på stranden, byta till sig en kanelbulle och en glass, låna nyckeln till sjöboden i Lauters och hitta en tysk ordbok – och så hitta vägen med kartan. Grafiken är ritad i Python/PIL och kan köras om med <code>python3 art/make_scenes.py</code>. <a href="../game/index.html" style="color:#f4c468">Öppna det spelbara spelet &rarr;</a></p>
  </header>
  <main>
{chr(10).join(cards)}
  </main>
</body>
</html>
'''
with open(os.path.join(OUT, "index.html"), "w") as f:
    f.write(html)
print("wrote", os.path.join(OUT, "index.html"))
