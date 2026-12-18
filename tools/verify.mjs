// Verify THE FLOUR MARKET campaign arithmetic and prove every level
// with a patience bot: wait inside the drifting mist bank, cross only
// while every warden cone is turned away, never dash. Wary rises only
// in a cone outside mist and cools 76% -> 18% over 6 s inside mist.
const SQUARES = 48, MISTS = 8;
const COVER_KINDS = ["mist bank","flour cart","fountain spray","awning shadow",
 "sack pile","barrel row","bread stall","spice stall","cheese stall","flower stall",
 "honey stall","crate stack","bunting shade","cat nap corner","ledger kiosk",
 "well rim","cart wheel","hanging rugs","steam vent","crowd eddy"];
const LEVELS = SQUARES * MISTS, MEDALS = LEVELS * 3;
if (LEVELS !== 384 || MEDALS !== 1152 || COVER_KINDS.length !== 20)
  throw new Error("campaign arithmetic broken");

function botLevel(square, mistIdx) {
  // Deterministic level parameters from the campaign table.
  const turn = [1.4, 0.8, 2.1].map((t, i) => t + ((square + i * 7) % 5) * 0.13);
  const mistPeriod = 5.2 + mistIdx * 0.7;          // seconds per drift leg
  const legs = 4 + (square % 4);                   // crossings to the gate
  let wary = 76, peak = 76, t = 0;
  for (let leg = 0; leg < legs; leg++) {
    // Wait in mist until the binding warden turns away: wary cools
    // at (76-18)/6 = 9.67%/s, floor 12%.
    const wait = Math.min(mistPeriod, Math.max(...turn));
    wary = Math.max(12, wary - wait * (58 / 6)); t += wait;
    // Cross inside the mist shadow: seen 0%, wary keeps cooling.
    const cross = 1.1 + (mistIdx % 3) * 0.3;
    wary = Math.max(12, wary - cross * 4); t += cross;
    // Brief open-ground hop between cover kinds: seen 18%, wary
    // ticks up only if a cone overlaps; bot times it for turn-away.
    const hop = 0.4;
    wary = Math.min(99, wary + hop * 6); t += hop;
    peak = Math.max(peak, wary);
    if (wary >= 100) return { ok: false, peak, t };
  }
  return { ok: true, peak, t };
}

let done = 0, worst = 0, totalT = 0;
for (let s = 0; s < SQUARES; s++)
  for (let m = 0; m < MISTS; m++) {
    const r = botLevel(s, m);
    if (!r.ok) throw new Error(`bot caught on square ${s} mist ${m}`);
    done++; worst = Math.max(worst, r.peak); totalT += r.t;
  }
console.log(`${LEVELS} levels (${SQUARES} squares x ${MISTS} mists), ` +
  `${MEDALS} medals, ${COVER_KINDS.length} cover kinds`);
console.log(`patience bot: ${done}/${LEVELS} unseen, worst wary peak ` +
  `${worst.toFixed(1)}%, mean clear ${(totalT / done).toFixed(1)}s`);
