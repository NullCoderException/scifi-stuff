// Where every date and colour in the story comes from. Two ships, one road, slightly different speeds.
export const TRIP = 40000;                 // light years, and so near enough years, as Farrow counts them
export const GAMMA = { dov: 538, ines: 1614 };
export const LATE = 0.5 / 24;              // days
const Y = 365.25;

/** Years aboard for the whole trip. */
export const aboard = w => TRIP / GAMMA[w];
/** What Farrow's calendar says when somebody aboard has been gone `y` years. */
export const farrowYear = (w, y) => y * GAMMA[w];
/** Hours between his last light and hers: how far behind her he docks, in days at Farrow. */
export const GAP = TRIP * Y * (1 / (2 * GAMMA.dov ** 2) - 1 / (2 * GAMMA.ines ** 2)) + LATE;
/** Her note leaves the platform as she docks and meets him halfway. Minutes left on his clock. */
export const NOTICE = GAP / 2 / GAMMA.dov * 1440;
/** The last thing of his to catch her aboard was written when he'd been gone this many years. */
export const CAUGHT = (TRIP * Y / (2 * GAMMA.ines ** 2) - LATE) * 2 * GAMMA.dov / Y;
/** The day, after she docks, that a letter he wrote in year `y` lands on the platform. */
export const landsOn = y => y * Y / (2 * GAMMA.dov) + LATE - TRIP * Y / (2 * GAMMA.ines ** 2);
/** One letter each Sunday. */
export const SUNDAYS_LEFT = Math.floor((aboard('dov') - CAUGHT) * Y / 7);
/** The colour of the start of the universe, seen from the front window. */
export const LAMP_K = w => 2.725 * 2 * GAMMA[w];
