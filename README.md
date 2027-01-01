# Lambey Island – Jürgen's great escape

Ett SCUMM-inspirerat peka-och-klicka-spel i ren HTML5-canvas + JavaScript (320×200 pixelgrafik, all grafik ritad i Python/PIL).
Oskar, 13 år, på Fårö ska rädda Jürgen som fastnat i en tall ute i träsket – men först krävs Grogprovet, en lagad eka, en kanelbulle, en glass, en nyckel, en sjöbod och en tysk-svensk ordbok.

## Spela

- Direkt i webbläsaren (dator & mobil): https://vemsom.github.io/faro-game/
- Fristående enstaka fil (funkar offline, går att mejla): `dist/lambey-island.html`
- Lokalt: öppna `game/index.html`

## Bygga om

- Grafik & scener: `python3 art/make_scenes.py` (bakgrunder i `art/scenes/native/`, galleri i `art/scenes/index.html`)
- Sprajter & ikoner: `python3 art/make_sprites.py`
- Fristående HTML-fil: `python3 art/build_standalone.py` → `dist/lambey-island.html`
