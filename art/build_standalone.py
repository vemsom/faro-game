#!/usr/bin/env python3
"""Build a single self-contained HTML file of the game (all pictures embedded).

Output: dist/lambey-island.html - one file that runs offline in any browser
(desktop or mobile) and can be sent by mail or messenger.
"""
import base64
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, 'game')
DIST = os.path.join(ROOT, 'dist')
ASSET_DIRS = [('art/scenes/native', '*.png'), ('art/sprites', '*.png')]

os.makedirs(DIST, exist_ok=True)

# ---- collect all pictures as data URIs, keyed by their path relative to the project root
assets = {}
import glob
for rel, pat in ASSET_DIRS:
    for path in sorted(glob.glob(os.path.join(ROOT, rel, pat))):
        key = os.path.relpath(path, ROOT).replace(os.sep, '/')
        with open(path, 'rb') as f:
            data = base64.b64encode(f.read()).decode('ascii')
        assets[key] = 'data:image/png;base64,' + data

html = open(os.path.join(GAME, 'index.html'), encoding='utf-8').read()
js = open(os.path.join(GAME, 'game.js'), encoding='utf-8').read()

# game.js references pictures as ../art/... ; the embedded keys are art/...
old_tag = '<script src="game.js"></script>'
assert old_tag in html
assets_script = '<script>window.__ASSETS = ' + json.dumps(assets, separators=(',', ':')) + ';</script>\n'
inline = assets_script + '<script>\n' + js + '\n</script>'
html = html.replace(old_tag, inline)

out = os.path.join(DIST, 'lambey-island.html')
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print('wrote', out, '(%.2f MB, %d pictures embedded)' % (os.path.getsize(out) / 1048576.0, len(assets)))
