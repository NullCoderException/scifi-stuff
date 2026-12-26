# One Slow Thought, and the storybook's cover

A 3D piece with no speech, only words on screen. The camera pulls back, without a cut, from an oil lamp in the window of a snowbound house, out past the valley, a ringworld, a swarm of solar plates, a black hole and the nearest stars, to a whole galaxy. Then it dives all the way back to the lamp.

The person this is for loved the pictures, the sound and the ideas, and said the words sounded "decently but not perfectly translated from another language", and "almost eloquent but slightly over the line into 'huh'". They want a native English speaker, and they want each speaker to be a particular person. You wrote another chapter for them in natural, talky English and they approved it.

How to write it:

- Before each line, imagine this person really saying or writing it, then put that down. Use contractions and the joined-up, slightly untidy sentences people use.
- If a fact matters, say it straight. No riddles, no sayings, no clever remark stuck on the end.
- Don't make the reader work out what "it" or "that" or "one" refers to.
- Don't fall into a habit. Vary how things begin and end. Go easy on "honestly", "mind you", "anyway" and question tags.
- Be funny through what people do. Plenty of lines need no joke.
- No dashes as punctuation and no "...".
- Test each line twice: would a real person say this, and could only this one have said it?

- The reader is American, and the narrator has no particular nationality. Avoid British words that would stop an American.

## Who is talking

One person, who grew up in that house. They started out ordinary and kept getting bigger: a second body, then thousands, then a mind living in the swarm around the star, then around many stars, and finally spread over the whole galaxy. A signal takes a hundred thousand years to cross them, so since they got this big they've only managed to finish one thought. Word by word we see it arrive: "did I leave the light on?"

They're like somebody's grandparent telling you about the old street. Fond, down to earth, a bit rueful about how out of hand it all got, more interested in the neighbours and their mother and sister than in being a god. They find it slightly embarrassing that all this mind has been worrying about a lamp. Never grand.

## What to write

**stops**: narration, one at a time, each on screen for about seven to ten seconds. At most 35 words, and shorter is better. The person must be able to follow how the narrator grew, step by step. In particular, say plainly:
- ring: this is a ringworld, home is on the inside of it, and the narrator got a second body at nineteen and had thousands by sixty, so that dinner with themselves (or friends) on the far side came with a twelve-second delay.
- swarm: most people around this star have given up bodies and live as minds inside millions of solar plates. The narrator moved in when the house was a thousand years old.
- hole: records are kept in the disc around a black hole, because plates wear out. A month's travel from home.
- mail: living around so many stars that they had to write letters to themselves. News of their sister's wedding took eleven years to arrive.
- galaxy: this is as big as they got. A thought takes a hundred thousand years to cross, and they've finished exactly one.

**voices**: small labels a viewer can click. A title and one or two short sentences, at most 25 words, like a well-informed local telling you what you're looking at. Keep every fact and number. Keep the footprints label's meaning exactly: one person's footprints, this morning, up to the door and back. Keep the ones that already work as they are, which is most of them.

**ending**: after the dive, at the lamp.
- on: "It's on."
- oil: one filling of oil lasts nine days, and I left a hundred thousand years ago.
- count: somebody has filled it {n} times (n is about four million) and kept count on the walls. Keep {n} in the line.
- low: it's nearly out again. (The viewer then fills it.)
- light: the light from this window takes thirty-two hours to reach the archive, and fifty thousand years to reach the farthest part of me.
- thanks: thank you, I'd been worrying about it for some time.

**cover**: blurbs for the storybook's contents page, at most 32 words each, in a warm plain voice that makes you want to open the chapter. Keys: book, slow, funeral, mail, baseline.

## The words as they are now

