# One Slow Thought

One unbroken zoom, from an oil lamp in a snowbound window out to a whole galaxy: 21 orders of magnitude, with people living at every one of them. The land, the house, the trees, the ship and the nebula are built by the Python scripts in `tools/`, most of them with Blender. The rest, including all the sound, is generated in the browser. Nothing was downloaded or bought in.

```
npx serve .        # or: python3 -m http.server
```

Then open the address it prints. It needs WebGL 2 and any recent browser. `index.html` won't run from `file://`, because browsers refuse to load modules that way.

**Controls:** watch it drift, or scroll to travel, drag to look around, and click a light to hear from whoever lives there. On a phone, drag up and down to travel. Space pauses the drift, `m` mutes. The ruler on the right goes anywhere.

Spoiler-free note: it remembers what you did at the end, for nine days.

## How it works

| File | What it does |
|---|---|
| `src/world.js` | The one coordinate system: metres, 64-bit, with the lamp flame at the origin |
| `src/path.js` | The camera's way out, keyed on log10 of the distance from the lamp |
| `src/cabin.js` | Loads the house and everything in it, with its baked light |
| `src/trees.js` | Spruces at three levels of detail |
| `src/house.js` | Fence, oil can, flame, frost, falling snow, and the light through the window |
| `src/ring.js` | The ringworld: a single mesh whose grid spacing grows with distance from the lamp |
| `src/space.js` | Ship, swarm, ray-marched black hole, star network and nebula, galaxy |
| `src/post.js` | Bloom, exposure, the rush of the dive |
| `src/audio.js` | The score: a Shepard tone that falls for as long as you travel outward |
| `src/story.js` | Every word |

## Rebuilding the assets

You only need this to change the models. It takes Python with `bpy` (Blender as a module), `numpy`, `scipy`, `numba` and `pillow`. Each script takes an output folder.

| Script | Makes |
|---|---|
| `tools/terrain.py` | The home valley, cut by simulated rivers |
| `tools/ground.py` | The continents, as three nested maps |
| `tools/house.py` | The house, and its lamplight and skylight |
| `tools/spray.py` | One spray of spruce needles under snow |
| `tools/ship.py` | The ship, and the light of its small sun |
| `tools/nebula.py` | The nebula, as a block of density and starlight |

`house.py` and `ship.py` accept `--preview` for a quick, noisy bake. Always copy all of a script's files together, because the light only fits the model from the same run.

The ring is 3.7 million kilometres across because that is the size at which one turn a day gives you one gravity. The light-delay figures are the real ones for the distances shown.

Add `?still` to the address to stop the draw loop and render single frames from the console with `still({ s: 13.566 })`; `await bench(13.566)` gives milliseconds per frame.

three.js (MIT) is vendored in `vendor/`.

## The storybook

`storybook/` is the cover and contents: a pop-up book with one cut-paper scene for each chapter. One Slow Thought is chapter one. Serve the repo and open `/storybook/`.

- `storybook/src/chapters.js` holds the titles and blurbs. A chapter without a `link` shows as still being made.
- `tools/popup.py storybook/paper.json` cuts the paper. It needs `shapely`.
- `storybook/src/book.js` folds it. Each pop-up is a V-fold solved for the angle of the pages, so it opens and shuts the way card does.
- `storybook/vendor` is a link to `vendor/`.

## Speed

Near the house the scene spans from two centimetres to the far side of the ring, so depth is kept as a reversed 32-bit float (`EXT_clip_control`). Without that extension it falls back to a logarithmic depth written in the shader, which looks the same but is several times slower, because the GPU can no longer skip hidden pixels. Add `?plaindepth` to the address to test the fallback.

The ground's noise comes from a lookup table (`buildHash` in `src/ring.js`), and the nebula is drawn at half size. `loop` in `src/main.js` lowers the canvas size when frames run late and raises it again when there is room.

## The website

https://nullcoderexception.github.io/scifi-stuff/ has the cover and all four chapters. Every merge to `main` publishes it again (`.github/workflows/pages.yml`), and a pull request checks that it still goes together.

`python3 tools/site.py _site` builds the same thing here. Serve `_site` to try it. Each chapter gets its own folder in the site: `one-slow-thought/` (the root of this repo), `funeral-of-a-ship/` (`chapters/funeral/`), `forty-thousand-years-of-mail/` (`mail/`) and `the-last-baseline/` (`baseline/`). The source links to the chapters' pages on claude.ai, and the script swaps those for links within the site. A new chapter needs a line in `PAGES` in that script.
