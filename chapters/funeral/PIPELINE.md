# From Blender to a web page

How this chapter's rooms are made, so the next chapter doesn't have to work it out again. Measured on an M6 Mac mini with 24 GB.

The idea: Blender's path tracer (Cycles) does the light once, offline. The browser draws the geometry with that light painted on, and adds only what has to move: reflections, one hand lamp with shadows, water, sky, mist, bloom.

## The steps

| Step | File | What it does |
|---|---|---|
| Materials | `blender/textures.py` | Draws 20 tiling materials as WebP (colour, plus normal with roughness). No downloads. |
| Building kit | `blender/kit.py` | A `Room` with `box`, `lathe`, `tube`, `sweep`, `plate`, `grid`, `text`, `light`, `glows`, `probe`, and `part` for things that move. |
| A room | `blender/<room>.py` | One script per place. `r.meta.path` is the corridor you may walk: `[x, y, z, half width]`. |
| Look | `./sheet.sh room a b c` | Quick frames from named cameras, tiled into `work/<room>/sheet.png`. |
| Bake | `./queue.sh room:4096:256` | Resolution, then samples. Bakes each light layer, then packs. `./waitq.sh` waits for a running bake first. |
| Pack | `blender/pack.py` | Denoises, encodes light as log2 in WebP, and packs geometry into PNG pixels. |
| Check | `tools/sheet.sh room '{"pos":[..],"aim":[..]}'` | The same room in real Chrome on the real GPU, with milliseconds per frame. |
| Play | `node tools/play.mjs script.js [w h]` | Drives the whole chapter with a script and takes screenshots. |

Blender is z up. The web is y up: `(x, y, z)` becomes `(x, z, -y)`.

## Light layers

Each room has up to three layers of light, baked apart and added in the shader. That is how a switch can carry darkness down a street: every layer has a direction, a front, and a value on each side of it (`src/stage.js`).

Things that share a layer switch together, so choose layers by story and not by lamp type.

## Where a surface keeps its light

- `A`, `B`, `C`: lightmap atlases, 4096 square. For anything you walk close to. Give important props more texels with `r.to('B', 3)`.
- `V`: light per vertex. For leaves, railings, far fronts and anything with many small faces.
- `E`: faces that glow. Grouped, so a group can go dark.
- `P<name>`: moving parts. Not baked. Lit from the probes.

## Things that cost us time

- **Bright lines where a floor meets a wall.** Light gets in at the edge of the floor's lightmap. Run the floor on underneath the wall, and add a skirting.
- **White sparks on small far things.** Vertex light read outside its triangle under multisampling. Declare those varyings `centroid`.
- **Thousands of draw calls.** `meta.cell` is the size of a culling block in metres. At 0.8 the stacks made 28,000 draws; at 14 they make about 100.
- **Lamps shading their own light.** Glowing meshes must not cast shadows in the bake.
- **Discs facing down.** A single flat disc has no inside, so the kit turns it to face up.
- **Additive points that never appear.** three.js multiplies additive blending by alpha. Write alpha 1.
- **`material.clone()` with render-target textures.** It fails. Build a second material from the same shader strings and share the uniforms (`ownLamp` in `src/main.js`).
- **`.bin` files.** The artifact host serves them as downloads and public visitors don't get them. Pack binary data as PNG pixels and decode in a worker.
- **Uploads.** At most 256 files and 64 MiB in one publish, 32 MiB a file. Publish in several patches.

## The voice

`voice/speak.py` reads every line of `src/story.json` with Chatterbox, using a Kokoro British voice as its reference. It records up to five takes of each phrase, has Whisper read them back, and keeps the most faithful. It skips lines whose text has not changed, so edit the story and run it again. `voice/finish.py` levels them, writes the MP3s, and writes the subtitle times.

Don't bake and record at the same time. They share the GPU and speech becomes many times slower.

## Costs

A 4096 map at 256 samples takes 30 to 70 seconds. A whole room takes 3 to 12 minutes. A room weighs 2 to 35 MB, and phones load half-size light.
