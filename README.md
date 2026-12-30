# Seoul Trkr (Seoul and Shanghai)

Phone page: https://pdf-file0.github.io/seoul-trckr-2026/

Two copies exist, and they must stay identical:

1. the Claude artifact "Seoul winter map"
2. this repo (GitHub Pages), which is the one opened on the phone

**Any change goes to both in the same turn**: publish the artifact, then commit the same files here and push to `main`. Pull first, since either Claude chat may have changed something. The `w/` folder, `widget.js` and `tools/` are only here.

No version number to edit. The page compares file dates with GitHub when it opens, when it comes back to the front, and every 5 minutes, and reloads itself if GitHub is newer.

| File | What it is |
| --- | --- |
| `index.html` | the app, with Seoul's plan (`EV`), pins (`PL`) and landmarks (`LMK`) |
| `shanghai.js` | Shanghai's pins, plan, landmarks, districts and metro lines. Plain GPS coordinates: convert numbers from Google Maps or Amap first (they are shifted in China) |
| `map.json`, `map-sh.json` | streets, parks, rivers, campuses. One record per line: `[kind, name, shape...]` |
| `sw.js` | newest copy from GitHub first, saved copy when there is no signal |
| `widget.js` | the 4x6 iPhone widget. The phone has only a loader (Scriptable script "Trip Radar") that runs this file |
| `w/` | the widget's map tiles and pixel art. Rebuild with `tools/build.py` only if streets, landmarks, icons or colours change |

**Pins and plan reach the widget by themselves.** It reads them out of `index.html` and `shanghai.js`, so keep the lines `const PL=[ ... ];` and `(function buildPlan(){ ... })();` in that form.

The app picks the city from GPS, else from the travel dates. The map turns with the compass, or with the walking direction; tap ME twice for north up. The clock always starts on live local time.

Map data © OpenStreetMap contributors, ODbL.
