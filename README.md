# Hoshimachi Night Walk

**Walk it: https://aleonsc.github.io/Tokyo-Walk/**

A small Tokyo district at night to stroll around in VR (WebXR, made for Quest 3) or on a normal screen. `site/` is the whole finished website: put it on any https host and open it in the headset's browser.

## Controls

| | Stroll | Turn | Sit / stand | Rain | Sound | Help |
|---|---|---|---|---|---|---|
| Headset | left stick (squeeze grip to go faster) | right stick | A | Y | X | B |
| Computer | W A S D (Shift to go faster) | mouse | E | R | M | |

## Change it

- `tools/city.py` places every building, shop, stair and prop. `tools/parts.py` makes them. `tools/textures.js` draws the signs.
- `src/` is the web page's code: walking, crowd, traffic, sound, shaders.
- Rebuild the city (about 5 minutes): `python3 tools/bake.py`, `node tools/checkroutes.mjs`, `python3 tools/vis.py`, in that order. `bash tools/run.sh --fast` does all three roughly in a minute.
- Signs, shelves and vending machines are drawn pictures: `node tools/textures.mjs && node tools/goods.mjs && python3 tools/photo.py`. Vehicles: `python3 tools/actors.py`. People: `python3 tools/people.py`.
- Rebuild the code: `npx esbuild src/main.js --bundle --minify --format=esm --target=es2022 --outfile=site/main.js`
- Checks: `tools/checkwalls.py` (no wall can be seen through), `tools/checkroutes.mjs` (can you walk everywhere and out of nowhere), `checklife.mjs` (traffic and crowd), `checkvis.mjs` (nothing visible is skipped), `checkaudio.mjs`, `xr.mjs` (emulated Quest 3).
- Add `?debug`, `?rain` or `?people=60` to the address for testing. In VR the view distance of small things shrinks by itself when frames arrive late; if it still stutters, try fewer people first.

- Publish a change: commit it, then `git push origin main` and `git push origin $(git subtree split --prefix site):refs/heads/gh-pages`. GitHub Pages serves the `gh-pages` branch, which holds only `site/`.

Small props come from the Model-Storage library: set `MODEL_STORAGE` to its folder before rebuilding (`../model-storage` if unset). Vehicles, bicycles, people and photo surfaces come from free libraries, credited in `site/licenses.txt`. Keep that file with the site.
