# Seoul Trkr

Phone page: https://pdf-file0.github.io/seoul-trckr-2026/

Two copies exist, and they must stay identical:

1. the Claude artifact "Seoul winter map"
2. this repo (GitHub Pages), which is the one opened on the phone

**Any change goes to both in the same turn**: publish the artifact, then commit the same files here and push to `main`. Pull first, since either Claude chat may have changed something.

No version number to edit. The page compares file dates with GitHub when it opens, when it comes back to the front, and every 5 minutes, and reloads itself if GitHub is newer.

| File | What it is |
| --- | --- |
| `index.html` | the app: plan (`EV`), pins (`PL`), landmarks (`LMK`), drawing |
| `map.json` | streets, parks, river and campuses. One record per line: `[kind, name, shape...]` |
| `sw.js` | newest copy from GitHub first, saved copy when there is no signal |

The clock always starts on live Seoul time. Preview time is never saved.

Map data © OpenStreetMap contributors, ODbL.
