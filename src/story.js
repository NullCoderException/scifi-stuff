// Every word in it.
import { place } from './path.js';
import { groundHeight, GROUND_Y } from './ring.js';
import { SUN_POS, HOLE_POS, HOLE_RS, HOLE_AXIS, RING_R, RING_W, AU, LY } from './world.js';

/** Places to stop on the way out. `word` is the piece of the thought that has arrived by then. */
export const STOPS = [
  { s: 1.36, id: 'house', name: 'The house', text: 'I lived here when I was still small enough to live somewhere.', hold: 7.5 },
  { s: 3.55, id: 'valley', name: 'The valley', text: 'There were four hundred neighbours. Some of them had wings. We borrowed each other’s ladders anyway.', hold: 8 },
  { s: 7.35, id: 'ship', name: 'Above the valley', text: 'It was a good place to be from. People were always stopping to look.', hold: 7.5 },
  { s: 9.554, id: 'ring', name: 'The ring', text: 'When one body wasn’t enough I took another, and then a few thousand. We still met for dinner. It took twelve seconds to pass the salt.', hold: 9.5, word: 'did' },
  { s: 11.72, id: 'swarm', name: 'The swarm', text: 'Then I moved into the light itself. Nine hundred billion people live around this star. On a busy day a third of them are me.', hold: 9, word: 'I' },
  { s: 13.566, id: 'hole', name: 'The archive', text: 'What I couldn’t stand to lose, I wrote around the edge of a black hole, where time runs slowest.', hold: 9, word: 'leave' },
  { s: 15.7, id: 'empty', name: 'Nothing', text: 'This part is empty. I’ve kept it that way. Everyone should have some.', hold: 6.5, word: 'the' },
  { s: 17.55, id: 'mail', name: 'Between the stars', text: 'Out here I am mostly post. A joke takes eleven years to land. You learn to tell better jokes.', hold: 9, word: 'light' },
  { s: 21.02, id: 'galaxy', name: 'All of me', text: 'And this is everyone I am. Light needs a hundred thousand years to get across, so I’ve had time for exactly one thought.', hold: 11, word: 'on' },
];

/** nine days of oil, a hundred thousand years */
export const FILLINGS = 4058333;
export const BURN_DAYS = 9;

const ground = (x, z, up = 2) => [x, groundHeight(x, z)[0] + GROUND_Y + up, z];
const ringAt = (deg, z = 0) => { const a = deg * Math.PI / 180; return [RING_R * Math.sin(a), RING_R * (1 - Math.cos(a)), z]; };
const P = (...a) => place(...a).toArray();
const plus = (v, k, d) => [v.x + d.x * k, v.y + d.y * k, v.z + d.z * k];

