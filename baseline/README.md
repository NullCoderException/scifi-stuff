# The Last Baseline

Chapter four of the storybook. A museum inside a hill, cut open like a doll's house. The last human being nobody has improved lives in it, and eight stops follow her through one day that takes thirteen years.

Open `index.html` through any static server. `?at=garden` starts at a stop (kitchen, lost, garden, gallery, change, bed, stairs, house). `?test` stops the draw loop and exposes `run(frames)` and `still()` for screenshots. `?small` uses the half-size light maps, as phones do.

- `src/story.json` holds every word on screen. Nothing is baked into a picture, so the script can change without a render.
- `src/main.js` is the camera, the paper (board, label, pencil) and what happens at each stop. `STOPS` lists them.
- `src/puppet.js` moves Peg and Sixty. `src/crowd.js` is everyone else: visitors, the shoal, Mr Lisle, the school visit in sixty birds. `src/gallery.js` hangs 3,117 portraits. `src/sound.js` makes all the sound and music as it goes; there are no recordings.
- `src/sky.js` draws the night, the ring and the earth between the rooms.
- `blender/` builds and lights the rooms. `layout.py` is the plan that everything shares. `./bake.sh bed:2048:40` renders one room (map size, samples) and packs it into `assets/`. It needs `pip install bpy scipy scikit-image oidn` (Python 3.13); on a Mac it uses the Blender app and the GPU. The puppets are `python3 people.py -- dump && python3 pack.py people`.
- The materials, `kit.py`, `pack.py` and the renderer in `src/gl.js` came from The Funeral of a Ship.
