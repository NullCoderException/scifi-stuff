// Every word in it.
import { place } from './path.js';
import { groundHeight, GROUND_Y } from './ring.js';
import { SUN_POS, HOLE_POS, HOLE_RS, HOLE_AXIS, RING_R, RING_W, AU, LY } from './world.js';

/** Places to stop on the way out. `word` is the piece of the thought that has arrived by then. */
export const STOPS = [
  { s: 1.36, id: 'house', name: 'The house', text: 'That’s my old house. I slept in the back and kept an oil lamp lit in the front window.', hold: 7.5 },
  { s: 2.78, id: 'valley', name: 'The valley', text: 'Four hundred of us lived along the lake. The Oake family had wings by then, so they delivered the mail all winter.', hold: 8 },
  { s: 7.35, id: 'ship', name: 'Above the valley', text: 'In the summer, the big ships came in low over the valley. My mother used to make us go outside and wave.', hold: 7.5 },
  { s: 9.554, id: 'ring', name: 'The ring', text: 'Home sits on the inside of a ringworld. I got a second body at nineteen, and by sixty I had thousands. Dinner with myself on the far side had a twelve-second delay.', hold: 9.5, word: 'did' },
  { s: 11.72, id: 'swarm', name: 'The swarm', text: 'Most people around this star gave up having bodies and live as minds inside millions of solar plates. I moved in the year the house turned a thousand.', hold: 9, word: 'I' },
  { s: 13.566, id: 'hole', name: 'The archive', text: 'Solar plates wear out, so we keep our records in the disk around a black hole. This archive is a month’s travel from home.', hold: 9, word: 'leave' },
  { s: 15.7, id: 'empty', name: 'Open space', text: 'Past the archive, there’s nothing for five light years. The first time I crossed that empty stretch, I stayed awake and read most of the way.', hold: 6.5, word: 'the' },
  { s: 17.55, id: 'mail', name: 'Between the stars', text: 'After a while I was living around so many stars that I had to write letters to myself. News of my sister’s wedding took eleven years to arrive.', hold: 9, word: 'light' },
  { s: 21.02, id: 'galaxy', name: 'The galaxy', text: 'This is as big as I got, a whole galaxy. A thought takes a hundred thousand years to cross me, so I’ve finished exactly one since then.', hold: 11 },
];

/** nine days of oil, a hundred thousand years */
export const FILLINGS = 4058333;
export const BURN_DAYS = 9;

const ground = (x, z, up = 2) => [x, groundHeight(x, z)[0] + GROUND_Y + up, z];
const ringAt = (deg, z = 0) => { const a = deg * Math.PI / 180; return [RING_R * Math.sin(a), RING_R * (1 - Math.cos(a)), z]; };
const P = (...a) => place(...a).toArray();
const plus = (v, k, d) => [v.x + d.x * k, v.y + d.y * k, v.z + d.z * k];

