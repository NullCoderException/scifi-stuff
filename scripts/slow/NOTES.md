# One Slow Thought and the cover: final words

`words.json` replaces the `text` of each stop in `src/story.js`, by id, and the titles and text in `VOICES`, in the same order. `ending` is for `arrive()` and `filled()` in `src/main.js`; `{n}` is the number of fillings. `cover` is for `storybook/src/chapters.js`: book, slow, funeral, mail, baseline.

- The one-word pieces of the thought (did, I, leave, the, light) and "did I leave the light on?" don't change.
- The spelling is now American, so `sayDistance` should give "meters", "kilometers" and "centimeters", and dates and numbers should follow the American style ("December 26").
- For a visitor who comes back: "You filled it {today, yesterday, or n days ago}. It'll need filling again on {date}."
- Keep the footprints label exactly. The Last Baseline ends on it.