/** People, mostly. [visible from, to, where, name, what they'd say] */
export const VOICES = () => [
  [0.9, 1.75, [-5.2, -1.3, 2.75], 'Footprints', 'Fresh. Up to the door, and back again.'],
  [0.9, 1.75, [1.1, 1.0, 3.45], 'A ladder', 'Ferrin’s. It’s been here a while.'],
  [2.7, 4.2, ground(1500, -330, 20), 'Ferrin Oake, neighbour', 'Became a flock of geese for the winter. Back in spring, probably.'],
  [2.7, 4.2, ground(3100, 60, 4), 'The lake', 'Has voted eleven years running to stay frozen.'],
  [2.9, 4.7, [14500, 9000, -1900], 'The spire at Low Haven', 'Three hundred kilometres, straight up. The lift has a library in it, and people miss their floor on purpose.'],
  [2.7, 4.0, ground(5200, 420, 60), 'House forty-one', 'Two sisters, one of whom is the house.'],
  [6.7, 8.1, P(7.35, 0.24, 0.36, 0.24), 'Perfectly Good Explanation', 'A ship. Three thousand kilometres long, eleven billion aboard. It only stopped to look at the geese.'],
  [6.3, 8.2, P(7.35, -0.42, -0.42, 1.0), 'The Quiet Sea', 'One person. It took her nine hundred years to learn to be tidal.'],
  [6.3, 8.2, P(7.35, 0.52, -0.45, 1.1), 'Ombrel, a city', 'Nobody is allowed to live here twice. It’s a rule, and also a compliment.'],
  [9.0, 10.3, ringAt(96), 'Morning', 'Always happening somewhere on the ring. There’s a train that stays in it.'],
  [9.0, 10.3, ringAt(188, RING_W / 2), 'The rim wall', 'Holds the air in. Climbed every year by people who could simply float.'],
  [9.0, 10.3, ringAt(-62, 0), 'The underside', 'Where the rain goes, to be rain again.'],
  [11.1, 12.5, SUN_POS.toArray(), 'The star', 'We lift a little off it each year, so that it will last. It’s the longest anyone has looked after anything.'],
  [11.1, 12.4, [SUN_POS.x + AU * 0.62, SUN_POS.y - AU * 0.18, SUN_POS.z + AU * 0.2], 'The Halden Choir', 'Forty million people who liked the same song.'],
  [11.1, 12.4, [SUN_POS.x - AU * 0.34, SUN_POS.y + AU * 0.50, SUN_POS.z - AU * 0.1], 'Plate 88,201,114', 'Runs one mind, a judge. She has been asked for a verdict and has requested a little more sun.'],
  [11.0, 12.4, [0, 0, 0], 'Home', 'That’s the ring. The house is on it. You can’t see the house from here. I’ve tried.'],
  [13.45, 14.1, plus(HOLE_POS, HOLE_RS * 11, { x: 0.45, y: 0.25, z: -0.5 }), 'The grooves', 'Everything anyone ever asked us to remember, written in the fire. The innermost line comes round every two hours.'],
  [13.45, 14.1, plus(HOLE_POS, HOLE_RS * 3.2, HOLE_AXIS), 'The slow ward', 'For people dying of something we expect to cure. An afternoon in there is a century out here. We’re nearly done.'],
  [15.1, 16.4, P(15.7, 0.34, 0.24, 1.0), 'Nothing', 'Protected.'],
  [17.0, 18.2, P(17.55, -0.44, 0.34, 0.9), 'A letter', 'Left eleven years ago. It says to ignore the last letter.'],
  [17.0, 18.2, P(17.55, 0.52, -0.16, 1.0), 'The Combed Garden', 'We planted it for the stars it will be in two million years. None of the gardeners are in any hurry.'],
  [17.0, 18.2, P(17.55, 0.14, 0.52, 1.2), 'A war', 'Due to start in the year 61,204. The declaration hasn’t arrived yet, and neither side lives there any more.'],
  [20.4, 21.5, P(21.02, 0.50, 0.10, 1.0), 'Where we started', 'Twenty-six thousand light years out. The oldest post still has it as the return address.'],
  [20.4, 21.5, P(21.02, -0.60, -0.16, 0.95), 'The far arm', 'Hasn’t heard of me yet. I’m looking forward to it.'],
  [20.7, 21.7, P(21.02, -0.62, 0.62, 9), 'Another galaxy', 'It’s been blinking. Give it time.'],
];

export const LANDMARKS = [[0, 'the lamp'], [3.3, 'the valley'], [6.48, 'a ship'], [9.57, 'the ring'], [11.4, 'the swarm'], [13.54, 'the archive'], [17.3, 'the nearest stars'], [20.98, 'the galaxy']];

const nf = new Intl.NumberFormat('en-GB', { maximumFractionDigits: 0 });
const sig = x => { if (x >= 100) { const k = 10 ** (Math.floor(Math.log10(x)) - 1); return nf.format(Math.round(x / k) * k); } return x >= 10 ? String(Math.round(x)) : String(+x.toPrecision(2)); };
const plural = (n, u) => `${n} ${u}${n === '1' ? '' : 's'}`;
export function sayDistance(m) {
  if (m < 0.995) return plural(sig(m * 100), 'centimetre'); if (m < 1000) return plural(sig(m), 'metre'); if (m < 1e9) return big(m / 1e3, 'kilometre');
  if (m < 9.46e14) return big(m / 1e3, 'kilometre'); return big(m / LY, 'light year');
}
function big(x, u) { if (x >= 1e12) return `${sig(x / 1e12)} trillion ${u}s`; if (x >= 1e9) return `${sig(x / 1e9)} billion ${u}s`; if (x >= 1e6) return `${sig(x / 1e6)} million ${u}s`; return plural(sig(x), u); }
export function sayTime(t) {
  if (t < 1e-6) return plural(sig(t * 1e9), 'nanosecond'); if (t < 1e-3) return plural(sig(t * 1e6), 'microsecond'); if (t < 1) return plural(sig(t * 1e3), 'millisecond');
  if (t < 90) return plural(sig(t), 'second'); if (t < 5400) return plural(sig(t / 60), 'minute'); if (t < 129600) return plural(sig(t / 3600), 'hour'); if (t < 3.2e7) return plural(sig(t / 86400), 'day'); return big(t / 3.15576e7, 'year');
}