```js
/** Places to stop on the way out. `word` is the piece of the thought that has arrived by then. */
export const STOPS = [
  { s: 1.36, id: 'house', name: 'The house', text: 'This was my house. I slept at the back and kept a lamp in the front window.', hold: 7.5 },
  { s: 2.78, id: 'valley', name: 'The valley', text: 'Four hundred of us lived along the lake. The Oakes had wings by then, and in winter they carried the post.', hold: 8 },
  { s: 7.35, id: 'ship', name: 'Above the valley', text: 'In summer the big ships came in low over the valley. My mother used to make us go outside and wave.', hold: 7.5 },
  { s: 9.554, id: 'ring', name: 'The ring', text: 'I took a second body at nineteen and had a few thousand by the time I was sixty. Dinner with the far side of the ring ran twelve seconds behind.', hold: 9.5, word: 'did' },
  { s: 11.72, id: 'swarm', name: 'The swarm', text: 'Most people around this star don’t have bodies. They live in the plates, nine hundred billion of them, and run on sunlight. I moved in the year the house turned a thousand.', hold: 9, word: 'I' },
  { s: 13.566, id: 'hole', name: 'The archive', text: 'Plates wear out, so anything we mean to keep goes to the archive. It is written into the disc around a black hole, a month’s travel from home.', hold: 9, word: 'leave' },
  { s: 15.7, id: 'empty', name: 'Open space', text: 'Past the archive there is nothing for five light years. The first time I crossed it I stayed awake, and read most of the way.', hold: 6.5, word: 'the' },
  { s: 17.55, id: 'mail', name: 'Between the stars', text: 'By then I was living around so many stars that I had to write to myself. News of my sister’s wedding took eleven years to reach me.', hold: 9, word: 'light' },
  { s: 21.02, id: 'galaxy', name: 'The galaxy', text: 'This is as far as I went. Light needs a hundred thousand years to cross it, and a thought can’t go any faster. I have finished one since I got this big.', hold: 11 },
];

/** nine days of oil, a hundred thousand years */
export const FILLINGS = 4058333;
export const BURN_DAYS = 9;


voices = [
[
"Footprints",
"One person, this morning. Up to the door and back."
],
[
"A ladder",
"Painted on the side: F. OAKE, PLEASE RETURN."
],
[
"Ferrin Oake’s house",
"Shut for the winter. Ferrin went south with the geese in October and left the heating on for the cat."
],
[
"The lake",
"Ice 40 cm at the jetty. Skating as far as the red flags."
],
[
"The spire at Low Haven",
"Lift to the docks, 300 kilometres. Leaves on the hour and takes fifty minutes."
],
[
"House forty-one",
"Built by Ilse Marrow, who has since become the house. Her sister still lives there."
],
[
"The Anselm Road",
"Passenger ship, 3,000 kilometres long, eleven billion aboard. In port until Thursday."
],
[
"The Teller Sea",
"Maud Teller has been this sea for nine hundred years. Swimmers should ask at the harbour first."
],
[
"Ombrel",
"Sixty-one million people. The night market runs from the station to the river."
],
[
"Morning",
"Moves round the ring at 135 kilometres a second."
],
[
"The rim wall",
"Nine hundred kilometres high, to hold the air in. The record for climbing it is forty-one days."
],
[
"The underside",
"Docks, water mains and spare parts. Two million people work down here."
],
[
"The star",
"Hydrogen is drawn off at the poles so that it burns slower. The work started 70,000 years ago."
],
[
"The Halden Choir",
"Forty million people who merged during a concert and haven’t asked to be separated."
],
[
"Plate 88,201,114",
"One occupant, a judge, in the sixth century of the same case."
],
[
"Home",
"The ring, seen from here. The house is on the night side."
],
[
"The tracks",
"Births, letters, court records, music. The innermost track comes round every two hours."
],
[
"The slow ward",
"A hospital. Time runs slower this close in, so patients can wait here while a cure is found."
],
[
"Survey marker 12",
"No stars, no dust, no traffic."
],
[
"A letter",
"Posted eleven years ago by a man at the Tessaly yards. He is asking after his dog."
],
[
"The Combed Garden",
"A nebula. It has been raked into rows for 30,000 years so that its stars will form well apart."
],
[
"A declaration of war",
"From Corrin to Vey, with nine years still to travel. The apology is two years behind it."
],
[
"Earth",
"26,000 light years from the lamp. Still inhabited."
],
[
"The far arm",
"Settled about 9,000 years ago. The first letters home are still on their way."
],
[
"Another galaxy",
"Three flashes and a gap, repeating. First noticed 1,200 years ago. No one has answered yet."
]
]
```

```js
export const COVER = { title: 'Small Stories from a Very Large Place', blurb: 'A pop-up storybook. The stories are a long way apart, but they all happen in the same sky.' };
// Give a chapter a link when it is ready to be read.
export const CHAPTERS = [
  { title: 'One Slow Thought', blurb: 'Somebody who has grown as big as a galaxy tries to remember if they left a lamp on at home.', link: 'https://claude.ai/artifact/8KyeFq4i5KtpNejBC5AC4Q', note: 'About five minutes, with sound' },
  { title: 'The Funeral of a Ship', blurb: 'A ship the size of a city has decided to die. It can’t do that alone, so it has asked Hollis, the one person who voted against it.', link: 'https://claude.ai/artifact/S7yrcD2rW9oaYVj2TXGQmC', note: 'About fifteen minutes, with sound' },
  { title: 'Forty Thousand Years of Mail', blurb: 'Dov missed the ship, so he caught the next one, half an hour behind Ines. It is very slightly slower. They write to each other on the way.', link: 'https://claude.ai/artifact/M1kpVRGgDPWW7ZBxr1K4eP', note: 'About fifteen minutes, with sound' },
  { title: 'The Last Baseline', blurb: 'The last human being nobody has improved lives in a museum. The visitors are very fond of her.', link: 'https://claude.ai/artifact/1j4qfJiPGFyRAeWt97ocSJ', note: 'With sound' },
];

```

## What to send back

One JSON object and nothing else: {"stops": {"house": "...", "valley": "...", "ship": "...", "ring": "...", "swarm": "...", "hole": "...", "empty": "...", "mail": "...", "galaxy": "..."}, "voices": [["title", "text"], ...the same number in the same order...], "ending": {"on": "...", "oil": "...", "count": "...", "low": "...", "light": "...", "thanks": "..."}, "cover": {"book": "...", "slow": "...", "funeral": "...", "mail": "...", "baseline": "..."}}. Use curly apostrophes.
