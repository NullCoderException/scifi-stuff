# Forty Thousand Years of Mail

Eight letters between two people on ships that left half an hour apart. Between letters you watch the harbour they're both heading for get forty thousand years older.

Serve the repo and open `/mail/`. Click or press Space to go on, drag to look about, `l` to look round a cabin, `m` to mute.

## The sums

`src/physics.js` holds two numbers, how fast each ship goes, and works the rest out from them: trip lengths, when each letter lands, the sixty-seven days that half an hour costs, the colour of the light in each window. The story depends on those results, so change a speed and you'll need to rewrite the letters.

## Files

| File | What it does |
|---|---|
| `src/story.js` | Every word |
| `src/main.js` | The running order, the clock, the buttons |
| `src/cabin.js` | Hangs a path-traced picture of a room on the shape of that room, so you can lean and look round |
| `src/farrow.js`, `src/air.js` | The bay: terrain, sea, ice, sky, towns, all as functions of the year |
| `src/halt.js` | The platform, the ships and the letters |
| `src/sheet.js` | Paper and handwriting |
| `src/audio.js` | The score, which is generated |
| `tools/cabin.py`, `tools/tree.py` | The cabins at eight dates, and the tree (Blender) |
| `tools/develop.py` | Exposure for those renders, and their depth maps |
| `tools/farrow.py`, `tools/halt.py` | The bay, and the platform with its ships |

To render a cabin and develop it:

```
python mail/tools/cabin.py dov0 full
python mail/tools/develop.py full mail/assets dov0
```

Add `?still` to the address to stop the draw loop and step it from the console with `await lab.run(seconds)`.
