'use strict';
/* ============================================================================
   LAMBEY ISLAND – Jürgen's great escape
   Ett SCUMM-inspirerat peka-och-klicka-spel i ren HTML5-canvas + JS.
   320x200 pixlar, skalat med nearest neighbour.
   ========================================================================== */

/* ---------------------------------------------------------------- pixel font */
/* 5x8 cell (cap height rows 1..6, x-height rows 2..6, descender row 7), advance 6px */
const FONT = {
  ' ': '     ',
  'A': '/.XXX./X...X/XXXXX/X...X/X...X/X...X',
  'B': '/XXXX./X...X/XXXX./X...X/X...X/XXXX.',
  'C': '/.XXX./X...X/X..../X..../X...X/.XXX.',
  'D': '/XXXX./X...X/X...X/X...X/X...X/XXXX.',
  'E': '/XXXXX/X..../XXXX./X..../X..../XXXXX',
  'F': '/XXXXX/X..../XXXX./X..../X..../X....',
  'G': '/.XXX./X...X/X..../X.XXX/X...X/.XXX.',
  'H': '/X...X/X...X/XXXXX/X...X/X...X/X...X',
  'I': '/.XXX./..X../..X../..X../..X../.XXX.',
  'J': '/..XXX/...X./...X./...X./X..X./.XX..',
  'K': '/X...X/X..X./XXX../X..X./X...X/X...X',
  'L': '/X..../X..../X..../X..../X..../XXXXX',
  'M': '/X...X/XX.XX/X.X.X/X...X/X...X/X...X',
  'N': '/X...X/XX..X/X.X.X/X..XX/X...X/X...X',
  'O': '/.XXX./X...X/X...X/X...X/X...X/.XXX.',
  'P': '/XXXX./X...X/X...X/XXXX./X..../X....',
  'Q': '/.XXX./X...X/X...X/X.X.X/.XXX./....X',
  'R': '/XXXX./X...X/X...X/XXXX./X..X./X...X',
  'S': '/.XXXX/X..../.XXX./....X/X...X/.XXX.',
  'T': '/XXXXX/..X../..X../..X../..X../..X..',
  'U': '/X...X/X...X/X...X/X...X/X...X/.XXX.',
  'V': '/X...X/X...X/X...X/X...X/.X.X./..X..',
  'W': '/X...X/X...X/X...X/X.X.X/XX.XX/X...X',
  'X': '/X...X/.X.X./..X../..X../.X.X./X...X',
  'Y': '/X...X/X...X/.X.X./..X../..X../..X..',
  'Z': '/XXXXX/....X/...X./..X../.X.../XXXXX',
  'Å': '..X../.X.X./.XXX./X...X/XXXXX/X...X/X...X/X...X',
  'Ä': '.X.X.//.XXX./X...X/XXXXX/X...X/X...X/X...X',
  'Ö': '.X.X.//.XXX./X...X/X...X/X...X/X...X/.XXX.',
  'a': '//.XXX./....X/.XXXX/X...X/.XXXX',
  'b': '/X..../XXXX./X...X/X...X/X...X/XXXX.',
  'c': '//.XXX./X...X/X..../X...X/.XXX.',
  'd': '/....X/.XXXX/X...X/X...X/X...X/.XXXX',
  'e': '//.XXX./X...X/XXXXX/X..../.XXX.',
  'f': '/..XX./.X.../XXXX./.X.../.X.../.X...',
  'g': '//.XXXX/X...X/X...X/.XXXX/....X/.XXX.',
  'h': '/X..../XXXX./X...X/X...X/X...X/X...X',
  'i': '/..X../...../.XX../..X../..X../.XXX.',
  'j': '/...X./...../...X./...X./...X./X..X./.XX..',
  'k': '/X..../X..X./X.X../XX.../X.X../X..X.',
  'l': '/.XX../..X../..X../..X../..X../.XXX.',
  'm': '//XX.X./X.X.X/X.X.X/X.X.X/X.X.X',
  'n': '//XXXX./X...X/X...X/X...X/X...X',
  'o': '//.XXX./X...X/X...X/X...X/.XXX.',
  'p': '//XXXX./X...X/X...X/XXXX./X..../X....',
  'q': '//.XXXX/X...X/X...X/.XXXX/....X/....X',
  'r': '//X.XX./XX..X/X..../X..../X....',
  's': '//.XXXX/X..../.XXX./....X/XXXX.',
  't': '/.X.../XXXX./.X.../.X.../.X..X/..XX.',
  'u': '//X...X/X...X/X...X/X...X/.XXXX',
  'v': '//X...X/X...X/X...X/.X.X./..X..',
  'w': '//X...X/X...X/X.X.X/X.X.X/.X.X.',
  'x': '//X...X/.X.X./..X../.X.X./X...X',
  'y': '//X...X/X...X/X...X/.XXXX/....X/.XXX.',
  'z': '//XXXXX/...X./..X../.X.../XXXXX',
  'å': '..X../.X.X./.XXX./....X/.XXXX/X...X/.XXXX',
  'ä': '.X.X.//.XXX./....X/.XXXX/X...X/.XXXX',
  'ö': '.X.X.//.XXX./X...X/X...X/X...X/.XXX.',
  'ü': '.X.X.//X...X/X...X/X...X/X...X/.XXXX',
  'Ü': '.X.X./X...X/X...X/X...X/X...X/.XXX.',
  '0': '/.XXX./X...X/X..XX/X.X.X/XX..X/.XXX.',
  '1': '/..X../.XX../..X../..X../..X../.XXX.',
  '2': '/.XXX./X...X/....X/..XX./.X.../XXXXX',
  '3': '/XXXX./....X/.XXX./....X/X...X/.XXX.',
  '4': '/...X./..XX./.X.X./X..X./XXXXX/...X.',
  '5': '/XXXXX/X..../XXXX./....X/X...X/.XXX.',
  '6': '/.XXX./X..../XXXX./X...X/X...X/.XXX.',
  '7': '/XXXXX/....X/...X./..X../..X../..X..',
  '8': '/.XXX./X...X/.XXX./X...X/X...X/.XXX.',
  '9': '/.XXX./X...X/X...X/.XXXX/....X/.XXX.',
  '.': '//////..XX.',
  ',': '//////..XX./..X..',
  '!': '/..X../..X../..X../..X../...../..X..',
  '?': '/.XXX./X...X/...X../..X../...../..X..',
  "'": '..X../..X..',
  '"': '.X.X./.X.X.',
  '-': '///.XXX.',
  ':': '//..XX.//..XX.',
  ';': '//..XX.//..XX./..X..',
  '(': '/...X./..X../..X../..X../..X../...X.',
  ')': '/.X.../..X../..X../..X../..X../.X...',
  '/': '/....X/....X/...X./..X../.X.../X....',
  '&': '/.XX../X..X./.XX../X..X./X..X./.XX.X',
  '+': '//..X../XXXXX/..X..',
  '%': '/X...X/X..X./..X../.X.../X..../X...X',
  '=': '//XXXX./...../XXXX.',
  '*': '//X.X.X/.XXX./X.X.X',
  '<': '//...X./..X../.X.../..X../...X.',
  '>': '//.X.../..X../...X./..X../.X...',
  '↑': '/..X../.XXX./X.X.X/..X../..X../..X..',
  '→': '//..X../...X./XXXXX/...X./..X..',
  '←': '//..X../.X.../XXXXX/.X.../..X..',
  '↓': '/..X../..X../..X../X.X.X/.XXX./..X..',
  '♥': '//.X.X./XXXXX/XXXXX/.XXX./..X..',
  '♪': '/..XX./..X.X/..X../..X../.XXX./.XXX.',
};
const _glyphCache = {};
function glyph(ch) {
  if (_glyphCache[ch] !== undefined) return _glyphCache[ch];
  const src = FONT[ch] !== undefined ? FONT[ch] : FONT['?'];
  const rows = src.split('/');
  const cells = [];
  for (let r = 0; r < rows.length; r++) {
    for (let c = 0; c < rows[r].length; c++) if (rows[r][c] === 'X') cells.push([c, r]);
  }
  _glyphCache[ch] = cells;
  return cells;
}
function normText(text) {
  return String(text)
    .replace(/ß/g, 'ss')
    .replace(/…/g, '...')
    .replace(/[–—]/g, '-')
    .replace(/×/g, 'x')
    .replace(/·/g, '.')
    .replace(/Ê/g, 'E').replace(/ê/g, 'e');
}
function textWidth(text, scale = 1) { return Math.max(0, normText(text).length * 6 * scale - scale); }
function drawText(ctx, text, x, y, color, opts = {}) {
  const scale = opts.scale || 1;
  text = normText(text);
  x = Math.round(x); y = Math.round(y);
  if (opts.align === 'center') x -= Math.floor(textWidth(text, scale) / 2);
  else if (opts.align === 'right') x -= textWidth(text, scale);
  const passes = [];
  if (opts.outline) passes.push([1, 1, opts.outline]);
  if (opts.shadow) passes.push([1, 1, opts.shadow]);
  passes.push([0, 0, color]);
  for (const [ox, oy, col] of passes) {
    ctx.fillStyle = col;
    let cx = x;
    for (const ch of text) {
      const cells = glyph(ch);
      for (const [c, r] of cells) ctx.fillRect(cx + (c + ox) * scale, y + (r + oy) * scale, scale, scale);
      cx += 6 * scale;
    }
  }
}

/* ------------------------------------------------------------------- canvases */
const CV = document.getElementById('screen');
const ctx = CV.getContext('2d');
ctx.imageSmoothingEnabled = false;
const W = 320, H = 200, SH = 146;

/* --------------------------------------------------------------------- images */
const IMG_SRC = {
  // backgrounds without Oskar (he is a walking sprite now)
  tyskenBg_0: '../art/scenes/native/01_tysken_bg_0_320x200.png',
  tyskenBg_1: '../art/scenes/native/01_tysken_bg_1_320x200.png',
  hagenBg_0: '../art/scenes/native/02_hagen_bg_0_320x200.png',
  hagenBg_1: '../art/scenes/native/02_hagen_bg_1_320x200.png',
  kutensBg_0: '../art/scenes/native/03_kutens_bg_0_320x200.png',
  kutensBg_1: '../art/scenes/native/03_kutens_bg_1_320x200.png',
  gull_stand: '../art/sprites/gull_stand.png',
  gull_look: '../art/sprites/gull_look.png',
  gull_peck: '../art/sprites/gull_peck.png',
  gull_flyA: '../art/sprites/gull_flyA.png',
  gull_flyB: '../art/sprites/gull_flyB.png',
  broaBg: '../art/scenes/native/06_broa_bg_320x200.png',
  lautersBg_locked: '../art/scenes/native/07_lauters_bg_locked_320x200.png',
  lautersBg_open: '../art/scenes/native/07_lauters_bg_open_320x200.png',
  lautersBg_empty: '../art/scenes/native/07_lauters_bg_empty_320x200.png',
  sylvisBg: '../art/scenes/native/08_sylvis_bg_320x200.png',
  // illustrations with Oskar baked in (title + ending)
  title: '../art/scenes/native/05_grogprovet_320x200.png',
  victoryBg: '../art/scenes/native/04_stranden_bg_none_p0_d0_320x200.png',
  eka: '../art/sprites/eka_cut.png',
  mug: '../art/sprites/mug.png',
};
// Stranden: boat stage (none|broken|patched|done) x planks/driftwood still lying on the beach
for (const _st of ['none', 'broken', 'patched', 'done']) for (const _p of [0, 1]) for (const _d of [0, 1]) {
  if (_st === 'patched' && _p) continue;
  if (_st === 'done' && (_p || _d)) continue;
  IMG_SRC['strandenBg_' + _st + '_p' + _p + '_d' + _d] = '../art/scenes/native/04_stranden_bg_' + _st + '_p' + _p + '_d' + _d + '_320x200.png';
}
// Grogkvällen: vedtrave kvar (v) x äpple (a) x busken vissen (t)
for (const _v of [0, 1]) for (const _a of [0, 1]) for (const _t of [0, 1]) {
  IMG_SRC['grogBg_v' + _v + '_a' + _a + '_t' + _t] = '../art/scenes/native/05_grog_bg_v' + _v + '_a' + _a + '_t' + _t + '_320x200.png';
}
// item icons (16x16) for the MI2-style inventory + ground items
const ITEM_ICON = {
  'karta': 'karta', 'äpple': 'apple', 'grogäpple': 'grogapple', 'åror': 'aror', 'rep': 'rep',
  'trasig eka': 'eka', 'eka': 'eka', 'plankor': 'plankor', 'drivved': 'drivved', 'ved': 'ved',
  'kanelbulle': 'bulle', 'glass': 'glass', 'nyckel': 'nyckel', 'tysk ordbok': 'ordbok',
};
for (const _it in ITEM_ICON) IMG_SRC['item_' + ITEM_ICON[_it]] = '../art/sprites/item_' + ITEM_ICON[_it] + '.png';
for (const _pose of ['stand', 'walkA', 'walkB', 'think', 'point', 'hips', 'hold']) {
  for (const _d of ['R', 'L']) IMG_SRC['oskar_' + _pose + '_' + _d] = '../art/sprites/oskar_' + _pose + '_' + _d + '.png';
}
for (const _cid of ['hakan', 'mannie', 'mannen']) {
  for (const _st of ['sip', 'aww']) IMG_SRC['fam_' + _cid + '_' + _st] = '../art/sprites/fam_' + _cid + '_' + _st + '.png';
}
/* the single-file standalone build embeds every picture in window.__ASSETS */
function resolveAsset(p) {
  if (window.__ASSETS) {
    const key = String(p).replace(/^\.\.\//, '');
    if (window.__ASSETS[key]) return window.__ASSETS[key];
  }
  return p;
}
const IMG = {};
let loaded = 0;
const IMG_KEYS = Object.keys(IMG_SRC);
for (const k of IMG_KEYS) {
  const im = new Image();
  im.onload = () => { loaded++; };
  im.onerror = () => { loaded++; console.warn('kunde inte ladda', IMG_SRC[k]); };
  im.src = resolveAsset(IMG_SRC[k]);
  IMG[k] = im;
}

/* ---------------------------------------------------------------------- audio */
let audioCtx = null, muted = false;
function ensureAudio() {
  if (!audioCtx) {
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { audioCtx = null; }
  } else if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
}
function tone(freq, dur = 0.06, type = 'square', vol = 0.045, delay = 0) {
  if (!audioCtx || muted) return;
  try {
    const t0 = audioCtx.currentTime + delay;
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t0);
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(vol, t0 + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g).connect(audioCtx.destination);
    o.start(t0); o.stop(t0 + dur + 0.03);
  } catch (e) { /* ignore */ }
}
function sfx(kind) {
  if (muted) return;
  ensureAudio();
  switch (kind) {
    case 'click': tone(440, 0.035, 'square', 0.03); break;
    case 'verb': tone(620, 0.045, 'square', 0.035); break;
    case 'hover': tone(880, 0.02, 'square', 0.015); break;
    case 'pickup': [523, 659, 784].forEach((f, i) => tone(f, 0.09, 'square', 0.045, i * 0.07)); break;
    case 'good': [392, 523, 659, 784].forEach((f, i) => tone(f, 0.11, 'square', 0.045, i * 0.08)); break;
    case 'bad': tone(150, 0.16, 'sawtooth', 0.05); tone(110, 0.2, 'sawtooth', 0.05, 0.12); break;
    case 'door': tone(196, 0.06, 'triangle', 0.05); tone(262, 0.07, 'triangle', 0.045, 0.06); break;
    case 'map': tone(330, 0.05, 'triangle', 0.05); tone(440, 0.07, 'triangle', 0.045, 0.05); break;
    case 'throw': tone(300, 0.08, 'triangle', 0.05); tone(500, 0.07, 'triangle', 0.045, 0.09); tone(760, 0.1, 'triangle', 0.04, 0.17); break;
    case 'plop': tone(420, 0.06, 'sine', 0.06); tone(260, 0.1, 'sine', 0.06, 0.06); tone(170, 0.14, 'triangle', 0.05, 0.14); break;
    case 'sizzle': tone(1200, 0.05, 'sawtooth', 0.025); tone(900, 0.07, 'sawtooth', 0.02, 0.07); tone(1500, 0.06, 'sawtooth', 0.02, 0.14); break;
    case 'gull': tone(1280, 0.07, 'sawtooth', 0.035); tone(920, 0.09, 'sawtooth', 0.035, 0.08); tone(1420, 0.06, 'sawtooth', 0.03, 0.18); break;
    case 'skal': tone(1046, 0.05, 'triangle', 0.05); tone(1318, 0.06, 'triangle', 0.05, 0.055); tone(1568, 0.09, 'triangle', 0.045, 0.12); break;
    case 'win': [523, 659, 784, 1047, 784, 1047, 1319].forEach((f, i) => tone(f, 0.16, 'square', 0.05, i * 0.13)); break;
  }
}

