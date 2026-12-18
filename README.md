# THE FLOUR MARKET

[![make.fun](https://make.fun/badge/best-stealth-game-20261216-1200.svg)](https://make.fun/c/best-stealth-game-20261216-1200)
[![rank](https://make.fun/badge/best-stealth-game-20261216-1200/Abkhas/stealth-vm63-flourmarket-20261218/rank.svg)](https://make.fun/c/best-stealth-game-20261216-1200)
[![reward](https://make.fun/badge/best-stealth-game-20261216-1200/Abkhas/stealth-vm63-flourmarket-20261218/reward.svg)](https://make.fun/c/best-stealth-game-20261216-1200)

**She hunts your flour prints — you are not there.**
Walk backwards through the flour dust of a dawn market and your
white prints point the wrong way: MARA the tall stallholder-warden
follows them to a dashed ghost by the flour sacks while you stand
hidden in a drifting mist bank. BANK $180 safe (seen 0%), CARRY
$360 past her (seen 18%, caught = lose it all), or WAIT for the
mist to drift over the stall (seen 0%, toll −$20, mist in 2.6 s).
No free safe move, and the prices are printed on the rail before
you commit.

Safe ground and danger are opposites at a glance: mist is a
near-white bank inside a dashed cyan boundary with a forecast
arrow and timer, the wardens' vision cones are saturated red with
white edges, and the cobbled square is bright warm stone — white
prints and white mist are hidden, red is seen. Three named
stallholder-wardens at cover scale, each with a turn chip on the
board: MARA (tall hat, red scarf, turns 1.4 s), TOLL (broad,
lantern, looks away 0.8 s), VESK (hunched, gold scarf, turns
2.1 s). Peaking at 76% wary is a near miss: MARA remembers, hunts
the wrong sacks, and hiding in the mist cools wary 76% to 18% in
6 s — the WARY plate on the rail names her, the percent, the
seconds and the action.

**384 levels (48 squares × 8 mists), 1,152 medals, 20 kinds of
cover** — every count summed from the campaign data by
`tools/verify.mjs`, which also runs a patience bot (wait in the
mist, cross only while every cone is turned away, never dash)
through **all 384 levels unseen**, worst wary peak 76.0%.

Play: WASD/arrows move, Shift dash (loud), 1 BANK, 2 CARRY,
3 WAIT (toll −$20), R retry, N next level. Serve the folder and
open `game/index.html` in a desktop browser; no network, no
build. Verify with `node tools/verify.mjs`; re-render the judge
screenshots with `python3 tools/render-screenshots.py`.