/** People, mostly. [visible from, to, where, name, what it says] */
export const VOICES = () => [
  [0.9, 1.75, [-5.2, -1.3, 2.75], 'Footprints', 'One person, this morning. Up to the door and back.'],
  [0.9, 1.75, [1.1, 1.0, 3.45], 'A ladder', 'Painted on the side: F. OAKE, PLEASE RETURN.'],
  [2.2, 3.7, ground(1500, -330, 20), 'Ferrin Oake’s house', 'Shut for the winter. Ferrin went south with the geese in October and left the heat on for the cat.'],
  [2.2, 3.7, ground(3100, 60, 4), 'The lake', 'Ice is 40 cm thick at the dock. You can skate as far as the red flags.'],
  [2.2, 4.4, [14500, 2300, -1900], 'The spire at Low Haven', 'Elevator to the docks, 300 kilometers. Leaves on the hour and takes fifty minutes.'],
  [2.2, 3.7, ground(5200, 420, 60), 'House forty-one', 'Built by Ilse Marrow, who has since become the house. Her sister still lives there.'],
  [6.7, 8.1, P(7.35, 0.24, 0.36, 0.24), 'The Anselm Road', 'Passenger ship, 3,000 kilometers long, eleven billion aboard. In port until Thursday.'],
  [6.3, 8.2, P(7.35, -0.42, -0.42, 1.0), 'The Teller Sea', 'Maud Teller has been this sea for nine hundred years. Swimmers should ask at the harbor first.'],
  [6.3, 8.2, P(7.35, 0.52, -0.45, 1.1), 'Ombrel', 'Sixty-one million people. The night market runs from the station to the river.'],
  [9.0, 10.3, ringAt(96), 'Morning', 'Moves around the ring at 135 kilometers a second.'],
  [9.0, 10.3, ringAt(188, RING_W / 2), 'The rim wall', 'Nine hundred kilometers high, to hold the air in. The record for climbing it is forty-one days.'],
  [9.0, 10.3, ringAt(-62, 0), 'The underside', 'Docks, water mains and spare parts. Two million people work down here.'],
  [11.1, 12.5, SUN_POS.toArray(), 'The star', 'Hydrogen is drawn off at the poles so the star burns slower. The work started 70,000 years ago.'],
  [11.1, 12.4, [SUN_POS.x + AU * 0.62, SUN_POS.y - AU * 0.18, SUN_POS.z + AU * 0.2], 'The Halden Choir', 'Forty million people who merged during a concert and haven’t asked to be separated.'],
  [11.1, 12.4, [SUN_POS.x - AU * 0.34, SUN_POS.y + AU * 0.50, SUN_POS.z - AU * 0.1], 'Plate 88,201,114', 'One occupant, a judge, in the sixth century of the same case.'],
  [11.0, 12.4, [0, 0, 0], 'Home', 'The ring, seen from here. The house is on the night side.'],
  [13.45, 14.1, plus(HOLE_POS, HOLE_RS * 11, { x: 0.45, y: 0.25, z: -0.5 }), 'The tracks', 'Births, letters, court records, music. The innermost track comes around every two hours.'],
  [13.45, 14.1, plus(HOLE_POS, HOLE_RS * 3.2, HOLE_AXIS), 'The slow ward', 'A hospital. Time runs slower this close in, so patients can wait here while a cure is found.'],
  [15.1, 16.4, P(15.7, 0.34, 0.24, 1.0), 'Survey marker 12', 'No stars, no dust, no traffic.'],
  [17.0, 18.2, P(17.55, -0.44, 0.34, 0.9), 'A letter', 'Mailed eleven years ago by a man at the Tessaly yards. He’s asking about his dog.'],
  [17.0, 18.2, P(17.55, 0.52, -0.16, 1.0), 'The Combed Garden', 'A nebula. It’s been raked into rows for 30,000 years so its stars form far apart.'],
  [17.0, 18.2, P(17.55, 0.14, 0.52, 1.2), 'A declaration of war', 'From Corrin to Vey, with nine years still to travel. The apology is two years behind it.'],
  [20.4, 21.5, P(21.02, 0.50, 0.10, 1.0), 'Earth', '26,000 light years from the lamp. Still inhabited.'],
  [20.4, 21.5, P(21.02, -0.60, -0.16, 0.95), 'The far arm', 'Settled about 9,000 years ago. The first letters home are still on their way.'],
  [20.7, 21.7, P(21.02, -0.62, 0.62, 9), 'Another galaxy', 'Three flashes and a gap, repeating. First noticed 1,200 years ago. No one has answered yet.'],
];

export const LANDMARKS = [[0, 'the lamp'], [2.78, 'the valley'], [6.48, 'a ship'], [9.57, 'the ring'], [11.4, 'the swarm'], [13.54, 'the archive'], [17.3, 'the nearest stars'], [20.98, 'the galaxy']];

const nf = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
const sig = x => { if (x >= 100) { const k = 10 ** (Math.floor(Math.log10(x)) - 1); return nf.format(Math.round(x / k) * k); } return x >= 10 ? String(Math.round(x)) : String(+x.toPrecision(2)); };
const plural = (n, u) => `${n} ${u}${n === '1' ? '' : 's'}`;
export function sayDistance(m) {
  if (m < 0.995) return plural(sig(m * 100), 'centimeter'); if (m < 1000) return plural(sig(m), 'meter'); if (m < 1e9) return big(m / 1e3, 'kilometer');
  if (m < 9.46e14) return big(m / 1e3, 'kilometer'); return big(m / LY, 'light year');
}
function big(x, u) { if (x >= 1e12) return `${sig(x / 1e12)} trillion ${u}s`; if (x >= 1e9) return `${sig(x / 1e9)} billion ${u}s`; if (x >= 1e6) return `${sig(x / 1e6)} million ${u}s`; return plural(sig(x), u); }
export function sayTime(t) {
  if (t < 1e-6) return plural(sig(t * 1e9), 'nanosecond'); if (t < 1e-3) return plural(sig(t * 1e6), 'microsecond'); if (t < 1) return plural(sig(t * 1e3), 'millisecond');
  if (t < 90) return plural(sig(t), 'second'); if (t < 5400) return plural(sig(t / 60), 'minute'); if (t < 129600) return plural(sig(t / 3600), 'hour'); if (t < 3.2e7) return plural(sig(t / 86400), 'day'); return big(t / 3.15576e7, 'year');
}