/* ------------------------------------------------------------------- game data */
const VERBS = [
  ['Öppna', 'Stäng'],
  ['Tryck på', 'Dra i'],
  ['Gå till', 'Plocka upp'],
  ['Prata med', 'Ge'],
  ['Använd', 'Titta på'],
];
const COLX = [8, 104];
const ROWY0 = 161, ROWH = 7;
const INV_MAX = 14, INV_COLS = 4, INV_ROWS = 2, INV_PAGE = INV_COLS * INV_ROWS;
const SCENE_NAMES = {
  hagen: 'Hagen', grog: 'Grogbordet', tysken: 'Träsket', kutens: 'Kutens Bensin', stranden: 'Stranden',
  broa: 'Broa', lauters: 'Lauters', sylvis: 'Sylvis Döttrar',
};
/* The island map: the real coast of Fårö as a 320x200 pixel outline (from OpenStreetMap) */
const FARO_RING = [[78.0,109.3],[78.6,111.5],[84.2,115.6],[88.1,114.8],[93.5,123.9],[99.1,124.0],[100.9,130.4],[99.1,136.1],[99.9,146.0],[103.5,148.4],[106.0,147.9],[106.1,152.2],[111.4,156.9],[111.4,161.4],[118.9,165.5],[122.2,172.0],[125.9,163.1],[124.6,156.0],[128.7,156.2],[131.4,154.1],[131.0,144.5],[135.2,143.9],[134.5,141.2],[136.5,139.0],[137.2,134.6],[143.8,131.5],[145.2,129.5],[145.5,124.5],[141.8,118.4],[132.9,111.5],[128.8,103.9],[129.5,100.1],[132.4,99.3],[134.2,92.4],[138.7,94.4],[141.0,92.3],[143.2,85.7],[146.1,83.7],[148.3,84.2],[152.1,90.4],[156.8,89.6],[164.6,80.5],[173.5,80.4],[174.3,72.9],[184.1,67.7],[197.3,67.8],[202.2,70.4],[202.8,76.1],[212.1,75.3],[222.9,63.9],[229.1,61.7],[232.5,63.2],[235.3,60.3],[235.4,56.5],[232.1,52.4],[229.8,40.3],[226.6,37.6],[215.8,36.1],[212.8,34.5],[210.2,40.4],[203.7,40.1],[202.4,41.8],[203.4,43.4],[201.5,43.4],[199.1,46.3],[192.8,45.5],[192.7,47.1],[188.7,48.1],[182.7,46.7],[176.6,41.7],[176.3,40.0],[174.4,40.7],[172.2,39.4],[172.4,36.6],[170.5,33.6],[172.7,30.3],[181.9,27.9],[182.6,26.1],[180.0,22.2],[175.8,25.0],[173.4,24.4],[170.0,26.9],[167.4,26.3],[168.5,31.0],[166.6,35.3],[164.7,36.2],[166.4,35.6],[166.0,37.3],[164.0,37.2],[164.8,38.3],[161.0,39.9],[159.3,38.9],[152.1,41.1],[150.0,39.7],[150.1,37.4],[154.6,35.7],[152.1,32.3],[153.2,29.3],[157.2,26.5],[155.0,22.0],[142.6,27.2],[139.0,33.9],[141.1,35.1],[140.3,36.7],[138.9,37.5],[136.9,36.3],[139.0,34.0],[137.9,33.9],[131.7,41.6],[128.8,41.7],[125.4,38.7],[117.1,38.0],[101.3,54.3],[99.7,59.8],[97.8,61.7],[100.5,67.7],[101.5,66.7],[100.5,64.7],[106.2,63.8],[108.0,64.8],[110.0,69.5],[106.9,74.6],[104.2,75.5],[103.7,83.6],[104.7,84.4],[102.0,85.8],[102.5,84.9],[100.6,84.5],[99.0,85.8],[97.0,82.8],[95.2,90.9],[93.8,90.3],[93.8,92.7],[91.1,96.1],[84.2,91.6],[84.5,94.2],[82.1,99.5],[83.1,104.9],[81.3,105.4],[82.3,109.0]];
const FARO_FOREST = [[140.6,58.8],[211.3,57.5],[210.0,66.7],[119.7,153.2],[117.4,121.5],[145.8,51.5],[106.2,120.4],[111.9,118.5],[168.3,64.7],[139.1,58.4],[222.5,52.6],[144.5,43.5],[126.6,138.0],[113.7,137.3],[128.1,139.4],[158.5,79.7],[144.8,64.9],[156.7,83.3],[128.6,121.5],[111.9,87.9],[157.3,76.0],[120.4,60.0],[140.2,56.4],[201.5,52.7],[209.1,48.8],[133.4,55.7],[134.1,72.9],[190.8,62.0],[118.7,127.8],[216.7,62.9],[126.8,68.0],[146.2,50.0],[121.7,138.7],[221.8,48.1],[119.1,121.8],[196.2,52.6],[126.3,118.7],[124.9,67.0],[128.2,123.8],[115.3,116.2],[163.3,56.7],[93.0,104.3],[154.3,56.6],[165.0,67.1],[205.4,62.9],[155.8,52.8],[107.7,92.8],[144.0,47.8],[143.9,42.5],[122.0,117.9],[100.9,114.5],[206.2,53.9],[150.0,43.7],[119.1,117.4],[88.7,105.3],[214.2,52.6],[120.2,49.3],[126.4,61.9],[120.1,67.9],[115.5,123.0],[123.8,136.3],[197.3,57.4],[111.6,134.7],[126.7,52.7],[195.5,56.1],[134.1,76.4],[112.2,92.6],[97.6,118.9],[126.7,52.9],[116.3,152.5],[108.9,126.3],[197.5,54.8],[113.4,132.9],[122.2,63.6],[147.4,34.5],[119.0,132.0],[127.8,139.7],[195.2,54.6],[120.2,114.3],[203.2,48.5],[128.7,65.5],[110.6,132.1],[100.1,120.3],[202.4,64.2],[148.0,52.1],[101.5,115.1],[114.7,64.6],[118.7,46.2],[116.2,124.4],[91.7,105.2]];
const MAP_ROADS = [
  [[101, 145], [104, 135], [109, 124], [114, 113], [118, 104], [123, 97], [128, 92], [134, 88], [140, 85], [146, 82], [154, 79], [163, 75], [172, 71], [178, 66], [180, 59], [177, 52]],
  [[128, 92], [124, 86], [120, 79]],
  [[127, 101], [122, 88], [115, 79], [108, 74], [101, 67]],
  [[146, 82], [144, 83]],
];
const MAP_LANDMARKS = [
  { name: 'FÅRÖ KYRKA', x: 127, y: 101, lx: -33, ly: 5, kind: 'church' },
  { name: 'FÅRÖ FYR', x: 235, y: 60, lx: 5, ly: -4, kind: 'light' },
  { name: 'EKEVIKEN', x: 184, y: 35, lx: -22, ly: -13, kind: 'dot' },
  { name: 'LANGHAMMARS', x: 90, y: 29, lx: -30, ly: -11, kind: 'rock' },
  { name: 'HELGUMANNEN', x: 106, y: 43, lx: -34, ly: -12, kind: 'rock' },
  { name: '', x: 98, y: 52, lx: 0, ly: 0, kind: 'rock' },
  { name: '', x: 163, y: 45, lx: 0, ly: 0, kind: 'rock' },
];
const MAP_NODES = [
  { scene: 'lauters', name: 'Lauters fiskeläge', label: 'LAUTERS', x: 101, y: 67, lx: -20, ly: -16 },
  { scene: 'sylvis', name: 'Sylvis Döttrar', label: 'SYLVIS DÖTTRAR', x: 177, y: 52, lx: 6, ly: -13 },
  { scene: 'stranden', name: 'Stranden', label: 'STRANDEN', x: 178, y: 70, lx: 8, ly: 2 },
  { scene: 'kutens', name: 'Kutens Bensin', label: 'KUTENS', x: 144, y: 83, lx: 8, ly: 3 },
  { scene: 'hagen', name: 'Hagen', label: 'HAGEN', x: 120, y: 79, lx: -38, ly: -12 },
  { scene: 'tysken', name: 'Träsket', label: 'TRÄSKET', x: 131, y: 90, lx: -47, ly: 4 },
  { scene: 'broa', name: 'Broa färjeläge', label: 'BROA', x: 101, y: 145, lx: 8, ly: -3 },
];

/* Hotspots in priority order per scene. r = [x, y, w, h] in 320x146 scene coords. */
const HOTSPOTS = {};
function hs(scene, id, name, r, extra = {}) {
  const o = Object.assign({ scene, id, name, r }, extra);
  if (id === 'oskar') o.dyn = 'oskar';
  if (id === 'groggen') o.dyn = 'mug';
  (HOTSPOTS[scene] = HOTSPOTS[scene] || []).push(o);
}

/* ---- HAGEN (scene 2) - framsidan av huset, tallskogen bakom */
hs('hagen', 'oskar', 'Oskar', [86, 78, 40, 68], {
  look: ['Det är jag, Oskar. Tio år och ständigt hungrig.'],
  talk: ['Jag pratar med mig själv ibland. Utmärkt sällskap.'],
});
hs('hagen', 'lammet', 'lammet', [228, 112, 62, 34], {
  stand: [214, 145],
  look: ['Ett nyfiket lamm med svarta öron och mjuk ull.'],
  talk: ['Lammet bräker: "Bää!"'],
  take: ['Lammet vill inte bli upplyft. Det har sina skäl.'],
});
hs('hagen', 'årorna', 'årorna', [84, 54, 28, 38], {
  look: ['Två åror som står lutade mot husväggen.'],
  talk: ['Årorna står still och väntar.'],
});
hs('hagen', 'bakom', 'bakom huset', [150, 94, 42, 24], { exit: 'grog', direct: true });
hs('hagen', 'stangslet', 'stängslet', [186, 82, 116, 14], {
  look: ['En gärdesgård som håller fåren på plats.'],
  talk: ['Stängslet knarrar lite i vinden.'],
});
hs('hagen', 'faren', 'fåren', [186, 86, 114, 48], {
  look: ['Gotlandsfår med svarta huvuden. De betar lugnt.'],
  talk: ['Flocken svarar i kör: "Bäää!"'],
});
hs('hagen', 'dorren', 'dörren', [62, 84, 26, 30], {
  look: ['Vår ytterdörr.'],
  talk: ['Dörren knarrar lite.'],
  open: ['Låst. Typiskt.'],
  press: ['Låst.'],
  pull: ['Låst. Jag får gå runt.'],
});
hs('hagen', 'flaggan', 'flaggan', [134, 14, 48, 34], {
  look: ['Den gotländska flaggan vajar i kvällsbrisen.'],
  talk: ['Flaggan har inget att tillägga.'],
  pull: ['Jag hissar lite och firar att det är sommar.'],
});
hs('hagen', 'syrenen', 'syrenen', [0, 64, 28, 40], {
  look: ['En syrenbuske. Den doftar sommar.'],
  talk: ['Syrenen doftar bara.'],
  take: ['Jag nappar en liten syrenkvist. Den doftar gott.'],
});
hs('hagen', 'huset', 'huset', [8, 44, 150, 60], {
  look: ['Vårt hus, från framsidan. Bakom det står tallskogen.'],
  talk: ['Huset knarrar vänligt.'],
});
hs('hagen', 'vagen', 'vägen', [0, 104, 14, 42], { exit: true });

