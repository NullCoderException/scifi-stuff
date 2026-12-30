# The Funeral of a Ship

A 3D story in the browser. You are Hollis, and you walk through a forty-kilometre ship called No Trouble At All, switching it off a room at a time.

- `index.html` runs it. Serve this folder with any static server.
- `src/story.json` has every word. `src/stage.js` says what each switch does. `src/main.js` is the walk itself.
- `src/sound.js` makes the score and all the effects in the browser. The ship's voice is the only recording.
- `script/` has the full script, the brief, and a second script that wasn't used.
- [PIPELINE.md](PIPELINE.md) explains how the rooms are built and lit in Blender, and how to make more.
- `index.html?room=orchard` starts in one room. `?small` uses phone textures.