/* ---- GROG (scene 5) */
function grogPassed() { return state.flags.grogPassed; }
hs('grog', 'groggen', 'groggen', [102, 100, 22, 24], {
  look: ['En grogg. Den lyser grön och bubblar oroväckande.'],
  talk: ['Groggen bubblar till svar.'],
  take: ['Den är redan i min hand.'],
});
hs('grog', 'vedtraven', 'vedtraven', [123, 72, 39, 24], {
  look: ['En trave kluven björkved mot husväggen.'],
  talk: ['Veden ligger tyst och torr.'],
  take: ['Jag tar en famn ved.'],
  pull: ['Jag drar loss ett par vedträn.'],
});
hs('grog', 'oskar', 'Oskar', [82, 78, 42, 68], {
  look: () => state.flags.thrown
    ? ['Det är jag, Oskar. Utan grogg.']
    : ['Det är jag, Oskar. Med en grogg i handen.'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('grog', 'lammet', 'lammet', [126, 118, 48, 28], {
  stand: [106, 145],
  look: ['Lammet står vid bordsänden och tittar på mig.'],
  talk: () => {
    if (state.flags.thrown) return ['Lammet: "Bää!" (Det verkar mycket nöjt.)'];
    if (state.flags.appleGiven) return ['Lammet flåsar och ser ut att ha ätit något gott.'];
    return ['Lammet: "Bää!"'];
  },
  take: ['Lammet vill inte bli upplockat.'],
});
hs('grog', 'mamma', 'Mannie', [183, 62, 46, 48], {
  look: ['Mannie i förkläde. Hon håller koll på mig.'],
  talk: () => grogPassed()
    ? ['Mannie: "Provet är klart - men disken är din!"']
    : ['Mannie: "Provet börjar när groggen är urdrucken!"'],
});
hs('grog', 'pappa', 'Håkan', [128, 58, 60, 48], {
  look: ['Håkan skålar glatt med sin grogg.'],
  talk: () => grogPassed()
    ? ['Håkan: "Skål igen, din listige filur!"']
    : ['Håkan: "Skål, Oskar! Drick ur nu, för sjutton!"'],
});
hs('grog', 'farfar', 'Mannen i hagen', [236, 70, 48, 40], {
  look: ['Mannen i hagen med skägg och keps. Han flinar.'],
  talk: () => grogPassed()
    ? ['Mannen i hagen: "Inte illa för en trettonåring."']
    : ['Mannen i hagen: "En fåröbo dricker sin grogg!"', 'Mannen i hagen: "Aldrig lämnat en droppe kvar."'],
});
hs('grog', 'till_tysk', 'träsket', [296, 56, 24, 26], { exit: true });
hs('grog', 'kannan', 'grogkannan', [270, 78, 32, 28], {
  look: ['Grogkannan. Vätskan fräser oroväckande mot glaset.'],
  talk: ['Kannan bubblar hotfullt.'],
  press: ['Kannan gungar till. Bäst att låta den vara.'],
  take: ['Den är alldeles för tung.'],
  use: ['Jag låter kannan stå.'],
});
hs('grog', 'bordet', 'långbordet', [122, 96, 180, 42], {
  look: ['Långbordet är dukat med grogg, bröd och ljus.'],
  talk: ['Bordet är tyst. Alla andra pratar.'],
  take: ['Bordet är för tungt att bära med sig.'],
});
hs('grog', 'rosenbusken', 'rosenbusken', [40, 106, 60, 40], {
  look: () => state.flags.thrown
    ? ['Rosenbusken har sett bättre dagar.', 'Oskar: *host* Vilken stark grogg!']
    : ['En tät rosenbuske.'],
  talk: ['Rosenbusken doftar sött.'],
});
hs('grog', 'huset', 'framsidan', [10, 30, 172, 80], { exit: 'hagen', direct: true });
hs('grog', 'exit_hagen', 'framsidan', [0, 128, 40, 18], { exit: 'hagen', direct: true });

/* ---- TRÄSKET (scene 1) */
hs('tysken', 'tysken', 'tysken', [212, 0, 56, 76], {
  look: ['En man i grön hatt sitter i tallen och vinkar.'],
  take: ['Han sitter alldeles för högt upp.'],
  use: ['Det är för långt dit bort.'],
});
hs('tysken', 'tallen', 'tallen', [150, 0, 124, 88], {
  look: ['En vindpinad fårötall. Minst hundra år gammal.'],
  talk: ['Tallen susar i vinden.'],
  pull: ['Tallen rör sig inte en millimeter.'],
});
hs('tysken', 'on', 'ön', [150, 86, 104, 24], {
  look: ['En liten ö mitt i träsket. Där sitter tysken fast.'],
  talk: ['Ön säger ingenting. Den bara ligger där.'],
});
hs('tysken', 'ekan', 'ekan', [64, 108, 92, 34], {
  stand: [86, 143],
  look: ['Min lagade eka ligger i vattnet vid träskkanten.'],
  talk: ['Ekan guppar tyst på vattnet.'],
  take: ['Ekan är för tung att bära upp igen.'],
  use: ['Ekan ligger bra där den ligger.'],
});
hs('tysken', 'strandkanten', 'strandkanten', [58, 100, 104, 46], {
  look: ['En liten sandstrand vid träsket. Här kan man lägga i en eka.'],
  talk: ['Vattnet kluckar mjukt mot stranden.'],
});
hs('tysken', 'vattnet', 'vattnet', [92, 44, 228, 76], {
  look: ['Vattnet är mörkt och djupt. Jag kan inte vada.'],
  talk: ['Vattnet porlar likgiltigt.'],
  use: ['Jag kan inte gå på vattnet – jag behöver en eka.'],
  take: ['Jag kan inte plocka upp en hel sjö.'],
});
hs('tysken', 'kaveldun', 'kaveldunen', [74, 104, 62, 42], {
  look: ['Kaveldun. De ser ut som korvar på pinnar.'],
  talk: ['Kaveldunen prasslar.'],
  take: ['Jag tar med en kaveldun... nä, den är kletig.'],
});
hs('tysken', 'nackrosor', 'näckrosorna', [96, 122, 66, 22], {
  look: ['Näckrosor. En groda sitter på ett blad och glor.'],
  talk: ['Grodan: "Kvack!"', 'Oskar: Trevligt att någon lyssnar.'],
});
hs('tysken', 'vassen', 'vassen', [270, 98, 50, 48], {
  look: ['Vass och kaveldun. Perfekt gömställe för myggor.'],
  talk: ['Vassen viskar i vinden.'],
});
hs('tysken', 'oskar', 'Oskar', [34, 76, 46, 70], {
  look: ['Det är jag, Oskar. Lite svettig om nacken.'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('tysken', 'repet', 'repet', [14, 122, 34, 22], {
  look: ['Ett gammalt rep, hoprullat på banken.'],
  talk: ['Repet ligger tyst.'],
});
hs('tysken', 'exit_hagen', 'stigen', [0, 112, 30, 34], { exit: true });

/* ---- KUTENS BENSIN (scene 3) */
hs('kutens', 'ekan', 'den trasiga ekan', [38, 112, 72, 35], {
  look: ['En gammal, trasig eka bland skräpet.'],
  talk: ['Ekan knarrar sorgset.'],
  pull: ['Jag drar lite i ekan. Den följer med.'],
});
hs('kutens', 'oskar', 'Oskar', [104, 78, 32, 58], {
  look: ['Det är jag, Oskar. Klipulver, tänk, tänk...'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('kutens', 'dorren', 'dörren', [130, 84, 26, 38], {
  look: ['Dörren står öppen. Det luktar galetter därinne.'],
  talk: ['Dörren knarrar ett litet svar.'],
  open: ['Jag tar en titt in... mmm, galetter!'],
  press: ['Dörren är redan öppen.'],
  pull: ['Jag låter dörren vara öppen.'],
});
hs('kutens', 'skylten', 'KUTENS BENSIN-skylten', [52, 64, 152, 20], {
  look: ['"KUTENS BENSIN" står det med stora röda bokstäver.'],
  talk: ['Skylten har inget att säga.'],
  use: ['Den är redan målad.'],
  take: ['Bokstäverna sitter för högt.'],
});
hs('kutens', 'creperie', 'CRÊPERIE TATI-skylten', [150, 82, 54, 24], {
  look: ['"CRÊPERIE TATI". Galetter, alltså.'],
  talk: ['Skylten säger inget mer.'],
});
hs('kutens', 'fonstret', 'fönstret', [52, 84, 34, 28], {
  look: ['Blå karm. Därinne glimmar visst en jukebox.'],
  talk: ['Glaset skramlar lite.'],
});
hs('kutens', 'kiosken', 'KAFFE-kiosken', [0, 62, 48, 64], {
  look: ['KAFFE står det på taket. Och CUBA COLA på väggen.'],
  talk: ['Kiosken är tyst.'],
  open: ['Luckan är stängd. Jag har inga pengar ändå.'],
  press: ['Luckan är stängd.'],
});
hs('kutens', 'pumpen', 'pumpen', [204, 90, 38, 40], {
  look: ['En Ljungmanspump med rund lykta på toppen.'],
  talk: ['Pumpen suckar djupt.'],
  press: ['Pumpen suckar men ger ingen bensin.', 'Oskar: Macken är visst en crêperie nu.'],
  take: ['Pumpen sitter fast i marken.'],
  use: ['Jag kan inte tanka en eka.'],
});
hs('kutens', 'skyltarna', 'vägskyltarna', [220, 40, 100, 27], {
  look: ['SUDERSAND och HELGUMANNEN. Stranden åt höger.'],
  talk: ['Skyltarna pekar bestämt.'],
  pull: ['Skyltarna sitter bergfast.'],
});
hs('kutens', 'blomfatet', 'blomfatet', [186, 106, 26, 42], {
  look: ['Blåmålade plåtfat med rosor. Återvunna bensinfat!'],
  talk: ['Blommorna doftar svagt av bensin.'],
  take: ['Fatet är alldeles för tungt.'],
  press: ['Det ringer dovt i fatet.'],
});
hs('kutens', 'fatet', 'oljefatet', [300, 124, 20, 22], {
  look: ['Ett rostigt plåtfat. Det doftar gammal olja.'],
  talk: ['Fatet ekar.'],
  press: ['Det ringer dovt i fatet.'],
});
hs('kutens', 'exit_stranden', 'vägen', [240, 66, 80, 12], { exit: true });
hs('kutens', 'bilen', 'rostbilen', [240, 78, 80, 66], {
  look: ['En rostig amerikansk bil från femtiotalet.'],
  talk: ['Bilen säger ingenting. Den är en bil.'],
  open: ['Dörren är fastrostad.'],
  press: ['Tuta? Ingen tuta finns kvar.'],
  pull: ['Bilen rör sig inte ur fläcken.'],
  take: ['Hela bilen? Knappast.'],
  use: ['Jag kan inte köra bil. Jag är tio.'],
});
hs('kutens', 'exit_hagen', 'vägen', [0, 126, 6, 20], { exit: true });

/* ---- STRANDEN (scene 4) */
hs('stranden', 'ekan', 'ekan', [162, 110, 114, 34], {
  stand: [150, 145],
  nameFn: () => boatStage() === 'done' ? 'ekan' : 'den trasiga ekan',
  look: () => {
    const st = boatStage();
    if (st === 'broken') return ['En gammal, trasig eka. Den har ett stort hål.'];
    if (st === 'patched') return ['Nya plankor på den trasiga ekan.'];
    return ['En lagad, lappad eka. Den flyter nog!'];
  },
  talk: ['Ekan säger ingenting.'],
  take: ['Ekan är alldeles för tung att bära.'],
  pull: ['Jag skjuter på ekan...'],
  use: ['Ekan ligger på sanden.'],
});
hs('stranden', 'plankerna', 'plankorna', [220, 98, 42, 18], {
  look: ['Nya plankor, travade vid dynen.'],
  talk: ['Plankorna ligger still.'],
  take: ['Jag tar upp plankorna.'],
});
hs('stranden', 'drivveden', 'drivveden', [108, 122, 46, 18], {
  look: ['Gammal drivved. Solblekt och torr.'],
  talk: ['Drivveden ligger tyst.'],
  take: ['Jag tar upp drivveden.'],
});
hs('stranden', 'batplatsen', 'båtplatsen', [164, 118, 108, 26], {
  look: () => {
    const st = boatStage();
    if (st === 'carried' || st === 'moored') return ['Tomma kölklossar. Ekan bar jag ju till träsket.'];
    if (st === 'broken' || st === 'patched') return ['Ekan står på kölklossarna, redo att lagas.'];
    return ['Två gamla kölklossar i sanden.'];
  },
  talk: ['Klossarna säger ingenting.'],
});
hs('stranden', 'nyckeln', 'nyckeln', [273, 126, 24, 16], {
  look: () => state.flags.glassGiven
    ? ['En gammal nyckel som ligger på sanden. Måsen bryr sig inte om den längre.']
    : ['En gammal nyckel ligger på sanden bredvid måsen. Måsen håller ett öga på den.'],
  talk: ['Nyckeln säger ingenting.'],
  take: ['Jag tar nyckeln.'],
  pull: ['Den ligger stadigt i sanden.'],
});
hs('stranden', 'masen', 'måsen', [280, 102, 30, 24], {
  stand: [256, 142],
  look: () => state.flags.glassGiven
    ? ['En mås som glufsar i sig en glass.']
    : ['En mås som vaktar något blankt på sanden.'],
  talk: ['Måsen: "Ma-å-ås!"', 'Oskar: Trevligt samtal.'],
});
hs('stranden', 'raukarna', 'raukarna', [20, 60, 140, 66], {
  look: ['Raukar – förstenade korallrev från forntiden.'],
  talk: ['Raukarna svarar med tidens tystnad.'],
  use: ['De står stadigt, hur man än gör.'],
  take: ['Alldeles för tunga att bära med sig.'],
});
hs('stranden', 'solen', 'solen', [132, 48, 40, 26], {
  look: ['Solen sjunker i havet. Snart blir det mörkt.'],
  talk: ['Solen lyser tyst.'],
  use: ['Jag kan inte släcka solen.'],
});
hs('stranden', 'oskar', 'Oskar', [124, 80, 46, 66], {
  look: ['Det är jag, Oskar. Nu ror vi snart ut!'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('stranden', 'vattnet', 'vattnet', [0, 72, 150, 74], {
  look: ['Kallt, djupt vatten. Tysken sitter där ute.'],
  talk: ['Jag ropar, men ingen hör.'],
  use: ['Jag måste använda ekan.'],
  take: ['Jag kan inte plocka upp hela havet.'],
});
hs('stranden', 'exit_kutens', 'vägen', [288, 100, 32, 46], { exit: true });
hs('stranden', 'dynen', 'dynen', [224, 70, 96, 76], {
  look: ['Sanddynor med strandråg och en gammal sandfålla.'],
  talk: ['Strandråget prasslar i kvällsbrisen.'],
});


/* ---- BROA (scene 6) */
hs('broa', 'oskar', 'Oskar', [86, 78, 40, 68], {
  look: ['Det är jag, Oskar. På färjeläge.'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('broa', 'kioskagaren', 'kioskägaren', [258, 86, 34, 26], {
  stand: [272, 141],
  look: ['En glad kioskägare i serveringsluckan.'],
  talk: () => {
    const F = state.flags;
    if (F.kioskBulle) return ['Kioskägaren: "Tack för bullen! Glass passar fint i sommarvärmen."'];
    if (hasItem('kanelbulle')) return ['Kioskägaren: "En nybakad kanelbulle! Den byter jag gärna mot en glass."'];
    return ['Kioskägaren: "Hej på dig! En glass? Den byter jag mot en nybakad kanelbulle."'];
  },
  give: ['Kioskägaren skakar på huvudet: "Nej tack, en nybakad kanelbulle vill jag ha!"'],
});
hs('broa', 'kiosken', 'kiosken', [236, 64, 84, 60], {
  look: ['Broa Kiosken. Glass, kaffe och bullar – och byteshandel!'],
  talk: ['Kiosken surrar av flugor och en radio.'],
  open: ['Luckan är öppen. Det är bara att prata med kioskägaren.'],
  press: ['Disken är fastskruvad.'],
});
hs('broa', 'bilarna', 'bilarna', [158, 96, 88, 32], {
  look: ['En röd bil och en vit husbil står i kö för färjan.'],
  talk: ['Bilarna puttrar otåligt.'],
  press: ['Någon tutar till svar.'],
  take: ['Bilarna står kvar.'],
});
hs('broa', 'farjan', 'färjan', [4, 44, 126, 66], {
  look: ['Fåröfärjan "Bodilla" ligger vid kajen. Den går till fastlandet – men jag har en tysk att rädda först.'],
  talk: ['"Bodilla" brummar dovt.'],
  open: ['Ombord går bara till fastlandet. Inte än.'],
  use: ['Färjan går nog av sig själv.'],
  press: ['Färjan guppar till.'],
});
hs('broa', 'vattnet', 'vattnet', [126, 54, 116, 24], {
  look: ['Fårösund glittrar mellan Fårö och Gotland.'],
  talk: ['Vattnet kluckar.'],
});
hs('broa', 'klapperstenen', 'klapperstenen', [0, 128, 72, 18], {
  look: ['Rundade klapperstenar längs stranden.'],
  talk: ['Stenarna ligger tysta.'],
  take: ['Jag tar upp en slät sten och kastar den i vattnet. *Plopp*'],
});
hs('broa', 'vagen', 'vägen', [140, 130, 132, 16], { exit: true });

/* ---- LAUTERS (scene 7) */
function bodState() {
  const F = state.flags;
  if (!F.bodUnlocked) return 'locked';
  return F.bookTaken ? 'empty' : 'open';
}
hs('lauters', 'oskar', 'Oskar', [156, 78, 40, 68], {
  look: ['Det är jag, Oskar. Här luktar det tjära.'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('lauters', 'boken', 'tysk-svenska ordboken', [108, 100, 24, 18], {
  stand: [118, 138],
  look: ['En tjock bok på hyllan: "TYSK-SVENSK ORDBOK".'],
  talk: ['Boken har mycket att säga – på två språk.'],
  take: ['Jag tar ordboken.'],
  pull: ['Jag drar ut boken från hyllan.'],
});
hs('lauters', 'boden', 'sjöboden', [82, 62, 72, 68], {
  stand: [116, 139],
  nameFn: () => state.flags.bodUnlocked ? 'sjöboden' : 'den låsta sjöboden',
  look: () => {
    const s = bodState();
    if (s === 'locked') return ['En gammal sjöbod med ett stort hänglås på dörren.'];
    if (s === 'open') return ['Sjöboden står öppen. Därinne luktar det tjära och gammalt nät.'];
    return ['Sjöboden. Hyllan där boken låg är tom.'];
  },
  talk: ['Sjöboden knarrar i sjöbrisen.'],
  open: () => bodState() === 'locked'
    ? ['Låst. Det sitter ett stort hänglås på dörren.']
    : ['Dörren är redan öppen.'],
  press: ['Dörren rör sig inte en millimeter.'],
  pull: ['Hänglåset håller.'],
  take: ['Sjöboden står kvar där den står.'],
});
hs('lauters', 'henning', 'Henning', [230, 100, 52, 38], {
  stand: [214, 143],
  look: ['Henning, en gammal fiskare, sitter på en låda och lagar sitt nät.'],
  talk: () => {
    const F = state.flags;
    if (!F.gubbeTalked) {
      F.gubbeTalked = true;
      return [
        'Henning: "Nämen, en liten fiskare till havs?"',
        'Oskar: "Jag heter Oskar. Jag letar efter en tysk-svensk ordbok."',
        'Henning: "I sjöboden där borta. Men den är låst, och nyckeln har jag inte."',
        'Henning: "Nyckeln försvann en vacker dag. En mås på stranden har visst lagt beslag på den."',
      ];
    }
    if (F.bodUnlocked) return ['Henning: "Boken hittade du visst i sjöboden. Lycka till med tysken!"'];
    return ['Henning: "Sjöboden är låst. Fråga måsen på stranden efter nyckeln."'];
  },
  give: ['Henning skrattar: "Nej, jag har nog med mitt nät."'],
});
hs('lauters', 'bryggan', 'bryggan', [0, 62, 66, 36], {
  look: ['En gammal brygga med en fiskebåt förtöjd vid.'],
  talk: ['Bryggan knarrar.'],
  press: ['Plankorna sviktar lite.'],
});
hs('lauters', 'salteriet', 'salteriet', [186, 62, 62, 38], {
  look: ['Salteriet – där saltades fisken förr i tiden.'],
  talk: ['Salteriet doftar hav och salt.'],
});
hs('lauters', 'natorken', 'gistgården', [282, 34, 38, 62], {
  look: ['En gistgård: höga stänger med torkande fisknät.'],
  talk: ['Näten fladdrar i vinden.'],
});
hs('lauters', 'vattnet', 'vattnet', [70, 54, 108, 22], {
  look: ['Lauterviken ligger blank och grund.'],
  talk: ['Vattnet kluckar mot bryggan.'],
});
hs('lauters', 'lauterhorn', 'Lauterhorn', [0, 18, 80, 34], {
  look: ['Lauterhorn – en klint med raukar längst ut på udden.'],
  talk: ['Måsarna skriker kring klinten.'],
});
hs('lauters', 'vagen', 'vägen', [74, 136, 72, 10], { exit: true });

/* ---- SYLVIS DÖTTRAR (scene 8) */
hs('sylvis', 'oskar', 'Oskar', [88, 80, 40, 68], {
  look: ['Det är jag, Oskar. Det doftar nybakat!'],
  talk: ['Jag pratar med mig själv ibland. Bra sällskap.'],
});
hs('sylvis', 'bagerskorna', 'systrarna', [46, 90, 58, 24], {
  stand: [75, 138],
  look: ['Två systrar i bageriets lucka: Lisa och Barbro.'],
  talk: () => {
    const F = state.flags;
    const offer = [
      'Lisa: "Vill du köpa en saffranspannkaka? Den kostar bara 1600 kronor styck!"',
      'Oskar: (Bara... 1600 kronor? Jag har inte ens en krona.)',
    ];
    if (F.vedGiven) return ['Systrarna: "Tack för veden! Ugnen är varm hela dagen nu."'].concat(offer);
    if (hasItem('ved')) return [
      'Lisa: "Åh, har du ved med dig? Vår ugn håller på att slockna!"',
      'Barbro: "Ge oss veden, så får du en nybakad kanelbulle!"',
    ].concat(offer);
    return [
      'Lisa: "Hej på dig! Nybakta bullar, varma ur ugnen!"',
      'Barbro: "Men veden börjar ta slut, ugnen slocknar snart..."',
      'Lisa: "Har du ved, byter vi gärna till oss den mot en kanelbulle!"',
    ].concat(offer);
  },
  give: ['Systrarna skrattar: "Tack, men vi vill helst ha ved till ugnen!"'],
});
hs('sylvis', 'ugnen', 'ugnen', [146, 54, 40, 68], {
  stand: [160, 141],
  look: ['En vedeldad stenugn. Det glöder i öppningen.'],
  talk: ['Ugnen sprakar belåtet.'],
  open: ['Den är öppen redan – det är bara att lägga i ved.'],
  press: ['Ugnen är varm. Jag bränner mig inte på den.'],
});
hs('sylvis', 'skylten', 'skylten', [18, 72, 112, 20], {
  look: ['"SYLVIS DÖTTRAR" står det på skylten.'],
  talk: ['Skylten har inget att säga.'],
});
hs('sylvis', 'dorren', 'dörren', [126, 86, 22, 30], {
  look: ['Ingången till bageriet. Dörren är stängd.'],
  talk: ['Dörren knarrar lite.'],
  open: ['Stängd. Man handlar genom luckan.'],
  press: ['Stängd.'],
  pull: ['Låst. Jag får gå till luckan.'],
});
hs('sylvis', 'huset', 'huset', [18, 72, 132, 48], {
  look: ['Bageriet: en låg Fårö-kåk med rött tegeltak.'],
  talk: ['Huset knarrar vänligt.'],
});
hs('sylvis', 'signhild', 'Signhild', [181, 96, 26, 34], {
  stand: [186, 143],
  look: ['Signhild sitter vid kafébordet med kaffe och en kanelbulle.'],
  talk: () => {
    const F = state.flags;
    if (F.signhildTalked) return ['Signhild: "Sylvis bullar är bäst på hela Fårö, det säger jag bara!"'];
    F.signhildTalked = true;
    return [
      'Signhild: "Hej på dig! Jag heter Signhild och sitter här och fikar i solen."',
      'Signhild: "En kaffe och en nybakad kanelbulle – det är livet, det!"',
    ];
  },
  give: ['Signhild skrattar: "Nej tack, jag har redan en bulle kvar på fatet!"'],
});
hs('sylvis', 'uteserveringen', 'uteserveringen', [184, 104, 72, 36], {
  look: ['Ett kafébord med parasoll, kaffe och nybakade bullar.'],
  talk: ['Bordet är dukat för fika.'],
});
hs('sylvis', 'elsie', 'Elsie', [262, 75, 24, 30], {
  stand: [252, 143],
  look: ['Elsie, en liten flicka, gungar så högt hon vågar.'],
  talk: () => {
    const F = state.flags;
    if (F.elsieApple) return ['Elsie: "Tack för äpplet! Det var jättegott!"'];
    return ['Elsie: "Hej! Jag heter Elsie. Jag gungar så högt jag kan!"', 'Oskar: "Hej Elsie! Jag heter Oskar."'];
  },
  give: ['Elsie tittar nyfiket på vad du har att ge henne.'],
});
hs('sylvis', 'lekplatsen', 'lekplatsen', [250, 62, 68, 78], {
  look: ['En gunga och en sandlåda med hink och spade.'],
  talk: ['Sandlådan är full av sand, en spade och en hink.'],
});
hs('sylvis', 'appeltradet', 'äppelträdet', [0, 56, 26, 80], {
  look: ['Ett äppelträd fullt av röda äpplen.'],
  talk: ['Äppelträdet prasslar i vinden.'],
  take: ['Jag plockar ett äpple från trädet.'],
});
hs('sylvis', 'vagen', 'vägen', [70, 136, 46, 10], { exit: true });

/* ----------------------------------------------------------------------- state */
const state = {
  mode: 'title', // title | play | travel | cutscene | victory
  scene: 'hagen',
  verb: 'Titta på',
  item: null,
  inv: [],
  invScroll: 0,
  flags: {},
  visited: {},
  msg: null, msgQueue: [], msgOnDone: null,
  hoverHs: null, hoverInv: null, hoverMarker: null,
  osk: null, walk: null, anim: null, fam: null, gull: null,
  drag: null,
  cut: null,
  flash: 0, flashColor: '#7bdc4a',
  muted: false,
};

/* where Oskar can walk (feet position) and where he starts, per scene */
const WALK = {
  hagen: { x0: 10, x1: 306, y0: 114, y1: 145 },
  grog: { x0: 10, x1: 306, y0: 130, y1: 145 },
  tysken: { x0: 8, x1: 92, y0: 110, y1: 145 },
  kutens: { x0: 10, x1: 306, y0: 120, y1: 145 },
  stranden: { x0: 104, x1: 306, y0: 124, y1: 145 },
  broa: { x0: 12, x1: 308, y0: 116, y1: 145 },
  lauters: { x0: 12, x1: 308, y0: 106, y1: 145 },
  sylvis: { x0: 12, x1: 308, y0: 118, y1: 145 },
};
const OSKAR_START = {
  hagen: { x: 74, y: 143, face: 'right', pose: 'point' },
  grog: { x: 100, y: 145, face: 'right', pose: 'hold' },
  tysken: { x: 56, y: 142, face: 'right', pose: 'hips' },
  kutens: { x: 124, y: 145, face: 'right', pose: 'think' },
  stranden: { x: 152, y: 143, face: 'left', pose: 'point' },
  broa: { x: 116, y: 140, face: 'right', pose: 'stand' },
  lauters: { x: 176, y: 142, face: 'left', pose: 'stand' },
  sylvis: { x: 108, y: 142, face: 'right', pose: 'stand' },
};
/* -------- the family in the grog scene: they live, drink and look away -------- */
const FAM = [
  { id: 'hakan', rect: [123, 58, 59, 45] },
  { id: 'mannie', rect: [182, 57, 51, 46] },
  { id: 'mannen', rect: [233, 68, 50, 42] },
];
const FAM_IDS = ['hakan', 'mannie', 'mannen'];
function resetFamily() {
  const c = {};
  c.hakan = { st: 'watch', tEnd: 0, next: now + 2.4 + Math.random() * 1.4 };
  c.mannie = { st: 'watch', tEnd: 0, next: now + 5.2 + Math.random() * 2.0 };
  c.mannen = { st: 'watch', tEnd: 0, next: now + 7.0 + Math.random() * 2.0 };
  state.fam = { chars: c, nextToast: now + 8.0, toastUntil: 0, shoutUntil: 0 };
}
function familyAllAway() {
  if (!state.fam) return true;
  return FAM_IDS.every(id => state.fam.chars[id] && state.fam.chars[id].st !== 'watch');
}
function updateFamily() {
  const F = state.flags, fam = state.fam;
  if (!fam) return;
  // After the trial (or once the lamb has the grog apple) nobody watches Oskar any more:
  // they keep laughing, taking sips and toasting in a loop.
  if (F.grogPassed || F.appleGiven) {
    if (now < fam.toastUntil) {
      for (const id of FAM_IDS) fam.chars[id].st = 'sip';
      return;
    }
    if (fam.toastUntil) {
      fam.toastUntil = 0; fam.shoutUntil = 0;
      fam.nextToast = now + (F.grogPassed ? 3.5 + Math.random() * 2.5 : 6 + Math.random() * 4);
      for (const id of FAM_IDS) {
        const c = fam.chars[id];
        c.st = 'aww'; c.tEnd = 0; c.next = now + 1.2 + Math.random() * 2.2;
      }
    }
    for (const id of FAM_IDS) {
      const c = fam.chars[id];
      if (c.st !== 'aww') {
        if (now >= c.tEnd) { c.st = 'aww'; c.next = now + 1.4 + Math.random() * 2.4; }
      } else if (now >= c.next) {
        c.st = 'sip'; c.tEnd = now + 1.1;
      }
    }
    if (now >= fam.nextToast && FAM_IDS.every(id => fam.chars[id].st === 'aww')) {
      fam.toastUntil = now + 2.4;
      fam.shoutUntil = now + 1.2;
      for (const id of FAM_IDS) { fam.chars[id].st = 'sip'; fam.chars[id].tEnd = 0; }
      sfx('skal');
    }
    return;
  }
  if (now < fam.toastUntil) {
    for (const id of FAM_IDS) fam.chars[id].st = 'sip';
    return;
  }
  if (fam.toastUntil) {
    // the group toast just ended: everyone back to watching, new schedule
    for (const id of FAM_IDS) {
      const c = fam.chars[id];
      c.st = 'watch'; c.tEnd = 0; c.next = now + 2.2 + Math.random() * 2.6;
    }
    fam.toastUntil = 0; fam.shoutUntil = 0;
    fam.nextToast = now + 10 + Math.random() * 6;
  }
  // single sips now and then
  for (const id of FAM_IDS) {
    const c = fam.chars[id];
    if (c.st !== 'watch') {
      if (now >= c.tEnd) { c.st = 'watch'; c.next = now + 2.4 + Math.random() * 2.4; }
    } else if (now >= c.next) {
      c.st = 'sip'; c.tEnd = now + 1.25;
    }
  }
  // group toast: "Skål!" - everyone drinks with eyes closed (nobody watches Oskar)
  if (now >= fam.nextToast && FAM_IDS.every(id => fam.chars[id].st === 'watch')) {
    fam.toastUntil = now + 3.0;
    fam.shoutUntil = now + 1.3;
    for (const id of FAM_IDS) { fam.chars[id].st = 'sip'; fam.chars[id].tEnd = 0; }
    sfx('skal');
  }
}
function gullAttack() {
  const g = state.gull;
  if (!g || g.mode !== 'guard') return;
  g.mode = 'attack';
  g.t0 = now;
  const os = state.osk || { x: 152, y: 143 };
  g.head = { x: os.x, y: os.y - 54 };
  sfx('gull');
  say([
    'Oskar sträcker ut handen mot nyckeln...',
    'Måsen flyger upp och nyper Oskar i huvudet!',
    'Oskar: Aj! Måsen vaktar visst nyckeln.',
    'Måsen slår sig ner igen och håller ett öga på mig.',
  ]);
}
function gullScare() {
  const F = state.flags, g = state.gull;
  if (!g || F.gullGone) { say(['Måsen är borta.']); return; }
  if (g.mode === 'fly') { say(['Måsen flyger redan iväg.']); return; }
  if (g.mode === 'lured' || F.glassGiven) { say(['Måsen är alldeles för upptagen med sin glass.']); return; }
  gullAttack();
}
function lureGull() {
  const F = state.flags, g = state.gull;
  if (F.glassGiven || !g || F.gullGone) return false;
  removeItem('glass');
  F.glassGiven = true;
  g.mode = 'lured';
  g.act = 'peck';
  g.until = now + 0.6;
  g.next = now + 0.5;
  sfx('gull');
  say([
    'Oskar ger glassen till måsen.',
    'Måsen glufsar i sig glassen med välbehag.',
    'Måsen: "Maa-åås!" (Den verkar mycket nöjd.)',
  ]);
  return true;
}
function updateGull() {
  const g = state.gull;
  if (!g) return;
  if (g.mode === 'guard' || g.mode === 'lured') {
    if (now >= g.next) {
      const r = Math.random();
      const peckP = g.mode === 'lured' ? 0.7 : 0.45;
      if (r < peckP) { g.act = 'peck'; g.until = now + 0.45; g.next = now + (g.mode === 'lured' ? 0.8 : 2.0) + Math.random() * 2.0; }
      else if (r < peckP + 0.35) { g.act = 'look'; g.until = now + 1.1 + Math.random() * 1.2; g.next = g.until + 1.4 + Math.random() * 2.2; }
      else { g.act = 'stand'; g.until = now + 0.6; g.next = now + 1.8 + Math.random() * 2.4; }
    } else if (g.until && now >= g.until) {
      g.act = 'stand'; g.until = 0;
    }
  } else if (g.mode === 'attack') {
    if (now - g.t0 > 1.7) {
      g.mode = 'guard';
      g.act = 'stand';
      g.until = 0;
      g.next = now + 1.2 + Math.random() * 1.4;
    }
  } else if (g.mode === 'fly') {
    if (now - g.t0 > 1.25) {
      state.flags.gullGone = true;
      state.gull = null;
    }
  }
}
function drawGull() {
  const g = state.gull;
  if (!g || g.mode === 'gone') return;
  if (g.mode === 'guard' || g.mode === 'lured') {
    const bob = g.act === 'stand' ? Math.round(Math.sin(now * 2.4) * 0.7) : 0;
    const im = IMG['gull_' + (g.act || 'stand')] || IMG.gull_stand;
    ctx.fillStyle = 'rgba(70,56,70,0.45)';
    ctx.fillRect(Math.round(g.x) - 8, Math.round(g.y) - 1, 16, 3);
    if (im && im.complete) ctx.drawImage(im, Math.round(g.x) - 17, Math.round(g.y) - 29 + bob);
    return;
  }
  // attack: dive at Oskar, bite, fly back to the key; fly: off over the sea
  const frame = (Math.floor(now * 12) % 2 === 0) ? 'gull_flyA' : 'gull_flyB';
  const im = IMG[frame] || IMG.gull_flyA;
  let x, y, flip = false;
  const gx = g.x, gy = g.y - 16;
  if (g.mode === 'attack') {
    const t = now - g.t0;
    const sx = g.x, sy = g.y - 16, tx = g.head.x, ty = g.head.y;
    if (t < 0.5) {
      const p = t / 0.5, e = p * p * (3 - 2 * p);
      x = sx + (tx - sx) * e;
      y = sy + (ty - sy) * e - Math.sin(Math.PI * p) * 7;
      flip = tx < sx;
    } else if (t < 0.95) {
      x = tx + Math.sin((t - 0.5) * 55) * 2.4;
      y = ty + Math.cos((t - 0.5) * 45) * 1.6;
      flip = tx < sx;
    } else {
      const q = Math.min(1, (t - 0.95) / 0.75);
      const e = q * q * (3 - 2 * q);
      x = tx + (gx - tx) * e;
      y = ty + (gy - ty) * e - Math.sin(Math.PI * q) * 12;
      flip = gx < tx;
    }
  } else {
    const q = Math.min(1, (now - g.t0) / 1.25);
    x = gx + (350 - gx) * q;
    y = gy + (16 - gy) * q - Math.sin(Math.PI * q) * 18;
    flip = false;
  }
  if (!im || !im.complete) return;
  if (flip) {
    ctx.save();
    ctx.translate(Math.round(x), Math.round(y));
    ctx.scale(-1, 1);
    ctx.drawImage(im, -17, -18);
    ctx.restore();
  } else {
    ctx.drawImage(im, Math.round(x) - 17, Math.round(y) - 18);
  }
}
function resetOskar(scene) {
  const st = OSKAR_START[scene];
  state.osk = { x: st.x, y: st.y, face: st.face, pose: st.pose, afterWalk: false };
  state.walk = null;
}
function oskarIdlePose() {
  if (state.scene === 'grog' && !state.flags.thrown) return 'hold';
  return state.osk && state.osk.afterWalk ? 'stand' : OSKAR_START[state.scene].pose;
}
function clampWalk(x, y) {
  const w = WALK[state.scene];
  return { x: Math.max(w.x0, Math.min(w.x1, x)), y: Math.max(w.y0, Math.min(w.y1, y)) };
}
function startWalk(tx, ty, onArrive) {
  if (!state.osk) return;
  const p = clampWalk(tx, ty);
  const os = state.osk;
  state.walk = null;
  const dx = p.x - os.x, dy = p.y - os.y;
  const dist = Math.hypot(dx, dy);
  if (dist < 4) {
    os.x = p.x; os.y = p.y;
    os.afterWalk = true;
    os.pose = oskarIdlePose();
    if (onArrive) onArrive();
    return;
  }
  os.face = dx >= 0 ? 'right' : 'left';
  state.walk = { tx: p.x, ty: p.y, onArrive: onArrive || null, phase: 0 };
}
function goToHotspot(h, onArrive) {
  if (h.dyn === 'oskar' || h.dyn === 'mug') { if (onArrive) onArrive(); return; }
  if (h.stand) {
    const p = clampWalk(h.stand[0], h.stand[1]);
    startWalk(p.x, p.y, onArrive);
    return;
  }
  const w = WALK[state.scene];
  const r = h.r;
  const cx = r[0] + r[2] / 2;
  const by = r[1] + r[3] + 6;
  startWalk(Math.max(w.x0, Math.min(w.x1, cx)), Math.max(w.y0, Math.min(w.y1, by)), onArrive);
}
let now = 0;
let lastT = 0;

function boatStage() { return state.flags.boatStage || 'none'; }
function resetGull() {
  if (state.flags.gullGone) { state.gull = null; return; }
  state.gull = {
    x: 296, y: 122, mode: state.flags.glassGiven ? 'lured' : 'guard',
    act: 'stand', until: 0, next: now + 1.2 + Math.random() * 2.2, t0: 0, head: null,
  };
}
function hasItem(x) { return state.inv.indexOf(x) >= 0; }
function clampInvScroll() {
  const mx = Math.max(0, state.inv.length - INV_PAGE);
  if (!state.invScroll || state.invScroll < 0) state.invScroll = 0;
  if (state.invScroll > mx) state.invScroll = mx;
}
function addItem(x) {
  if (!hasItem(x) && state.inv.length < INV_MAX) {
    state.inv.push(x);
    if (state.inv.length > INV_PAGE) state.invScroll = state.inv.length - INV_PAGE;
    return true;
  }
  return false;
}
function removeItem(x) { const i = state.inv.indexOf(x); if (i >= 0) state.inv.splice(i, 1); clampInvScroll(); }

/* wrap a long line at word boundaries so it always fits the 320 px sentence line */
function wrapText(text, maxLen = 50) {
  const words = String(text).split(' ');
  const lines = [];
  let cur = '';
  const splitLong = (w) => {
    let x = w;
    while (x.length > maxLen) { lines.push(x.slice(0, maxLen)); x = x.slice(maxLen); }
    return x;
  };
  for (const w of words) {
    if (w.length > maxLen) {
      if (cur) { lines.push(cur); cur = ''; }
      cur = splitLong(w);
      continue;
    }
    if (!cur) cur = w;
    else if (cur.length + 1 + w.length <= maxLen) cur += ' ' + w;
    else { lines.push(cur); cur = w; }
  }
  if (cur || !lines.length) lines.push(cur);
  return lines;
}
function clipText(text, maxLen = 50) {
  text = String(text);
  return text.length > maxLen ? text.slice(0, maxLen) : text;
}
function say(lines, opts = {}) {
  if (!Array.isArray(lines)) lines = [lines];
  for (const t of lines) for (const part of wrapText(String(t), 50)) state.msgQueue.push({ text: part });
  if (opts.onDone) state.msgOnDone = opts.onDone;
  if (!state.msg) nextMsg();
}
function nextMsg() {
  if (!state.msgQueue.length) {
    state.msg = null;
    state.msgOnDone = null;
    return;
  }
  const m = state.msgQueue.shift();
  state.msg = { text: m.text, shown: 0, hold: 0 };
  if (state.msgQueue.length === 0 && state.msgOnDone) {
    // keep callback until the last message is dismissed
  }
}
/* skip the rest of the current message stream (running any onDone callback) */
function flushMessages() {
  let guard = 0;
  while (state.msg && state.mode === 'play' && guard++ < 400) {
    if (state.msg.shown < state.msg.text.length) state.msg.shown = state.msg.text.length;
    else advanceMsg();
  }
}
function advanceMsg() {
  if (!state.msg) return;
  if (state.msg.shown < state.msg.text.length) {
    state.msg.shown = state.msg.text.length;
    sfx('click');
    return;
  }
  const wasLast = state.msgQueue.length === 0;
  const cb = wasLast ? state.msgOnDone : null;
  if (!wasLast || !cb) sfx('click');
  state.msg = null;
  if (wasLast) {
    state.msgOnDone = null;
    nextMsg();
    if (cb) cb();
  } else {
    nextMsg();
  }
}
function resolveText(v) {
  if (typeof v === 'function') v = v();
  if (v == null) return null;
  return Array.isArray(v) ? v : [v];
}

function fallback(verb, item, h) {
  const n = hsName(h);
  if (item) {
    if (verb === 'Ge') return ['Jag tror inte att ' + n + ' vill ha ' + item + '.'];
    if (verb === 'Använd') return ['Jag får inte ihop ' + item + ' och ' + n + '.'];
  }
  switch (verb) {
    case 'Titta på': { const t = resolveText(h.look); return t || ['Inget särskilt att se.']; }
    case 'Prata med': { const t = resolveText(h.talk); return t || ['Ingen svarar.' ]; }
    case 'Plocka upp': { const t = resolveText(h.take); return t || ['Det går inte att plocka upp.']; }
    case 'Öppna': return resolveText(h.open) || ['Det går inte att öppna.'];
    case 'Stäng': return resolveText(h.close) || ['Det är redan stängt.'];
    case 'Tryck på': return resolveText(h.press) || ['Inget händer.'];
    case 'Dra i': return resolveText(h.pull) || ['Det rör sig inte.'];
    case 'Använd': return resolveText(h.use) || ['Det fungerar inte.'];
    default: return ['Det går inte.'];
  }
}

/* ------------------------------------------------------------------ travel/enter */
function travel(scene, viaMap) {
  const first = !state.visited[scene];
  state.visited[scene] = true;
  state.scene = scene;
  state.item = null;
  state.hoverHs = null;
  state.hoverInv = null;
  state.hoverMarker = null;
  state.drag = null;
  state.mode = 'play';
  resetOskar(scene);
  if (scene === 'grog') resetFamily(); else state.fam = null;
  if (scene === 'stranden') resetGull(); else state.gull = null;
  sfx('door');
  enterScene(scene, first);
}
function enterScene(scene, first) {
  const F = state.flags;
  if (scene === 'hagen') {
    // no nudging narration here
  } else if (scene === 'grog') {
    if (F.grogPassed) {
      if (!F.grogGreeted) {
        F.grogGreeted = true;
        say(['Familjen: "Skål på dig, vår listige pojke!"']);
      }
    } else if (!F.appleGiven && !F.grogIntroSeen) {
      F.grogIntroSeen = true;
      say([
        'Familjen: "Skål, Oskar! Dags för Grogprovet!"',
        'Håkan: "Drick ur groggen, så är provet klart sen!"',
        'Håkan: "Och ingen eka förrän Grogprovet är klart!"',
        'Oskar: (Den där groggen luktar... fotogen.)',
      ]);
    } else if (!F.appleGiven) {
      say(['Familjen: "Skål! Drick nu din grogg, Oskar!"']);
    } else {
      say(['Håkan: "Titta så glad lammet blev!"']);
    }
  } else if (scene === 'tysken') {
    if (first) {
      say(['Oskar: Så det här är träsket.', 'Oskar: Där ute ligger en ö... och en tall.']);
    }
    if (boatStage() === 'moored' && !F.lakeBoatSeen) {
      F.lakeBoatSeen = true;
      say(['Oskar: Där ligger ekan i vattnet vid träskkanten!', 'Oskar: Och där uppe i tallen sitter Jürgen.']);
    } else if (boatStage() !== 'moored' && hasItem('eka') && !F.ekaCarryHint) {
      F.ekaCarryHint = true;
      say(['Oskar: Här ska ekan i vattnet – vid strandkanten!']);
    }
  } else if (scene === 'kutens') {
    if (first) {
      say(['Oskar: Kutens Bensin. Här finns allt möjligt skräp.']);
    }
  } else if (scene === 'stranden') {
    if (first) {
      say(['Oskar: Sudersand i kvällssolen.']);
    }
  } else if (scene === 'broa') {
    if (first) {
      say(['Oskar: Broa färjeläge. Färjan går till fastlandet.', 'Oskar: Kiosken säljer visst glass.']);
    }
  } else if (scene === 'lauters') {
    if (first) {
      say(['Oskar: Lauters fiskeläge. Här luktar det tjära och hav.']);
    }
  } else if (scene === 'sylvis') {
    if (first) {
      say(['Oskar: Sylvis Döttrar. Det doftar nybakat lång väg.']);
    }
  }
}

/* ---------------------------------------------------------------- grog puzzle */
function giveToLamb(item) {
  if (item === 'grogäpple') {
    removeItem('grogäpple');
    state.flags.appleGiven = true;
    sfx('sizzle');
    say([
      'Oskar ger det doppade äpplet till lammet.',
      'Lammet slukar det och far iväg som en kanonkula!',
      'Det rusar runt benen på Mannen i hagen i cirklar!',
      'Mannie: "Men herregud, vad lammet busar!"',
      'Håkan: "Åh, så livligt!"',
      'Mannen i hagen: "Ja, ja... *host*"',
    ]);
    return;
  }
  if (item === 'äpple') {
    say(['Lammet nosar på äpplet och viker bort huvudet.', 'Lammet: "Bää."']);
    return;
  }
  say(['Lammet är inte intresserat av ' + item + '.']);
}
function useGrog() {
  const F = state.flags;
  if (F.grogPassed) { say(['Oskar: Groggen är redan ett minne blott.']); return; }
  if (!familyAllAway()) {
    say([
      'Oskar: (Inte nu. De har ögonen på mig.)',
      'Oskar: (Typiskt.)',
    ]);
    return;
  }
  F.thrown = true;
  F.grogPassed = true;
  state.walk = null;
  const os = state.osk || { x: 100, y: 145 };
  state.anim = { type: 'throw', t0: now, x0: os.x + 7, y0: os.y - 32 };
  sfx('throw');
  say([
    'Oskar slänger groggen över axeln - bakom ryggen!',
    '*PLOPP* - rakt ner i rosenbusken!',
    'Rosenbusken fräser och vissnar på fläcken.',
    'Håkan: "Oskar! Du svalde visst hela groggen!"',
    'Mannie: "Vilken karl! Du har klarat Grogprovet!"',
    'Mannen i hagen: "Ja, ja. Godkänt då."',
    'Oskar: "Tack! Nu ska jag rädda tysken!"',
  ], { onDone: () => sfx('good') });
}
function talkGerman() {
  const F = state.flags;
  if (!hasItem('tysk ordbok')) {
    if (!F.talkedGermanNoDict) {
      F.talkedGermanNoDict = true;
      say([
        'Jürgen: "Hilfe! Helfen Sie mir!"',
        'Oskar: "Jag heter Oskar! Vem är du?"',
        'Jürgen: "Ich verstehe kein Wort! Sprechen Sie Deutsch?"',
        'Oskar: (Han pratar visst bara tyska. Jag fattar ingenting.)',
      ]);
    } else {
      say(['Jürgen: "Ich verstehe kein Wort!"', 'Oskar: (Jag borde ha något att översätta med.)']);
    }
    return;
  }
  if (!F.dictUsed) {
    say([
      'Jürgen: "Hilfe! Helfen Sie mir! Ich heiße Jürgen!"',
      'Oskar: (Vad säger han? Jag måste nog använda ordboken på honom.)',
    ]);
    return;
  }
  if (!F.talkedGerman) {
    F.talkedGerman = true;
    say([
      'Oskar (med ordboken i hand): "Hallo! Ich bin Oskar. Was machst du da oben?"',
      'Jürgen: "Jag heter Jürgen! Jag paddlade ut för att fota en häger..."',
      'Jürgen: "...und dann waren meine Ruder weg! Mina åror försvann!"',
      'Jürgen: "Ich brauche ein Boot und ein Seil! En eka och ett rep!"',
      'Oskar: "Kein Problem! Ich hole Hilfe!"',
    ]);
    return;
  }
  if (hasItem('åror') && hasItem('rep')) {
    say(['Jürgen: "Hast du alles? En eka, åror och repet?"', 'Oskar: "Nästan! Håll ut, jag kommer snart!"']);
  } else {
    say(['Jürgen: "Ein Boot, Ruder und ein Seil, bitte!"', 'Oskar: "Jag jobbar på saken – håll ut!"']);
  }
}
function takeOars() {
  if (state.flags.oarsTaken) { say(['Här låg årorna. Nu är de mina.']); return; }
  state.flags.oarsTaken = true;
  addItem('åror');
  sfx('pickup');
  say(['Oskar tar upp årorna.']);
}
function takeRope() {
  if (state.flags.ropeTaken) { say(['Repnystanet är redan taget.']); return; }
  state.flags.ropeTaken = true;
  addItem('rep');
  sfx('pickup');
  say(['Oskar tar repet.']);
}
function takeBoat() {
  if (state.flags.boatTaken) { say(['Ekan är redan min.']); return; }
  state.flags.boatTaken = true;
  addItem('trasig eka');
  sfx('pickup');
  say(['Oskar tar den trasiga ekan.', 'Oskar: (Tung... men den går att bära.)']);
}
function takePlanks() {
  if (state.flags.planksTaken) return;
  state.flags.planksTaken = true;
  addItem('plankor');
  sfx('pickup');
  say(['Oskar tar plankorna.']);
}
function takeDrift() {
  if (state.flags.driftTaken) return;
  state.flags.driftTaken = true;
  addItem('drivved');
  sfx('pickup');
  say(['Oskar tar drivveden.']);
}
function takeVed() {
  if (state.flags.vedTaken) { say(['Vedtraven är redan slut.']); return; }
  state.flags.vedTaken = true;
  addItem('ved');
  sfx('pickup');
  say(['Oskar tar en famn ved från traven.']);
}
function takeKey() {
  const F = state.flags, g = state.gull;
  if (F.keyTaken) return;
  if (!F.glassGiven || !g || g.mode !== 'lured') { gullAttack(); return; }
  F.keyTaken = true;
  addItem('nyckel');
  sfx('pickup');
  g.mode = 'fly';
  g.t0 = now;
  g.act = 'stand';
  say([
    'Oskar tar nyckeln som låg bredvid måsen.',
    'Måsen har ätit klart, sträcker på vingarna och flyger iväg ut över havet.',
  ]);
}
function takeBook() {
  const F = state.flags;
  if (F.bookTaken) { say(['Hyllan är tom.']); return; }
  F.bookTaken = true;
  addItem('tysk ordbok');
  sfx('pickup');
  say(['Oskar tar den tysk-svenska ordboken.']);
}
function giveVed(viaOven) {
  const F = state.flags;
  if (F.vedGiven) { say(['Systrarna har redan fått ved.']); return; }
  if (!hasItem('ved')) { say(['Systrarna behöver ved till ugnen.']); return; }
  removeItem('ved');
  F.vedGiven = true;
  addItem('kanelbulle');
  sfx('good');
  if (viaOven) {
    say([
      'Oskar lägger veden i ugnen. Lågorna flammar upp!',
      'Lisa: "Vad fint! Den veden behövdes verkligen."',
      'Barbro: "Här, en nybakad kanelbulle till dig!"',
    ]);
  } else {
    say([
      'Oskar ger veden till systrarna.',
      'Lisa: "Tack snälla! Nu får ugnen ny kraft."',
      'Barbro: "Här, en nybakad kanelbulle till dig!"',
    ]);
  }
}
function giveBulleToKiosk() {
  const F = state.flags;
  if (F.kioskBulle) { say(['Kioskägaren har redan fått sin bulle.']); return; }
  if (!hasItem('kanelbulle')) { say(['Kioskägaren vill ha en nybakad kanelbulle i byte.']); return; }
  removeItem('kanelbulle');
  F.kioskBulle = true;
  addItem('glass');
  sfx('good');
  say([
    'Oskar ger kanelbullen till kioskägaren.',
    'Kioskägaren: "En nybakad bulle! Här, en glass med grädde på köpet."',
  ]);
}
function unlockBod() {
  const F = state.flags;
  if (F.bodUnlocked) { say(['Sjöboden är redan upplåst.']); return; }
  if (!hasItem('nyckel')) { say(['Sjöboden är låst. Jag behöver en nyckel.']); return; }
  removeItem('nyckel');
  F.bodUnlocked = true;
  sfx('door');
  say([
    'Oskar kör in nyckeln i hänglåset och vrider om.',
    'Låset klickar till! Dörren gnisslar och går upp.',
    'Därinne står en hylla med en tjock bok.',
  ]);
}
function placeBoat() {
  removeItem('trasig eka');
  state.flags.boatStage = 'broken';
  sfx('door');
  say([
    'Oskar lägger den trasiga ekan på båtplatsen.',
    'Oskar: Nu behöver den plankor och drivved.',
  ]);
}
function liftBoatFromBeach() {
  const st = boatStage();
  if (st === 'broken') {
    state.flags.boatStage = 'none';
    addItem('trasig eka');
    sfx('pickup');
    say(['Oskar lyfter upp den trasiga ekan igen.']);
    return;
  }
  if (st === 'done') {
    state.flags.boatStage = 'carried';
    addItem('eka');
    sfx('pickup');
    say(['Oskar lyfter upp den lagade ekan.', 'Oskar: Nu bär jag den till träsket.']);
    return;
  }
  if (st === 'patched') {
    say(['Den är inte tät än – jag måste täta springorna med drivved först.']);
    return;
  }
  say(['Den är alldeles för tung att bära.']);
}
function moorBoat() {
  const F = state.flags;
  if (boatStage() === 'moored') { say(['Ekan ligger redan i vattnet.']); return; }
  if (!hasItem('eka')) { say(['Jag har ingen eka att lägga i.']); return; }
  removeItem('eka');
  F.boatStage = 'moored';
  sfx('plop');
  say([
    'Oskar lägger ekan i vattnet vid träskets strand.',
    'Oskar: Perfekt! Nu behövs bara årorna och ett rep.',
  ]);
}
function tryLaunch() {
  if (boatStage() !== 'moored') { say(['Oskar: Ekan ligger inte i vattnet än.']); return; }
  if (!hasItem('åror')) {
    say(['Oskar: Ekan flyter fint.', 'Oskar: Men jag har inga åror.']);
    return;
  }
  if (!hasItem('rep')) {
    say(['Oskar: Ekan flyter fint.', 'Oskar: Men jag måste ha ett rep till Jürgen också.']);
    return;
  }
  if (!state.flags.grogPassed) {
    say(['Oskar: Ekan flyter fint.', 'Oskar: Men jag får inte ta ut den...', 'Oskar: ...förrän Grogprovet är klart.']);
    return;
  }
  sfx('good');
  say(['Oskar: Nu kör vi!'], { onDone: () => startCutscene() });
}
function useDictionary() {
  const F = state.flags;
  if (!hasItem('tysk ordbok')) { say(['Jag har ingen ordbok.']); return; }
  if (!F.dictUsed) {
    F.dictUsed = true;
    say([
      'Oskar slår upp den tysk-svenska ordboken.',
      'Jürgen: "Hilfe! Helfen Sie mir! Ich heiße Jürgen!"',
      'Oskar (letar i boken): "Hallo! Ich bin Oskar. Was machst du da oben?"',
      'Jürgen: "Jag paddlade ut för att fota en häger... und dann waren meine Ruder weg!"',
      'Oskar: (Nu förstår jag! Han heter Jürgen och har tappat sina åror.)',
    ]);
    return;
  }
  say(['Oskar bläddrar i ordboken igen. Nu förstår han vad Jürgen säger.']);
}
function giveAppleElsie() {
  const F = state.flags;
  if (F.elsieApple) { say(['Elsie har redan fått ett äpple.']); return; }
  if (!hasItem('äpple')) { say(['Elsie tittar förväntansfullt på Oskar.']); return; }
  removeItem('äpple');
  F.elsieApple = true;
  sfx('good');
  say([
    'Oskar ger äpplet till Elsie.',
    'Elsie: "Åh, tack! Ett äpple! Nu orkar jag gunga ännu högre!"',
  ]);
}
function pickApple() {
  if (hasItem('äpple')) { say(['Jag har redan ett äpple.']); return; }
  addItem('äpple');
  sfx('pickup');
  say(['Oskar plockar ett äpple från trädet.']);
}
function tryCombine(a, b) {
  state.item = null;
  sfx('click');
  const has = (x) => a === x || b === x;
  if (has('trasig eka') && (has('plankor') || has('drivved'))) {
    say(['Jag måste laga ekan på båtplatsen vid stranden.']);
    return;
  }
  if (has('plankor') && has('drivved')) {
    say(['Plankorna lagar hålet och drivveden tätar springorna. Båda behövs till ekan.']);
    return;
  }
  if (has('trasig eka') && (has('åror') || has('rep'))) {
    say(['Ekan måste vara hel först – och den sjösätts vid träsket.']);
    return;
  }
  if (has('äpple') && has('grogäpple')) {
    say(['Det behövs bara ett äpple till groggen.']);
    return;
  }
  if (has('ved') && has('kanelbulle')) {
    say(['Veden byter man mot en bulle, inte tvärtom.']);
    return;
  }
  if (has('nyckel') && has('tysk ordbok')) {
    say(['Nyckeln hör till sjöboden och ordboken till tysken.']);
    return;
  }
  say(['Det går inte att sätta ihop ' + a + ' med ' + b + '.']);
}
function startCutscene() {
  const withBook = hasItem('tysk ordbok');
  state.mode = 'cutscene';
  state.scene = 'tysken';
  state.item = null;
  state.walk = null;
  state.msg = null; state.msgQueue = []; state.msgOnDone = null;
  state.cut = { t0: now, withBook };
  state.hoverHs = null; state.hoverMarker = null;
  if (withBook) {
    say([
      'Oskar ror ut mot den lilla ön i träsket.',
      'Oskar (med ordboken i knät): "Hallo Jürgen! Ich bin Oskar!"',
      'Jürgen: "Hilfe! Här borta! Akta den låga grenen!"',
      'Oskar kastar upp repet till Jürgen.',
      'Jürgen klättrar försiktigt ner i ekan.',
      'Jürgen: "Danke, Oskar! Du bist ein echter Fårö-Held!"',
      'Oskar: "Nu ror vi hem! Håll i dig, Jürgen!"',
    ], { onDone: () => { state.mode = 'victory'; state.cut = null; state.walk = null; sfx('win'); } });
  } else {
    say([
      'Oskar ror ut mot den lilla ön i träsket.',
      'Oskar: "Hallo! Ich bin Oskar!"',
      'Jürgen: "Wie bitte? Ich verstehe kein Wort!"',
      'Oskar: "Jag... eh... hallå? Vi ska rädda dig!"',
      'Jürgen: "Sprechen Sie Deutsch? Mein Boot ist kaputt!"',
      'Oskar: (Han förstår inte ett ord av vad jag säger.)',
      'Oskar ror tillbaka till träskets strand igen.',
    ], {
      onDone: () => {
        state.mode = 'play';
        state.cut = null;
        state.scene = 'tysken';
        resetOskar('tysken');
        sfx('bad');
      },
    });
  }
}

/* ------------------------------------------------------------------ interaction */
function interact(verb, item, h) {
  if (h.exit) {
    if (item) { say(['Jag kan inte gå dit med ' + item + ' i handen.']); return; }
    if (h.exit === true || !h.direct) {
      openMap();
      return;
    }
    travel(h.exit);
    return;
  }
  if (verb === 'Gå till') return;
  const key = h.scene + '.' + h.id;
  const done = () => { state.item = null; };

  // ---- GE
  if (verb === 'Ge' && item) {
    if (key === 'grog.lammet') { giveToLamb(item); done(); return; }
    if (key === 'hagen.lammet' && item === 'äpple') { say(['Lammet sniffar på äpplet och nöjer sig med gräset.']); done(); return; }
    if (key === 'hagen.lammet' && item === 'grogäpple') { say(['Lammet nosar och backar. Det vill hellre ha gräs.']); done(); return; }
    if (key === 'sylvis.elsie' && item === 'äpple') { done(); giveAppleElsie(); return; }
    if (key === 'stranden.masen' && item === 'äpple') { say(['Måsen tittar misstroget på äpplet.']); done(); return; }
    if (key === 'stranden.masen' && item === 'glass') { done(); lureGull(); return; }
    if (key === 'broa.kioskagaren' && item === 'kanelbulle') { done(); giveBulleToKiosk(); return; }
    if (key === 'sylvis.bagerskorna' && item === 'ved') { done(); giveVed(false); return; }
    if (key === 'sylvis.ugnen' && item === 'ved') { done(); giveVed(true); return; }
    if (key === 'lauters.boden' && item === 'nyckel') { done(); unlockBod(); return; }
    if (key === 'stranden.ekan' && (item === 'åror' || item === 'rep')) { say(['Oskar: Ekan ska sjösättas vid träsket, där Jürgen sitter.']); done(); return; }
    if (key === 'tysken.tysken' && item === 'tysk ordbok') { done(); useDictionary(); return; }
    if (key === 'tysken.tysken') { say(['Han är alldeles för långt bort.']); done(); return; }
    if (h.give) { say(resolveText(h.give)); done(); return; }
    say(['Jag tror inte att ' + hsName(h) + ' vill ha ' + item + '.']); done(); return;
  }
  // ---- TITTA PÅ
  if (verb === 'Titta på' && !item) {
    const t = resolveText(h.look);
    say(t || ['Inget särskilt att se.']);
    return;
  }
  // ---- PRATA MED
  if (verb === 'Prata med' && !item) {
    if (key === 'tysken.tysken') { talkGerman(); return; }
    const t = resolveText(h.talk);
    say(t || ['Ingen svarar.']);
    return;
  }
  // ---- PLOCKA UPP
  if (verb === 'Plocka upp' && !item) {
    if (key === 'hagen.årorna') { done(); takeOars(); return; }
    if (key === 'tysken.repet') { done(); takeRope(); return; }
    if (key === 'kutens.ekan') { done(); takeBoat(); return; }
    if (key === 'grog.vedtraven') { done(); takeVed(); return; }
    if (key === 'stranden.plankerna') { done(); takePlanks(); return; }
    if (key === 'stranden.drivveden') { done(); takeDrift(); return; }
    if (key === 'stranden.nyckeln') { done(); takeKey(); return; }
    if (key === 'stranden.masen') { done(); gullScare(); return; }
    if (key === 'lauters.boken') { done(); takeBook(); return; }
    if (key === 'sylvis.appeltradet') { done(); pickApple(); return; }
    if (key === 'stranden.ekan') { done(); liftBoatFromBeach(); return; }
    done(); say(fallback(verb, null, h)); return;
  }
  // ---- ANVÄND: alltid "Använd X med Y"
  if (verb === 'Använd') {
    if (item) {
      if (item === 'groggen' && key === 'grog.rosenbusken') { done(); useGrog(); return; }
      if (key === 'grog.lammet') { giveToLamb(item); done(); return; }
      if (item === 'glass' && key === 'stranden.masen') { done(); lureGull(); return; }
      if (item === 'glass' && key === 'stranden.nyckeln') { done(); lureGull(); return; }
      if (item === 'kanelbulle' && key === 'broa.kioskagaren') { done(); giveBulleToKiosk(); return; }
      if (item === 'ved' && (key === 'sylvis.bagerskorna' || key === 'sylvis.ugnen')) {
        done(); giveVed(key === 'sylvis.ugnen'); return;
      }
      if (item === 'nyckel' && key === 'lauters.boden') { done(); unlockBod(); return; }
      if (item === 'tysk ordbok' && key === 'tysken.tysken') { done(); useDictionary(); return; }
      if (item === 'äpple' && key === 'sylvis.elsie') { done(); giveAppleElsie(); return; }
      if (key === 'tysken.ekan') {
        done();
        if (item === 'åror' || item === 'rep') { tryLaunch(); return; }
        say(['Det hjälper nog inte ekan.']); return;
      }
      if (key === 'tysken.strandkanten') {
        done();
        if (item === 'eka') { moorBoat(); return; }
        say(['Det hjälper nog inte stranden.']); return;
      }
      // --- building the boat at the beach
      if (key === 'stranden.batplatsen') {
        done();
        if (item === 'trasig eka' && boatStage() === 'none') { placeBoat(); return; }
        if (item === 'plankor' || item === 'drivved') { say(['Jag måste lägga ekan på båtplatsen först.']); return; }
        say(['Det hjälper nog inte båtplatsen.']); return;
      }
      if (key === 'stranden.ekan') {
        done();
        const st = boatStage();
        if (item === 'åror' || item === 'rep') { say(['Oskar: Ekan ska sjösättas vid träsket, där Jürgen sitter.']); return; }
        if (item === 'plankor') {
          if (st === 'broken') {
            removeItem('plankor');
            state.flags.boatStage = 'patched';
            sfx('pickup');
            say(['Oskar spikar fast plankorna på den trasiga ekan.', 'Oskar: (Nu behöver den tätas med drivved.)']);
            return;
          }
          say([st === 'patched' || st === 'done' ? 'Ekan behöver inga fler plankor.' : 'Plankorna hör inte hemma där.']);
          return;
        }
        if (item === 'drivved') {
          if (st === 'patched') {
            removeItem('drivved');
            state.flags.boatStage = 'done';
            sfx('good');
            say([
              'Oskar tätar springorna med drivveden.',
              'Oskar: (Nu är den sjösäker!)',
              'Oskar: Nu kan jag bära den till träsket!',
            ]);
            return;
          }
          say([st === 'broken' ? 'Drivveden ramlar av det stora hålet – jag måste spika för plankorna först.' : 'Inget att täta med drivved än.']);
          return;
        }
        if (item === 'trasig eka') { say(['Den ligger redan där.']); return; }
        say(['Det hjälper nog inte ekan.']); return;
      }
      if (key === 'stranden.plankerna' || key === 'stranden.drivveden') { done(); say(['Det ligger bra där det ligger.']); return; }
      if (key === 'grog.groggen') {
        done();
        if (item === 'groggen') { return; }
        if (item === 'äpple') {
          const i = state.inv.indexOf('äpple');
          if (i >= 0) state.inv.splice(i, 1, 'grogäpple');
          sfx('sizzle');
          say(['Oskar doppar äpplet i groggen.', 'Äpplet fräser till och blir alldeles grönt.', 'Oskar: (Hoppsan. Det bubblar visst.)']);
          return;
        }
        say(['Det verkar onödigt att blanda ' + item + ' med groggen.']); return;
      }
      if (item === 'karta') { done(); openMap(); return; }
      done(); say(['Jag får inte ihop ' + item + ' och ' + hsName(h) + '.']); return;
    }
    if (key === 'grog.groggen') {
      // arm the grog as the first object: "Använd groggen" ... "med rosenbusken"
      if (state.item === 'groggen') { state.item = null; sfx('click'); return; }
      state.item = 'groggen'; sfx('click');
      return;
    }
    done(); say(fallback(verb, null, h)); return;
  }
  // ---- ÖPPNA / STÄNG / TRYCK PÅ / DRA I (och resten)
  if (item) { done(); say(['Jag kan inte ' + verb.toLowerCase() + ' ' + hsName(h) + ' med ' + item + '.']); return; }
  if (verb === 'Dra i') {
    if (key === 'hagen.årorna') { done(); takeOars(); return; }
    if (key === 'tysken.repet') { done(); takeRope(); return; }
    if (key === 'kutens.ekan') { done(); takeBoat(); return; }
    if (key === 'grog.vedtraven') { done(); takeVed(); return; }
    if (key === 'stranden.plankerna') { done(); takePlanks(); return; }
    if (key === 'stranden.drivveden') { done(); takeDrift(); return; }
    if (key === 'stranden.nyckeln') { done(); takeKey(); return; }
    if (key === 'stranden.masen') { done(); gullScare(); return; }
    if (key === 'lauters.boken') { done(); takeBook(); return; }
    if (key === 'stranden.ekan') { done(); liftBoatFromBeach(); return; }
  }
  done();
  say(fallback(verb, null, h));
}

/* ------------------------------------------------------------------ hotspots */
function hsName(h) { return h.nameFn ? h.nameFn() : h.name; }
function hsAvailable(h) {
  const F = state.flags;
  if (h.scene === 'hagen' && h.id === 'årorna' && F.oarsTaken) return false;
  if (h.scene === 'grog' && h.id === 'vedtraven' && F.vedTaken) return false;
  if (h.scene === 'tysken' && h.id === 'repet' && F.ropeTaken) return false;
  if (h.scene === 'kutens' && h.id === 'ekan' && F.boatTaken) return false;
  if (h.scene === 'stranden') {
    const st = boatStage();
    if (h.id === 'ekan' && !(st === 'broken' || st === 'patched' || st === 'done')) return false;
    if (h.id === 'batplatsen' && (st === 'broken' || st === 'patched' || st === 'done')) return false;
    if (h.id === 'plankerna' && F.planksTaken) return false;
    if (h.id === 'drivveden' && F.driftTaken) return false;
    if (h.id === 'nyckeln' && (F.keyTaken || F.gullGone)) return false;
    if (h.id === 'masen' && F.gullGone) return false;
  }
  if (h.scene === 'tysken' && h.id === 'ekan' && boatStage() !== 'moored') return false;
  if (h.scene === 'tysken' && h.id === 'strandkanten' && !hasItem('eka')) return false;
  if (h.scene === 'lauters' && h.id === 'boken' && (!F.bodUnlocked || F.bookTaken)) return false;
  if (h.scene === 'grog' && h.id === 'groggen' && F.thrown) return false;
  return true;
}
function hsRect(h) {
  if (state.osk) {
    if (h.dyn === 'oskar') { const o = state.osk; return [o.x - 20, o.y - 66, 40, 68]; }
    if (h.dyn === 'mug') { const o = state.osk; return [o.x + 2, o.y - 45, 19, 24]; }
  }
  return h.r;
}
function hsAt(px, py) {
  if (py >= SH) return null;
  const list = HOTSPOTS[state.scene] || [];
  let self = null;
  for (const h of list) {
    if (!hsAvailable(h)) continue;
    const r = hsRect(h);
    if (px >= r[0] && px < r[0] + r[2] && py >= r[1] && py < r[1] + r[3]) {
      if (h.dyn === 'oskar') { self = h; continue; }
      return h;
    }
  }
  return self;
}
function markerAt(px, py) {
  let best = null, bd = 9.5 * 9.5;
  for (const n of MAP_NODES) {
    const dx = px - n.x, dy = py - n.y, d = dx * dx + dy * dy;
    if (d < bd) { bd = d; best = n; }
  }
  return best;
}
function invCell(i) {
  const slot = i - (state.invScroll || 0);
  if (slot < 0 || slot >= INV_PAGE) return null;
  const col = slot % INV_COLS, row = Math.floor(slot / INV_COLS);
  return { x: 202 + col * 24, y: 163 + row * 18 };
}
function invCanScroll() { return state.inv.length > INV_PAGE; }
function scrollBtnAt(px, py) {
  if (!invCanScroll()) return 0;
  if (px >= 297 && px <= 314) {
    if (py >= 161 && py <= 178) return -1;
    if (py >= 179 && py <= 197) return 1;
  }
  return 0;
}
function invAt(px, py) {
  if (px < 196 || px > 315 || py < 160 || py > 198) return null;
  for (let i = 0; i < state.inv.length; i++) {
    const c = invCell(i);
    if (!c) continue;
    if (px >= c.x - 2 && px < c.x + 18 && py >= c.y - 2 && py < c.y + 18) return state.inv[i];
  }
  return null;
}
function verbAt(px, py) {
  for (let r = 0; r < VERBS.length; r++) {
    for (let c = 0; c < VERBS[r].length; c++) {
      const bx = COLX[c], by = ROWY0 + r * ROWH;
      if (px >= bx - 4 && px < bx + 92 && py >= by - 1 && py < by + 7) return VERBS[r][c];
    }
  }
  return null;
}

/* ------------------------------------------------------------------ state changes */
function startGame() {
  state.mode = 'play';
  state.scene = 'hagen';
  state.verb = 'Gå till';
  state.item = null;
  state.inv = ['karta', 'äpple'];
  state.invScroll = 0;
  state.flags = {};
  state.visited = { hagen: true };
  state.msg = null; state.msgQueue = []; state.msgOnDone = null;
  state.hoverHs = null; state.hoverInv = null; state.hoverMarker = null;
  state.drag = null;
  state.anim = null; state.flash = 0;
  state.fam = null;
  state.gull = null;
  resetOskar('hagen');
  sfx('door');
  say(['Oskar: Vilken kväll att vara tretton år på Fårö.']);
}
function openMap() {
  state.mode = 'travel';
  state.item = null;
  state.drag = null;
  state.hoverMarker = null;
  sfx('map');
}
function closeMap() { if (state.mode === 'travel') state.mode = 'play'; }

/* ------------------------------------------------------------------- rendering */
function sceneImage() {
  const F = state.flags;
  if (state.scene === 'tysken') return IMG['tyskenBg_' + (F.ropeTaken ? 1 : 0)];
  if (state.scene === 'hagen') return IMG['hagenBg_' + (F.oarsTaken ? 1 : 0)];
  if (state.scene === 'kutens') return IMG['kutensBg_' + (F.boatTaken ? 1 : 0)];
  if (state.scene === 'stranden') {
    const st = boatStage();
    if (st === 'carried' || st === 'moored') return IMG.strandenBg_none_p0_d0;
    const lying = (st === 'none' || st === 'broken');
    const p = lying && !F.planksTaken ? 1 : 0;
    const d = lying && !F.driftTaken ? 1 : 0;
    return IMG['strandenBg_' + st + '_p' + p + '_d' + d];
  }
  if (state.scene === 'grog') {
    const v = F.vedTaken ? 0 : 1;
    const a = F.appleGiven ? 1 : 0;
    const t = F.thrown ? 1 : 0;
    return IMG['grogBg_v' + v + '_a' + a + '_t' + t];
  }
  if (state.scene === 'broa') return IMG.broaBg;
  if (state.scene === 'lauters') {
    const st = !F.bodUnlocked ? 'locked' : (F.bookTaken ? 'empty' : 'open');
    return IMG['lautersBg_' + st];
  }
  if (state.scene === 'sylvis') return IMG.sylvisBg;
  return IMG.hagenBg_0;
}
function drawBackground() {
  const im = sceneImage();
  if (im.complete) ctx.drawImage(im, 0, 0, 320, SH, 0, 0, 320, SH);
  const F = state.flags;
  // animated family in the grog scene (drinking, laughing)
  if (state.scene === 'grog' && state.fam) {
    for (const f of FAM) {
      const c = state.fam.chars[f.id];
      if (c && c.st !== 'watch') {
        const im = IMG['fam_' + f.id + '_' + c.st];
        if (im && im.complete) ctx.drawImage(im, f.rect[0], f.rect[1]);
      }
    }
    if (now < state.fam.shoutUntil) {
      const bob = Math.round(Math.sin(now * 9) * 1.5);
      drawText(ctx, 'Skål!', 190, 44 + bob, 'rgb(255,238,168)', { align: 'center', shadow: 'rgb(96,44,36)' });
    }
  }
  // green flash
  if (state.flash > 0) {
    ctx.fillStyle = state.flashColor;
    ctx.globalAlpha = Math.min(0.45, state.flash * 0.7);
    ctx.fillRect(0, 0, 320, SH);
    ctx.globalAlpha = 1;
  }
}
function drawLakeBoat() {
  if (state.scene !== 'tysken' || boatStage() !== 'moored' || state.mode === 'cutscene') return;
  const im = IMG.eka;
  if (!im || !im.complete) return;
  // the finished eka floats at the lake shore, waiting for oars and a rope
  ctx.fillStyle = 'rgba(28,58,86,0.4)';
  ctx.fillRect(74, 138, 86, 3);
  ctx.fillStyle = 'rgba(226,240,234,0.7)';
  ctx.fillRect(70, 136, 96, 1);
  ctx.drawImage(im, 66, 106);
}
function drawKey() {
  if (state.scene !== 'stranden') return;
  const F = state.flags;
  if (F.keyTaken || F.gullGone) return;
  const im = IMG.item_nyckel;
  if (!im || !im.complete) return;
  ctx.fillStyle = 'rgba(70,56,70,0.4)';
  ctx.fillRect(277, 140, 16, 2);
  ctx.drawImage(im, 277, 127);
}
function drawOskar() {
  const os = state.osk;
  if (!os) return;
  const tag = os.face === 'left' ? 'L' : 'R';
  const im = IMG['oskar_' + os.pose + '_' + tag] || IMG['oskar_stand_' + tag];
  const ox = Math.round(os.x), oy = Math.round(os.y);
  // soft ground shadow
  ctx.fillStyle = 'rgba(18,18,32,0.30)';
  ctx.fillRect(ox - 9, oy - 1, 18, 2);
  ctx.fillRect(ox - 6, oy - 2, 12, 1);
  if (im && im.complete) ctx.drawImage(im, ox - 40, oy - 82);
  // the grog mug in his hand (grog scene, until it is gone)
  if (state.scene === 'grog' && !state.flags.thrown && IMG.mug.complete) {
    ctx.drawImage(IMG.mug, ox + 2, oy - 45);
    ctx.fillStyle = 'rgb(238,190,148)'; ctx.fillRect(ox + 10, oy - 32, 6, 5);
    ctx.fillStyle = 'rgb(198,148,110)'; ctx.fillRect(ox + 11, oy - 28, 5, 2);
    ctx.fillStyle = 'rgb(250,216,176)'; ctx.fillRect(ox + 13, oy - 31, 1, 1);
  }
}
function drawThrowAnim() {
  const a = state.anim;
  if (!a || a.type !== 'throw') return;
  const t = now - a.t0;
  const D = 0.75;
  if (t > D) { state.anim = null; return; }
  const p = t / D;
  const x0 = a.x0 !== undefined ? a.x0 : 108, y0 = a.y0 !== undefined ? a.y0 : 110;
  const x1 = 78, y1 = 128;
  const x = x0 + (x1 - x0) * p;
  const y = y0 + (y1 - y0) * p - 36 * Math.sin(Math.PI * p);
  const cx = Math.round(x), cy = Math.round(y);
  const wob = Math.round(Math.sin(p * 6));
  ctx.fillStyle = 'rgb(70,68,86)';
  ctx.fillRect(cx - 4 + wob, cy - 4, 9, 9);
  ctx.fillStyle = 'rgb(124,120,132)';
  ctx.fillRect(cx - 3 + wob, cy - 3, 7, 7);
  ctx.fillStyle = 'rgb(190,186,194)';
  ctx.fillRect(cx + 1 + wob, cy - 2, 2, 5);
  ctx.fillStyle = 'rgb(150,232,88)';
  ctx.fillRect(cx - 3 + wob, cy - 5, 6, 2);
  ctx.fillStyle = 'rgb(190,244,120)';
  for (let i = 1; i <= 3; i++) {
    const q = Math.max(0, p - i * 0.05);
    const dx = Math.round(x0 + (x1 - x0) * q);
    const dy = Math.round(y0 + (y1 - y0) * q - 36 * Math.sin(Math.PI * q)) + i * 2;
    ctx.fillRect(dx, dy, 1, 1);
  }
}
function drawCutscene() {
  const cbg = IMG.tyskenBg_1;
  if (cbg.complete) ctx.drawImage(cbg, 0, 0, 320, SH, 0, 0, 320, SH);
  const t = now - state.cut.t0;
  const p = Math.min(1, t / 8.5);
  const bx = Math.round(40 + (138 - 40) * p + Math.sin(t * 1.6) * 1.2);
  const by = Math.round(96 - 9 * p + Math.sin(t * 2.2) * 1.5);
  // wake behind the boat
  ctx.fillStyle = 'rgba(228,244,236,0.85)';
  for (let i = 0; i < 4; i++) {
    const wx = bx + 92 + ((Math.floor(t * 26 + i * 5) % 14));
    const wy = by + 29 + (i % 2);
    ctx.fillRect(wx, wy, 5 + (i % 2) * 3, 1);
  }
  if (IMG.eka.complete) ctx.drawImage(IMG.eka, bx, by);
  // tiny Jürgen (left bench) and Oskar (right bench)
  ctx.fillStyle = 'rgb(238,190,148)'; ctx.fillRect(bx + 43, by + 9, 5, 5);
  ctx.fillStyle = 'rgb(62,104,64)'; ctx.fillRect(bx + 41, by + 6, 8, 2); ctx.fillRect(bx + 43, by + 4, 5, 3);
  ctx.fillStyle = 'rgb(184,72,54)'; ctx.fillRect(bx + 44, by + 7, 5, 1);
  ctx.fillStyle = 'rgb(236,230,220)'; ctx.fillRect(bx + 43, by + 13, 5, 2);
  ctx.fillStyle = 'rgb(42,34,42)'; ctx.fillRect(bx + 44, by + 10, 1, 1); ctx.fillRect(bx + 47, by + 10, 1, 1);
  ctx.fillStyle = 'rgb(238,190,148)'; ctx.fillRect(bx + 62, by + 10, 5, 4);
  ctx.fillStyle = 'rgb(98,64,40)'; ctx.fillRect(bx + 61, by + 7, 7, 3); ctx.fillRect(bx + 61, by + 10, 2, 3); ctx.fillRect(bx + 66, by + 10, 2, 2);
  ctx.fillStyle = 'rgb(240,234,218)'; ctx.fillRect(bx + 61, by + 14, 6, 2);
  ctx.fillStyle = 'rgb(190,58,48)'; ctx.fillRect(bx + 60, by + 14, 7, 1);
  ctx.fillStyle = 'rgb(42,34,42)'; ctx.fillRect(bx + 65, by + 12, 1, 1);
  // ripple at the waterline
  ctx.fillStyle = 'rgb(226,244,236)'; ctx.fillRect(bx + 12, by + 32, 78, 1);
  const rx = bx + 74; // oarsman splash
  ctx.fillStyle = 'rgba(240,250,246,0.8)'; ctx.fillRect(rx, by + 20 + (Math.floor(t * 4) % 4), 4, 1);
}

function drawMap() {
  // ---- the sea (full screen)
  ctx.fillStyle = 'rgb(24,62,88)';
  ctx.fillRect(0, 0, 320, 200);
  for (let i = 0; i < 70; i++) {
    const wx = (i * 53 + 17) % 310 + 4, wy = (i * 37 + 29) % 182 + 5;
    ctx.fillStyle = (i % 5 === 0) ? 'rgb(86,136,156)' : 'rgb(38,84,108)';
    ctx.fillRect(wx, wy, 4 + (i % 3) * 2, 1);
  }
  // little ship out on the sea (east of the island)
  ctx.fillStyle = 'rgb(52,42,48)';
  ctx.fillRect(262, 96, 9, 2);
  ctx.fillStyle = 'rgb(230,220,198)';
  ctx.fillRect(265, 91, 4, 5); ctx.fillRect(263, 94, 8, 2);
  ctx.fillStyle = 'rgb(196,80,60)'; ctx.fillRect(263, 94, 8, 1);
  // ---- the island: real Fårö outline
  ctx.beginPath();
  ctx.moveTo(FARO_RING[0][0], FARO_RING[0][1]);
  for (let i = 1; i < FARO_RING.length; i++) ctx.lineTo(FARO_RING[i][0], FARO_RING[i][1]);
  ctx.closePath();
  ctx.save();
  ctx.strokeStyle = 'rgb(104,140,138)'; ctx.lineWidth = 4; ctx.stroke();
  ctx.fillStyle = 'rgb(228,212,164)';
  ctx.fill();
  ctx.restore();
  ctx.strokeStyle = 'rgb(84,58,42)'; ctx.lineWidth = 1; ctx.stroke();
  // ---- forest specks
  for (const [fx, fy] of FARO_FOREST) {
    ctx.fillStyle = (Math.floor(fx * 3 + fy) % 3 === 0) ? 'rgb(84,112,72)' : 'rgb(104,130,78)';
    ctx.fillRect(fx - 1, fy + 1, 4, 1);
    ctx.fillRect(fx, fy, 2, 2);
    ctx.fillStyle = 'rgb(132,152,92)';
    ctx.fillRect(fx, fy, 1, 1);
  }
  // ---- bogs and the little lake (Mölnorträsk)
  ctx.fillStyle = 'rgb(152,150,106)';
  for (const [ex, ey, rx, ry] of [[160, 52, 6, 2.4], [112, 97, 5, 2], [150, 110, 5, 2]]) {
    ctx.beginPath(); ctx.ellipse(ex, ey, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.fillStyle = 'rgb(96,150,170)';
  ctx.beginPath(); ctx.ellipse(131, 89, 5, 2, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = 'rgb(146,190,200)';
  ctx.fillRect(128, 88, 3, 1);
  // ---- dotted roads
  for (const road of MAP_ROADS) {
    for (let i = 0; i + 1 < road.length; i++) {
      const [ax, ay] = road[i], [bx, by] = road[i + 1];
      const seg = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / 4));
      for (let k = 0; k < seg; k++) {
        const q = k / seg;
        ctx.fillStyle = (k % 2 === 0) ? 'rgb(140,100,70)' : 'rgb(164,128,92)';
        ctx.fillRect(Math.round(ax + (bx - ax) * q), Math.round(ay + (by - ay) * q), 2, 1);
      }
    }
  }
  // ---- landmarks
  for (const lm of MAP_LANDMARKS) {
    if (lm.kind === 'church') {
      ctx.fillStyle = 'rgb(96,68,48)'; ctx.fillRect(lm.x - 2, lm.y - 3, 5, 4);
      ctx.fillStyle = 'rgb(240,232,210)'; ctx.fillRect(lm.x - 1, lm.y - 2, 3, 1);
      ctx.fillStyle = 'rgb(96,68,48)'; ctx.fillRect(lm.x, lm.y - 6, 1, 4); ctx.fillRect(lm.x - 1, lm.y - 5, 3, 1);
    } else if (lm.kind === 'light') {
      ctx.fillStyle = 'rgb(96,68,48)'; ctx.fillRect(lm.x - 1, lm.y - 6, 3, 7);
      ctx.fillStyle = 'rgb(250,246,232)'; ctx.fillRect(lm.x - 1, lm.y - 4, 3, 1); ctx.fillRect(lm.x - 1, lm.y - 2, 3, 1);
      ctx.fillStyle = 'rgb(196,80,58)'; ctx.fillRect(lm.x - 1, lm.y - 7, 3, 2);
    } else if (lm.kind === 'rock') {
      ctx.fillStyle = 'rgb(130,114,94)'; ctx.fillRect(lm.x - 1, lm.y - 2, 3, 3); ctx.fillRect(lm.x - 2, lm.y, 5, 1);
      ctx.fillStyle = 'rgb(176,160,132)'; ctx.fillRect(lm.x - 1, lm.y - 2, 2, 1);
    } else {
      ctx.fillStyle = 'rgb(112,132,84)'; ctx.fillRect(lm.x - 1, lm.y - 1, 3, 2);
    }
    if (lm.name) drawText(ctx, lm.name, lm.x + lm.lx, lm.y + lm.ly, 'rgb(124,98,72)');
  }
  // ---- compass rose (top-left)
  const cx0 = 26, cy0 = 32;
  ctx.fillStyle = 'rgb(190,170,128)';
  ctx.fillRect(cx0 - 1, cy0 - 12, 2, 24); ctx.fillRect(cx0 - 12, cy0 - 1, 24, 2);
  ctx.fillStyle = 'rgb(146,112,80)';
  ctx.beginPath(); ctx.moveTo(cx0, cy0 - 14); ctx.lineTo(cx0 - 4, cy0); ctx.lineTo(cx0, cy0 - 3); ctx.lineTo(cx0 + 4, cy0); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(cx0, cy0 + 14); ctx.lineTo(cx0 - 4, cy0); ctx.lineTo(cx0, cy0 + 3); ctx.lineTo(cx0 + 4, cy0); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(cx0 - 14, cy0); ctx.lineTo(cx0, cy0 - 4); ctx.lineTo(cx0 - 3, cy0); ctx.lineTo(cx0, cy0 + 4); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(cx0 + 14, cy0); ctx.lineTo(cx0, cy0 - 4); ctx.lineTo(cx0 + 3, cy0); ctx.lineTo(cx0, cy0 + 4); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgb(246,236,202)'; ctx.fillRect(cx0 - 1, cy0 - 2, 2, 4); ctx.fillRect(cx0 - 2, cy0 - 1, 4, 2);
  drawText(ctx, 'N', cx0 - 2, cy0 - 24, 'rgb(240,226,190)');
  // ---- cartouche with the title
  ctx.fillStyle = 'rgb(84,58,42)'; ctx.fillRect(114, 4, 92, 16);
  ctx.fillStyle = 'rgb(244,232,200)'; ctx.fillRect(115, 5, 90, 14);
  ctx.fillStyle = 'rgb(196,164,110)'; ctx.fillRect(115, 5, 90, 1); ctx.fillRect(115, 18, 90, 1);
  drawText(ctx, 'FÅRÖ', 160, 8, 'rgb(92,58,40)', { align: 'center' });
  ctx.fillStyle = 'rgb(146,112,80)';
  for (const dx of [-26, 24]) { ctx.fillRect(160 + dx, 10, 2, 2); ctx.fillRect(160 + dx + 3, 13, 2, 1); }
  // ---- route from here to the hovered place
  const hoverN = state.hoverMarker;
  const here = MAP_NODES.find(n => n.scene === state.scene) || null;
  if (hoverN && here && hoverN !== here) {
    for (let k = 1; k < 16; k++) {
      const q = k / 16;
      ctx.fillStyle = (k % 2 === 0) ? 'rgb(255,238,168)' : 'rgb(232,148,74)';
      ctx.fillRect(Math.round(here.x + (hoverN.x - here.x) * q) - 1,
                   Math.round(here.y + (hoverN.y - here.y) * q) - 1, 2, 2);
    }
  }
  // ---- the places Oskar can go
  for (const n of MAP_NODES) {
    const hover = hoverN === n;
    const isHere = here === n;
    if (isHere) {
      const pulse = 0.5 + 0.5 * Math.sin(now * 4);
      ctx.strokeStyle = 'rgba(255,224,130,' + (0.45 + 0.4 * pulse).toFixed(2) + ')';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(n.x, n.y, 7 + pulse * 1.5, 0, Math.PI * 2); ctx.stroke();
    }
    if (hover) {
      ctx.fillStyle = 'rgb(255,230,150)';
      ctx.beginPath(); ctx.arc(n.x, n.y, 8, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = 'rgb(84,58,42)';
    ctx.beginPath(); ctx.arc(n.x, n.y, 5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = isHere ? 'rgb(76,150,86)' : 'rgb(206,62,48)';
    ctx.beginPath(); ctx.arc(n.x, n.y, 3, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgb(255,240,214)';
    ctx.fillRect(n.x - 1, n.y - 1, 2, 2);
    drawText(ctx, n.label, n.x + n.lx, n.y + n.ly,
      hover ? 'rgb(150,36,28)' : (isHere ? 'rgb(44,96,54)' : 'rgb(72,48,36)'),
      hover ? { shadow: 'rgb(255,236,168)' } : undefined);
    if (isHere) drawText(ctx, '♥', n.x + n.lx - 8, n.y + n.ly, 'rgb(196,60,46)');
  }
  // ---- hint bar at the bottom
  ctx.fillStyle = 'rgb(84,58,42)'; ctx.fillRect(0, 188, 320, 12);
  ctx.fillStyle = 'rgb(240,226,190)'; ctx.fillRect(0, 189, 320, 10);
  ctx.fillStyle = 'rgb(196,164,110)'; ctx.fillRect(0, 189, 320, 1);
  let hint;
  if (hoverN) hint = 'Gå till ' + hoverN.name + '? Klicka!';
  else if (here) hint = 'Du är i ' + SCENE_NAMES[state.scene] + '. Klicka på en plats.';
  else hint = 'Klicka på en plats. Esc stänger kartan.';
  drawText(ctx, hint, 160, 191, 'rgb(84,58,42)', { align: 'center' });
}

function prep(v) { if (v === 'Använd') return 'med'; if (v === 'Ge') return 'till'; return 'på'; }
function liveSentence() {
  if (state.mode === 'travel') {
    if (state.hoverMarker) return 'Gå till ' + state.hoverMarker.name;
    return '';
  }
  if (state.mode === 'cutscene') return '';
  const v = state.verb, it = state.item;
  if (state.hoverInv) return (it && it !== state.hoverInv) ? 'Använd ' + it + ' med ' + state.hoverInv : v + ' ' + state.hoverInv;
  if (state.mode === 'title' || state.mode === 'victory') return '';
  const h = state.hoverHs;
  if (h) {
    const nm = hsName(h);
    if (h.exit && !it) return 'Gå till ' + nm;
    if (it) return v + ' ' + it + ' ' + prep(v) + ' ' + nm;
    return v + ' ' + nm;
  }
  if (it) return v + ' ' + it;
  return v;
}

const C_AMBER = 'rgb(238,184,88)';
const C_BRIGHT = 'rgb(255,238,168)';
const C_SOFT = 'rgb(226,208,160)';
const C_FADE = 'rgb(150,118,84)';
const C_DARK = 'rgb(12,10,16)';

function drawPanelPlay() {
  // ---- sentence line
  ctx.fillStyle = '#100e16'; ctx.fillRect(0, 146, 320, 13);
  ctx.fillStyle = 'rgb(70,58,66)'; ctx.fillRect(0, 146, 320, 1);
  ctx.fillStyle = C_FADE; ctx.fillRect(0, 158, 320, 1);
  ctx.fillStyle = C_DARK; ctx.fillRect(0, 159, 320, 1);
  let text, color;
  if (state.msg) {
    const shown = Math.min(state.msg.text.length, Math.floor(state.msg.shown));
    text = state.msg.text.slice(0, shown);
    color = 'rgb(255,226,140)';
  } else {
    text = clipText(liveSentence(), 50);
    color = C_AMBER;
  }
  drawText(ctx, text, 6, 147, color);
  const cx = 6 + textWidth(text) + 4;
  if (Math.floor(now * 2.2) % 2 === 0) {
    ctx.fillStyle = C_AMBER; ctx.fillRect(cx + 2, 149, 4, 6);
  }

  // ---- lower panel
  ctx.fillStyle = 'rgb(30,26,36)'; ctx.fillRect(0, 160, 320, 40);
  ctx.fillStyle = 'rgb(96,82,92)'; ctx.fillRect(0, 160, 320, 1); ctx.fillRect(0, 160, 1, 40);
  ctx.fillStyle = 'rgb(52,44,56)'; ctx.fillRect(0, 161, 320, 1);
  ctx.fillStyle = C_DARK; ctx.fillRect(0, 199, 320, 1); ctx.fillRect(319, 160, 1, 40);

  // verbs: 2 columns x 5 rows (SCUMM layout)
  for (let r = 0; r < VERBS.length; r++) {
    for (let c = 0; c < VERBS[r].length; c++) {
      const verb = VERBS[r][c];
      const bx = COLX[c], by = ROWY0 + r * ROWH;
      const sel = state.verb === verb;
      if (sel) {
        ctx.fillStyle = 'rgb(76,56,34)'; ctx.fillRect(bx - 4, by - 1, 94, 8);
        ctx.fillStyle = 'rgb(156,114,56)'; ctx.fillRect(bx - 4, by - 1, 94, 1);
      }
      drawText(ctx, verb, bx, by, sel ? 'rgb(255,244,196)' : C_AMBER);
    }
  }
  // inventory: MI2-style 4 x 2 icon grid (16x16 icons) with scroll arrows
  ctx.fillStyle = 'rgb(70,58,66)'; ctx.fillRect(191, 162, 1, 36);
  ctx.fillStyle = C_DARK; ctx.fillRect(192, 162, 1, 36);
  ctx.fillStyle = 'rgb(22,20,30)'; ctx.fillRect(196, 161, 118, 37);
  ctx.fillStyle = C_DARK; ctx.fillRect(196, 161, 118, 1); ctx.fillRect(196, 161, 1, 37);
  ctx.fillStyle = 'rgb(96,82,92)'; ctx.fillRect(197, 197, 117, 1); ctx.fillRect(313, 162, 1, 36);
  for (let i = 0; i < state.inv.length; i++) {
    const item = state.inv[i];
    const c = invCell(i);
    if (!c) continue;
    const sel = state.item === item;
    const hover = state.hoverInv === item;
    if (sel) {
      ctx.fillStyle = 'rgb(156,114,56)'; ctx.fillRect(c.x - 2, c.y - 2, 20, 20);
      ctx.fillStyle = 'rgb(76,56,34)'; ctx.fillRect(c.x - 1, c.y - 1, 18, 18);
    } else if (hover) {
      ctx.fillStyle = 'rgb(110,90,68)'; ctx.fillRect(c.x - 2, c.y - 2, 20, 20);
      ctx.fillStyle = 'rgb(40,34,46)'; ctx.fillRect(c.x - 1, c.y - 1, 18, 18);
    }
    const im = IMG['item_' + ITEM_ICON[item]];
    if (im && im.complete) ctx.drawImage(im, c.x, c.y);
    else drawText(ctx, item.slice(0, 2), c.x + 1, c.y + 4, C_SOFT);
  }
  // scroll arrows when the bag holds more than one page (8) of items
  if (invCanScroll()) {
    const mx = Math.max(0, state.inv.length - INV_PAGE);
    const cur = state.invScroll || 0;
    for (const [dir, y0, can] of [[-1, 162, cur > 0], [1, 181, cur < mx]]) {
      ctx.fillStyle = can ? 'rgb(76,56,34)' : 'rgb(34,28,38)';
      ctx.fillRect(298, y0, 14, 13);
      ctx.fillStyle = can ? 'rgb(156,114,56)' : 'rgb(64,54,66)';
      ctx.fillRect(298, y0, 14, 1); ctx.fillRect(298, y0 + 12, 14, 1);
      ctx.fillStyle = can ? 'rgb(255,226,140)' : 'rgb(94,82,94)';
      if (dir < 0) {
        for (let k = 0; k < 4; k++) ctx.fillRect(305 - k, y0 + 3 + k, 1 + k * 2, 1);
      } else {
        for (let k = 0; k < 4; k++) ctx.fillRect(305 - k, y0 + 6 - k, 1 + k * 2, 1);
      }
    }
  }
  // rivets
  ctx.fillStyle = 'rgb(170,132,70)';
  for (const [rx, ry] of [[3, 163], [315, 163], [3, 195], [315, 195]]) ctx.fillRect(rx, ry, 2, 2);
}

function drawTitle() {
  if (IMG.title.complete) ctx.drawImage(IMG.title, 0, 0, 320, SH, 0, 0, 320, SH);
  ctx.fillStyle = 'rgba(12,10,24,0.58)'; ctx.fillRect(0, 0, 320, SH);
  ctx.fillStyle = 'rgba(12,10,24,0.35)'; ctx.fillRect(0, 0, 320, 16); ctx.fillRect(0, 128, 320, 18);
  drawText(ctx, 'LAMBEY ISLAND', 160, 21, 'rgb(255,238,168)', { scale: 2, align: 'center', shadow: 'rgb(98,44,36)' });
  drawText(ctx, 'Jürgen\'s great escape', 160, 45, 'rgb(250,214,140)', { align: 'center', shadow: 'rgb(40,26,34)' });
  ctx.fillStyle = 'rgb(238,184,88)'; ctx.fillRect(96, 57, 128, 1);
  drawText(ctx, 'Ett peka-och-klicka-spel i SCUMM-anda', 160, 64, 'rgb(236,224,204)', { align: 'center', shadow: 'rgb(30,24,34)' });
  drawText(ctx, 'Fårö – raukar, får, Kutens Bensin och en grogg.', 160, 77, 'rgb(226,208,170)', { align: 'center', shadow: 'rgb(30,24,34)' });
  drawText(ctx, 'Hjälp Oskar att rädda Jürgen – och klara Grogprovet!', 160, 90, 'rgb(226,208,170)', { align: 'center', shadow: 'rgb(30,24,34)' });
  if (Math.floor(now * 1.7) % 2 === 0) {
    drawText(ctx, 'Klicka för att börja', 160, 109, 'rgb(255,246,204)', { align: 'center', shadow: 'rgb(60,34,30)' });
  }
  // bottom hints
  ctx.fillStyle = 'rgb(24,20,32)'; ctx.fillRect(0, 146, 320, 54);
  ctx.fillStyle = 'rgb(96,82,92)'; ctx.fillRect(0, 146, 320, 1);
  drawText(ctx, 'VÄLJ VERB TILL VÄNSTER, KLICKA PÅ SAKER I BILDEN.', 160, 152, C_AMBER, { align: 'center' });
  drawText(ctx, 'Välj föremål i väskan och klicka sedan på ett mål.', 160, 164, C_SOFT, { align: 'center' });
  drawText(ctx, 'Klicka på Karta i väskan för att resa. M = ljud av/på.', 160, 176, C_SOFT, { align: 'center' });
  drawText(ctx, 'Ett äventyr på Fårö – raukar, får och en tysk.', 160, 188, 'rgb(240,190,110)', { align: 'center' });
}

function drawVictory() {
  if (IMG.victoryBg.complete) ctx.drawImage(IMG.victoryBg, 0, 0, 320, SH, 0, 0, 320, SH);
  ctx.fillStyle = 'rgba(12,10,26,0.66)'; ctx.fillRect(0, 0, 320, SH);
  drawText(ctx, 'TYSKEN ÄR RÄDDAD!', 160, 26, 'rgb(255,238,168)', { scale: 2, align: 'center', shadow: 'rgb(104,44,44)' });
  ctx.fillStyle = 'rgb(238,184,88)'; ctx.fillRect(92, 56, 136, 1);
  drawText(ctx, 'Jürgen sitter i trygghet i ekan, med repet i handen.', 160, 68, 'rgb(236,224,204)', { align: 'center', shadow: 'rgb(30,24,34)' });
  drawText(ctx, 'Grogprovet är klarat och hela Fårö vet det.', 160, 81, 'rgb(236,224,204)', { align: 'center', shadow: 'rgb(30,24,34)' });
  if (Math.floor(now * 1.7) % 2 === 0) {
    drawText(ctx, 'Klicka för att spela igen', 160, 104, 'rgb(255,246,204)', { align: 'center', shadow: 'rgb(60,34,30)' });
  }
  ctx.fillStyle = 'rgb(24,20,32)'; ctx.fillRect(0, 146, 320, 54);
  ctx.fillStyle = 'rgb(96,82,92)'; ctx.fillRect(0, 146, 320, 1);
  drawText(ctx, 'Jürgen är tillbaka på fast mark.', 160, 152, C_AMBER, { align: 'center' });
  drawText(ctx, 'Grogprovet klarat. Båten byggd och tysken räddad.', 160, 164, C_SOFT, { align: 'center' });
  drawText(ctx, 'Tack för att du spelade!', 160, 177, C_BRIGHT, { align: 'center' });
  drawText(ctx, 'Ett äventyr på Fårö.', 160, 189, C_FADE, { align: 'center' });
}

function drawDragGhost() {
  const d = state.drag;
  if (!d || !d.active) return;
  const im = IMG['item_' + ITEM_ICON[d.item]];
  if (im && im.complete) ctx.drawImage(im, Math.round(d.x) - 8, Math.round(d.y) - 8);
}
function render() {
  ctx.imageSmoothingEnabled = false;
  ctx.globalAlpha = 1;
  if (state.mode === 'title') { drawTitle(); return; }
  if (state.mode === 'victory') { drawVictory(); return; }
  if (state.mode === 'cutscene') { drawCutscene(); drawPanelPlay(); return; }
  if (state.mode === 'travel') { drawMap(); return; }
  drawBackground();
  drawLakeBoat();
  drawKey();
  drawGull();
  drawOskar();
  drawThrowAnim();
  drawPanelPlay();
  drawDragGhost();
}

/* ------------------------------------------------------------------ input logic */
function update(dt) {
  if (state.msg) {
    const m = state.msg;
    m.shown = Math.min(m.text.length, m.shown + dt * 55);
    if (state.mode === 'cutscene' && m.shown >= m.text.length) {
      m.hold += dt;
      if (m.hold > 2.7) advanceMsg();
    }
  }
  if (state.flash > 0) state.flash = Math.max(0, state.flash - dt);
  // the family keeps drinking / looking away while you play in the grog scene
  if (state.mode === 'play' && state.scene === 'grog') updateFamily();
  if (state.mode === 'play' && state.scene === 'stranden') updateGull();
  // Oskar walks
  if (state.mode === 'play' && state.walk && state.osk) {
    const w = state.walk, os = state.osk;
    const speed = 84;
    const step = speed * dt;
    const dx = w.tx - os.x, dy = w.ty - os.y;
    const dist = Math.hypot(dx, dy);
    if (Math.abs(dx) > 0.4) os.face = dx > 0 ? 'right' : 'left';
    w.phase += dt * 7.5;
    os.pose = (Math.floor(w.phase) % 2 === 0) ? 'walkA' : 'walkB';
    if (dist <= step) {
      os.x = w.tx; os.y = w.ty;
      state.walk = null;
      os.afterWalk = true;
      os.pose = oskarIdlePose();
      if (w.onArrive) w.onArrive();
    } else {
      os.x += dx / dist * step;
      os.y += dy / dist * step;
    }
  }
}

function setCursor(pointer) { CV.style.cursor = pointer ? 'pointer' : 'default'; }

function onPointerMove(px, py) {
  if (state.mode === 'title' || state.mode === 'victory') { setCursor(true); return; }
  if (state.mode === 'cutscene') { setCursor(false); return; }
  if (state.mode === 'travel') {
    const m = markerAt(px, py);
    state.hoverMarker = m;
    state.hoverHs = null; state.hoverInv = null;
    setCursor(!!m);
    return;
  }
  state.hoverMarker = null;
  if (py >= 146) {
    state.hoverHs = null;
    state.hoverInv = invAt(px, py);
    setCursor(!!state.hoverInv || !!verbAt(px, py) || !!scrollBtnAt(px, py));
    return;
  }
  state.hoverInv = null;
  const prev = state.hoverHs;
  state.hoverHs = hsAt(px, py);
  setCursor(!!state.hoverHs);
}

function onClick(px, py) {
  ensureAudio();
  if (state.mode === 'title') { enterFullscreenOnTouch(); startGame(); return; }
  if (state.mode === 'victory') {
    state.mode = 'title';
    state.msg = null; state.msgQueue = []; state.msgOnDone = null;
    sfx('map');
    return;
  }
  if (state.msg) {
    if (py >= 160 && state.mode === 'play') {
      // a click on the verb/inventory panel always works: finish the text and pick the verb/item
      flushMessages();
      if (state.mode !== 'play') return;
    } else {
      advanceMsg();
      return;
    }
  }
  if (state.mode === 'cutscene') return;
  if (state.mode === 'travel') {
    const m = markerAt(px, py);
    if (m) {
      if (state.scene === m.scene) {
        state.mode = 'play';
        say(['Jag är redan i ' + m.name.toLowerCase() + '.']);
      } else {
        travel(m.scene, true);
      }
    } else {
      closeMap();
      sfx('click');
    }
    return;
  }
  // play
  if (py >= 146) { handlePanelClick(px, py); return; }
  const verb = state.verb, item = state.item;
  const h = hsAt(px, py);
  if (verb === 'Gå till') {
    if (h) {
      if (h.exit) { goToHotspot(h, () => { sfx('click'); interact(verb, item, h); }); return; }
      if (h.dyn === 'oskar' || h.dyn === 'mug') { say(['Jag står redan här.']); return; }
      goToHotspot(h, null);
      return;
    }
    const p = clampWalk(px, py);
    startWalk(p.x, p.y, null);
    return;
  }
  if (h) {
    if (h.dyn === 'oskar' || h.dyn === 'mug') { sfx('click'); interact(verb, item, h); return; }
    goToHotspot(h, () => { sfx('click'); interact(verb, item, h); });
    return;
  }
  if (item) {
    say(['Jag kan inte använda ' + item + ' där.']);
    state.item = null;
  }
}

function handlePanelClick(px, py) {
  const v = verbAt(px, py);
  if (v) {
    state.verb = v;
    sfx('verb');
    return;
  }
  const sb = scrollBtnAt(px, py);
  if (sb) {
    const mx = Math.max(0, state.inv.length - INV_PAGE);
    const cur = state.invScroll || 0;
    const nx = Math.max(0, Math.min(mx, cur + sb * INV_COLS));
    if (nx !== cur) { state.invScroll = nx; sfx('click'); }
    return;
  }
  const it = invAt(px, py);
  if (it) {
    if (it === 'karta') { openMap(); return; }
    if (state.item === it) { state.item = null; sfx('click'); return; }
    state.item = it;
    sfx('click');
    return;
  }
}

function canvasPoint(e) {
  const r = CV.getBoundingClientRect();
  const x = (e.clientX - r.left) / r.width * W;
  const y = (e.clientY - r.top) / r.height * H;
  return [Math.max(0, Math.min(W - 1, Math.floor(x))), Math.max(0, Math.min(H - 1, Math.floor(y)))];
}

CV.addEventListener('pointermove', (e) => {
  const [x, y] = canvasPoint(e);
  onPointerMove(x, y);
  const d = state.drag;
  if (d) {
    d.x = x; d.y = y;
    if (Math.hypot(x - d.sx, y - d.sy) > 5) d.active = true;
    if (d.active) setCursor(true);
  }
});
CV.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  const [x, y] = canvasPoint(e);
  if (state.mode === 'play' && !state.msg && y >= 160) {
    const it = invAt(x, y);
    if (it && it !== 'karta') state.drag = { item: it, sx: x, sy: y, x, y, active: false };
  }
  onClick(x, y);
});
CV.addEventListener('pointerleave', () => { state.hoverHs = null; state.hoverInv = null; state.hoverMarker = null; });
window.addEventListener('pointerup', (e) => {
  const d = state.drag;
  if (!d) return;
  state.drag = null;
  if (!d.active) return;
  if (state.mode !== 'play') return;
  const r = CV.getBoundingClientRect();
  const x = Math.floor((e.clientX - r.left) / r.width * W);
  const y = Math.floor((e.clientY - r.top) / r.height * H);
  const target = invAt(x, y);
  if (target && target !== d.item) tryCombine(d.item, target);
});
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    if (state.mode === 'travel') { closeMap(); return; }
    if (state.item) { state.item = null; return; }
    if (state.msg) advanceMsg();
  } else if (e.key === 'm' || e.key === 'M') {
    toggleMute();
  }
});
function isFullscreen() { return !!(document.fullscreenElement || document.webkitFullscreenElement); }
function goFullscreen() {
  const el = document.documentElement;
  const req = el.requestFullscreen || el.webkitRequestFullscreen;
  if (!req) return Promise.resolve(false);
  return Promise.resolve(req.call(el)).then(() => {
    if (screen.orientation && screen.orientation.lock) {
      try { screen.orientation.lock('landscape').catch(() => {}); } catch (e) { /* ignore */ }
    }
    return true;
  }).catch(() => false);
}
function exitFullscreen() {
  const ex = document.exitFullscreen || document.webkitExitFullscreen;
  if (ex) { try { ex.call(document); } catch (e) { /* ignore */ } }
}
function toggleFullscreen() { if (isFullscreen()) exitFullscreen(); else goFullscreen(); }
function enterFullscreenOnTouch() {
  if (isFullscreen()) return;
  const touch = (window.matchMedia && window.matchMedia('(pointer: coarse)').matches) || (navigator.maxTouchPoints || 0) > 0;
  if (touch) goFullscreen();
}
function toggleMute() {
  muted = !muted;
  state.muted = muted;
  const btn = document.getElementById('mute');
  if (btn) btn.textContent = muted ? 'Ljud: av' : 'Ljud: på';
}
const muteBtn = document.getElementById('mute');
if (muteBtn) muteBtn.addEventListener('click', toggleMute);
const fullBtn = document.getElementById('full');
if (fullBtn) fullBtn.addEventListener('click', toggleFullscreen);
document.addEventListener('fullscreenchange', () => {
  if (fullBtn) fullBtn.textContent = isFullscreen() ? 'Lämna helskärm' : 'Helskärm';
});
document.addEventListener('webkitfullscreenchange', () => {
  if (fullBtn) fullBtn.textContent = isFullscreen() ? 'Lämna helskärm' : 'Helskärm';
});

/* ------------------------------------------------------------------------ loop */
function frame(t) {
  const dt = Math.min(0.05, (t - lastT) / 1000 || 0);
  lastT = t;
  now = t / 1000;
  update(dt);
  render();
  requestAnimationFrame(frame);
}

function boot() {
  if (loaded < IMG_KEYS.length) { setTimeout(boot, 30); return; }
  requestAnimationFrame((t) => { lastT = t; now = t / 1000; requestAnimationFrame(frame); });
}
boot();

/* expose a tiny bit of state for debugging / automated checks */
window.__game = { state, HOTSPOTS, MAP_NODES, travel, interact, onClick, onPointerMove, startGame, openMap, invCell, markerAt };
