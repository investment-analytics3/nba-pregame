# Game Boards (NBA + NFL) — project guide for Claude

Owner: the account holder (GitHub user `investment-analytics3`). Keep this repo
anonymous: no personal names, emails or locations in code, docs, data or commits.

## What it is

A free, fully automated pregame board for a moneyline NBA system. Python on GitHub
Actions pulls free data, scores every game (six pass/fail rules + a 40-point
Analysis Score), publishes an interactive page on GitHub Pages, emails it and sends
a phone alert. No AI runs in the daily pipeline; Claude is only used to change code.

- Landing page (L0, both sports): https://investment-analytics3.github.io/nba-pregame/  (`docs/index.html`, static)
- NBA board (latest): https://investment-analytics3.github.io/nba-pregame/nba/
- NFL board: https://investment-analytics3.github.io/nba-pregame/nfl/ · results: .../nfl/results.html
- NFL design spec (Claude Doc): https://claude.ai/artifact/A4Q6Nana5hMZYbJCSVNix2
- College basketball board: https://investment-analytics3.github.io/nba-pregame/cbb/ · live: .../cbb/game.html · results: .../cbb/results.html · spec (Claude Doc): https://claude.ai/artifact/1Kbd5AT6nBPU8ep6hph434 · backtest: `scripts/cbb_backtest.py` → `data/cbb/backtest.json`
- NHL board: https://investment-analytics3.github.io/nba-pregame/nhl/ · live: .../nhl/game.html · results: .../nhl/results.html · spec (Claude Doc): https://claude.ai/artifact/KnjF51pVAexeZGvjUrMCNX · backtest: `scripts/nhl_backtest.py` → `data/nhl/backtest.json`
- College football board: https://investment-analytics3.github.io/nba-pregame/cfb/ · results: .../cfb/results.html · spec (Claude Doc): https://claude.ai/artifact/GjAffxfWQBwayGjJ4s4gGc · backtest: `scripts/cfb_backtest.py` → `data/cfb/backtest.json` (+ `_games.csv`); early entry (end Q1 / half / end Q3 vs in-game WP, Nov 10: no edge vs a fair price; next = log real Kalshi prices): `scripts/cfb_early_backtest.py` → `data/cfb/early_backtest.json`; data = sportsdataverse `espn_cfb_pbp` release (reachable from the workspace) + cfbfastR-data schedules
- Results tracker: https://investment-analytics3.github.io/nba-pregame/results.html
- Design spec (Claude Doc): https://claude.ai/artifact/TQV7dXo9KQM8aEmEEh8v8c
- Original visual mockup (Claude Design): https://claude.ai/artifact/6NEsvvN1QmSv4QMxC2hCyu

## Layout

| Path | Purpose |
|---|---|
| `nba/espn.py` | ESPN public JSON: scoreboard, odds (DraftKings), box scores, injuries, BPI, closing lines (`pickcenter`) |
| `nba/injury_report.py` | Official NBA injury report PDF (ak-static.cms.nba.com), parsed by column x-position |
| `nba/metrics.py` | eFG%, opp eFG%, off/def efficiency, net rating from box scores; season + last-3; ranks 1-30 |
| `nba/power.py` | Power-rank consensus: own net-rating rank + ESPN BPI (daily) + NBA.com weekly (half weight) |
| `nba/scoring.py` | Qualification tiers (Qualified / Watch list / No track), the 40-point Analysis Score, pill colors, `LIVE_TIERS` |
| `nba/board.py` | Page data, rule-based written summaries, snapshots, "what changed", rendering |
| `nba/results.py` | Grades sent boards into `data/results.json`; CSV export (2 rows per game) |
| `nba/notify.py` | Gmail SMTP (app password) and ntfy.sh phone alerts |
| `scripts/update_data.py` | 3 AM catch-up of box scores, metrics, power ranks |
| `scripts/build_slate.py` | Builds + scores a day's slate (`build(day, retro=True)` rebuilds a past day from pre-tip data) |
| `scripts/board_decide.py` | When to send: board 12 PM weekdays / 10 AM weekends, Final 90 min before first tip |
| `scripts/run_board.py` | Publishes `docs/nba/index.html` + `docs/boards/<date>-<kind>.html`, emails, alerts, logs snapshot (the site root is the landing page) |
| `scripts/update_results.py` | Grades games, writes `docs/results.html` and `docs/results.csv` |
| `scripts/rebuild_days.py` | Rebuilds unsent past days as "rebuilt" boards |
| `scripts/scheduler.py` | The 15-minute tick's decisions: nightly (catch-up), board/final, live, evening preview of tomorrow |
| `docs/live/engine.js` | Live grading engine (runs, answers, control, closers, A+/A/B/C, gates). ONE file used by the Live page (browser) and the tracker/backtest (Node) |
| `docs/live/index.html` | Live L2 page (`live/?g=<id>`): grades in the browser from ESPN (CORS open); Kalshi comes from `live.json` |
| `docs/live/context.json` | Today's tracked games + closers (+ season pts/min), written by `scripts/live_context.py` (called by run_board) |
| `scripts/live_tracker.js` | Live tracker (live.yml): polls ESPN + Kalshi every 45 s, max 2 alerts/game (end of 3rd; first BET), force-pushes `live.json` to the `live-data` branch, writes `data/live/<date>.json` |
| `scripts/live_backtest.js` | Replays the season through the engine at checkpoints → `data/live/backtest.json`; drafts `data/closers.json` (keeps entries not marked `"source":"draft"`) |
| `templates/` | `board.html.j2` (interactive L1/L2 page, live chips, Pregame/Live tabs), `email.html.j2`, `results.html.j2` |
| `data/` | Committed state: `team_games.csv`, `player_games.csv`, `metrics.json`, `power.json`, `slates/`, `board_log.json`, `results.json` |
| `tests/` | `python -m unittest discover -s tests -v` (rules, schedule, grading, scheduler) and `node --test tests/engine.test.js` (live engine) |

## NFL (separate pipeline: own folder, workflows and concurrency group; never touches NBA files)

| Path | Purpose |
|---|---|
| `nfl/sources.py` | nflverse play-by-play / snap counts (GitHub releases) and schedule (`games.csv`: ESPN ids, rest, neutral, lines); team-code maps ESPN↔nflverse↔Kalshi |
| `nfl/metrics.py` | Four core metrics (off EPA/play, off success, def EPA allowed, def success allowed), season + last 3, ranks 1-32, as of a week (no hindsight); official net EPA; SHADOW adjusted edge; records, QBs, key starters |
| `nfl/scoring.py` | Tiers (Qualified / Watch list / No track) + gates, 40-point hero score, official stat edge (one +0.35 bar), flags, Under gate, pregame call |
| `nfl/power.py` | Power rankings: ESPN FPI (daily, FITT powerindex) + NFL.com weekly article (`rankedCards` JSON), consensus = average re-ranked 1-32; opponent power gate |
| `nfl/espn.py`, `nfl/kalshi.py` | ESPN week scoreboard, DK open/current lines, game-day injuries, FPI; Kalshi `KXNFLGAME` prices |
| `nfl/board.py` | Builds the week's board → `docs/nfl/index.html`, `docs/nfl/summary.json` (landing), `data/nfl/context.json` (logger), `data/nfl/boards/<season>-w<week>.json` |
| `nfl/early_path.py` | Early blowout path grading (halftime, end of 3rd) — same rules as the 2024-25 backtest |
| `scripts/nfl_scheduler.py` | What's due each tick: build (hourly on game days, daily otherwise), alert (first game-day build), grade (daily), live |
| `scripts/nfl_build.py` | Build + publish; `--alert` sends one ntfy push (game days only) |
| `scripts/nfl_live.py` | Checkpoint logger (shadow): halftime, end of 3rd, 4th 10:00, 4th 6:00 — score, lead, real Kalshi price, ESPN win %, live engine grade; publishes live Kalshi prices to the `nfl-live-data` branch (`prices.json`) for the Live page; phone alerts for tracked games (end of 3rd + first bet signal) |
| `docs/nfl/engine.js` | NFL live engine (runs/answers, control 3 of 5, momentum + fake comeback, QB closer, windows, A+/A/B/C + gates, early-path read). ONE file for the Live page (browser) and the logger (`scripts/nfl_engine_cli.js`, Node). Tests: `node --test tests/nfl_engine.test.js` (fixture: CIN@ATL 2026 W9) |
| `docs/nfl/ep.json`, `scripts/nfl_ep_table.py` | Expected points by down × distance × field position (nflverse 2024-25). ESPN has no EPA: the engine estimates EPA = EP after − EP before (TD 7, opp TD −7, safety −2); success = EPA > 0. Matches nflverse within ~0.05 EPA/play per team-half |
| `docs/nfl/game.html` | NFL Live page (`nfl/game.html?g=<espn id>`; list without `g`): grades in the browser from ESPN, refreshes every 30 s |
| `scripts/nfl_grade.py` | Next day: grades logged checkpoints from nflverse (control 3 of 5, QB edge, defense) + results |
| `scripts/nfl_backtest.py` | The Nov 8 2024-25 backtest (one-off; not scheduled) |
| `templates/nfl_board.html.j2`, `docs/nfl/live.html`, `docs/site.css` | NFL pages + shared stylesheet (landing, NFL) |

Workflows: `nfl.yml` (the NFL tick, dispatched by the NBA Scheduler's last step every 15 min; concurrency `nfl-data`;
inputs `force_build`, `send`), `nfl-live.yml` (logger; concurrency `nfl-live`), `nfl-probe.yml` (raw ESPN/Kalshi samples →
`dev-nfl-samples` branch). Requirements: `requirements-nfl.txt` (pandas, pyarrow). nflverse is reachable from Claude's
workspace; ESPN and Kalshi are not (test with workflows).

NFL rules (spec "NFL Stat Edge v2", decisions Nov 8 2026):
- Official edge unchanged: net EPA = off EPA/play − def EPA/play allowed (all scrimmage plays, nflverse = RBSDM method);
  gap must clear +0.35 for EVERY favorite, whatever the spread (owner Nov 9: no large-favorite bar, no max spread).
  nflverse replaces Muffed as the source (owner approved Nov 9). QB reset (regular QB out or <100 dropbacks) caps at Lean.
- Tiers (owner Nov 10, same as NBA; nfl/scoring.py `qualification(fav, dog, score)`): Qualified = hero score 28+ (route A)
  OR last-3 mismatch (route B: last 3 fav top 10 in >= 3 of 4 AND dog ranks 23-32 in >= 3 of 4; season fav top 15 in all
  four AND dog top 10 in none). Watch list = 18-27. No track = the rest. Gates on every tier: injury (fav key starter
  Out/Doubtful, or no injury info; owner Nov 10: injured reserve / PUP / NFI / suspension = `scoring.LONG_TERM`, never
  blocks or costs health points, listed as `key_long_term`; a regular QB there still triggers the QB reset) and power (underdog top 10 in ANY power ranking: consensus, ESPN FPI, NFL.com; the
  fail note and a red flag name it; no power data = passes). The old six checks are `context` only. `tracked` =
  Qualified + Watch list (Live page, checkpoint log); `alerts` = Qualified only (phone pushes, `nfl_live.push_ok`).
  Call: Qualified -> Edge clears / Track, edge short / Lean (QB cap); Watch list -> "Watch list"; else No track.
  Board (Nov 10; grouped by day Nov 11, owner): L1 = one header per day (Pacific date of kickoff, earliest first), each with
  Qualified / Watch list / Did not qualify; then one Played section at the bottom, also by day, earliest first (same on the
  college football board); cards open an L2 view (`#g-<id>`) with
  Pregame/Live tabs (Live = `nfl/game.html?g=<id>`), "How it qualifies", score, pills, details. Metric pills (owner Nov 15, as NHL/college;
  template `H2H`): rows read across, favorite season / last 3 vs underdog season / last 3: offense vs defense and defense vs
  offense, for EPA/play and success rate (rows: off EPA, off SR, def EPA, def SR; offense first); colors unchanged. Matchups (owner Nov 15, INFORMATION ONLY, tiers unchanged;
  `scoring.matchups`, `MATCHUP_PAIRS`): spread 7+ games, last-3 SUCCESS RATE, fav top 10 vs dog 23-32 in defense vs defense,
  defense vs offense or offense vs defense; last-3 cells outlined + a Matchup line ("Pregame: favorites won 89% (140-18), vs
  75% without. Leading at halftime they held 98%, after the 3rd 98% (2021-26)"). Backtest `scripts/nfl_matchup_backtest.py`
  (1,216 games): EPA/play matchups and offense vs offense add nothing beyond the spread; under 7 points nothing separated. Board pills (Nov 10, as NBA): L2 WW green / split yellow / LL red and PR
  (consensus) 1-10 green / 11-22 yellow / 23-32 red for the favorite; flipped for the underdog. Hero score 40: fav 16 (top 5 = 2, 6-10 = 1), dog 16 (outside top 10 = 1,
  ranks 23-32 = 2), health 4 (QB active 2, other key starter 1, interior OL 1; 0 without injury info), home 1, rest 1 (fav off
  a bye, or dog on a short week while the fav isn't), form 2 (fav last 2). Bands red 0-17, yellow 18-27, green 28-40.
- Adjusted edge = SHADOW only (10-90% WP plays, opponent-adjusted, 0.6/0.4, recency 60/40 last 4); weights not approved.
- Early path (shadow until the owner reviews real Kalshi prices): halftime through end of 3rd (end of Q1 dropped);
  fav up 10+, both defensive metrics top 10 season AND last 3, control 3 of 5, QB edge. Also log "control + QB, any defense".
- Live grading (spec "Live grading", built Nov 8; shown on the Live page, logged, alerts below): run = two straight
  scores for 10+ unanswered, or take the lead and score again; answer = any score after it; strong answer (TD or 10+) needed for A.
  Control = 3 of 5 from the 3rd quarter on (est. EPA/play, success, 3rd-down rate, sacks, avg start field pos). QB +2 top-10
  EPA/db playing well, +1 starter, 0 backup or 2+ turnovers; unclear (another passer 2+ of last 8 dropbacks) caps B in the window.
  Windows: half scout, end of 3rd lean, 4th 15:00-10:00 primary, 10:00-6:00 confirm, 6:00-5:00 last, under 5:00 read only.
  Gates: no answered run = B max; trailing A = no bet; one-score + no QB edge + trading runs = C; 2+ 4th-quarter turnovers = down one;
  lock = answered + lead > 8 + control. Phone alerts ON (owner Nov 9), tracked games only, max two per game: end of 3rd
  (engine read + Kalshi) and the first BET signal in 4th 15:00-5:00 (`nfl_live.py` `end3_alert`/`bet_check`; `entry.alerts`
  stops repeats across restarts; `nfl-live.yml` input `send=false` or `--no-alert` silences tests). Early path stays unalerted.
- Owner confirmed Nov 9: rest point only when the favorite has more rest than a short-week underdog; no injury info = 0 health.
- Analyst readouts (Nov 10, NFL + college, as NBA): L2 bottom panel for tracked games (`readoutPanel`), from
  `data/nfl/readouts/<date>.json` / `data/cfb/readouts/<date>.json` (format: the README in each; loaded by `attach_readouts`).
  Written by the owner's Claude scheduled task "Football analyst readouts" (daily 5:43 AM PT for that day's games; head starts
  owner Nov 10: Friday also writes Saturday college, Saturday also writes Sunday NFL; game day refreshes the file), which commits only those files and dispatches `nfl.yml` / `cfb.yml` with force_build=true, send=false.
  `send=false` runs never mark the game-day push as sent (nfl.yml/cfb.yml). Information only.
- Expert ATS picks (CBS, Bleacher Report, Covers, SI, Yahoo): no feed and no scraping in the pipeline. The owner's Claude
  scheduled task "NFL expert picks" (Thu + Sat 9:43 AM PT) reads the week's articles, writes `data/nfl/votes/<season>-w<WW>.json`
  (format: `data/nfl/votes/README.md`) and dispatches `nfl.yml`. The board shows them as information only.

## College football (separate pipeline like the NFL: own folder, workflows, concurrency groups `cfb-data`, `cfb-live`)

| Path | Purpose |
|---|---|
| `cfb/sources.py` | sportsdataverse `espn_cfb_pbp` release (ESPN plays with EPA, weekly) + cfbfastR-data schedules (FBS flags); cached in `data/cfb/cache/` (git-ignored) |
| `cfb/metrics.py` | Four metrics season + last 3, ranked among FBS (138), as of a week; records/last results; regular QB (most dropbacks) + key players (QB, top rusher, top 2 targets) |
| `cfb/scoring.py` | Hero score, tiers, gates, call (rules below) |
| `cfb/espn.py`, `cfb/kalshi.py` | ESPN college scoreboard (`groups=80`), summaries, FPI (FITT powerindex), AP/CFP rankings; Kalshi `KXNCAAFGAME` (match by ESPN codes, else date + team names) |
| `cfb/board.py` | Weekly board → `docs/cfb/index.html`, `summary.json`, `context.json` (also `data/cfb/`), `data/cfb/boards/`, tier locks `data/cfb/locks.json` |
| `scripts/cfb_scheduler.py`, `cfb_build.py`, `cfb_live.py` | Tick decisions; build (+ game-day push); checkpoint logger (Kalshi prices) + pushes |
| `templates/cfb_board.html.j2`, `docs/cfb/game.html`, `docs/cfb/live.html` | Board (L1 + L2), Live page (uses `docs/nfl/engine.js` + `ep.json`), price log |
| `scripts/cfb_backtest.py`, `scripts/cfb_early_backtest.py`, `scripts/cfb_probe.py` | One-off backtests; probe (raw ESPN/Kalshi → `dev-cfb-samples` branch, `cfb-probe.yml`) |

Workflows: `cfb.yml` (tick, dispatched by the NBA Scheduler after the NFL step; inputs `force_build`, `send`), `cfb-live.yml`
(logger; inputs `once`, `send`). Tests: `tests/test_cfb.py`.

College rules (owner decisions Nov 10 2026, spec "College Football Board"):
- POSTSEASON (owner Nov 29 2026, until `scoring.POSTSEASON_OPEN_UNTIL` = Feb 1 2027, then automatic): every FBS-vs-FBS game
  with a line, any spread (conference title games, bowls, CFP); same tiers, Live tracking and pushes; analyst readouts for EVERY board game whatever the score (owner Nov 29;
  `readout_ok` and the page flag `readout_all`) (`scoring.in_band(spread, today)`, `range_label`/`range_short` on the page and landing card). Bowls/CFP: both sources call
  them postseason week 1; `sources.POST_OFFSET` = 20 renumbers them as board week 21 ("Bowls & CFP", ESPN seasontype 3) so
  stats stay in order; the last regular week (Army-Navy) also shows the bowls already scheduled. A scheduled reminder
  ("College football: back to -10 to -20") fires Feb 1 2027. Results page line buckets: under 10 / 10-20 / over 20.
- Games (regular season): FBS vs FBS, spread favorite -10 to -20 inclusive (ESPN/DraftKings line). Weekly board from Sunday (spreads settle
  by Tuesday), refreshed morning (7 AM PT) + evening (6 PM PT), hourly on game days, every 15 min when an unlocked game kicks
  off within 75 min; tier LOCKS 1 h before kickoff (`locks.json`); games leaving the range drop off unless locked.
- Ranks among 138 FBS: strong 1-25 (elite 1-10), weak 114-138. Hero 40: fav 16 (1-10 = 2, 11-25 = 1), dog 16 (26-113 = 1,
  114+ = 2), health 4 (QB 2, other key player 1, OL 1 always: no OL data), home 1, rest 1, form 2. Qualified = 28+ OR last-3
  mismatch (fav last-3 top 25 in >= 3 of 4, dog last-3 114+ in >= 3 of 4, fav season top half 1-69 in all four, dog season
  top 25 in none). Watch list 18-27. Gates: injury = fav key player newly Out/Doubtful (out for season/IR/suspension never
  count); NO injury report = yellow warning only, health assumed full (ESPN shows no college injury lists); power = dog in
  AP Top 25, CFP or FPI top 25. PR pill = consensus of ESPN FPI + our net EPA rank (owner chose this over SP+; no key).
  Call: Qualified / Lean (QB cap) / Watch list / No track.
- Live: Qualified + Watch list tracked; logger records end of 1st, halftime, end of 3rd with REAL Kalshi price + ESPN WP,
  then the final (`data/cfb/live/<season>.json`, `docs/cfb/live.json`); pushes Qualified only: end of 3rd + first BET.
  Backtest: pregame tiers ~ spread-implied win rate; at every checkpoint win rate ~ fair price (in-game WP); the price log
  is there to find out whether Kalshi sells these leads below fair. Review after 3-4 weekends.
- Defense hold check (owner Nov 15, information only, never a bet; `scoring.DEF_HOLD_*`): every board game (any tier) whose
  favorite is top 10 in defensive EPA allowed over its last 3 (`def_hold`, `fav_def_rank_l3` in the context) is followed by
  the logger; up 8-14 at halftime or the end of the 3rd = checkpoint marked `dhold` + a push (`dhold_half` / `dhold_q3`, once,
  not when late). Backtest 2022-26: 16 of 17 at halftime, 17 of 17 at the end of the 3rd (weak defenses 90-91%, ESPN WP ~94%).
  Live page panel + list chip ("Top-10 D #n"); price log shows each level's record vs avg Kalshi. Matchup splits (offense vs
  offense etc., last 2/3/season) were tested Nov 15 and don't separate college games: the spread already prices them.
- Board grid (owner Nov 15, as NHL/CBB; template `pills()` / `H2H`): rows read across, favorite season / last 3 vs underdog
  season / last 3: offense vs defense in EPA/play then success rate, then defense vs offense in both (offense rows first); colors unchanged. No
  matchup outlines (they don't separate college games); the outline marks the defense hold check (fav last-3 defensive EPA
  top 10) with a "Defense hold check" line, which also says these favorites won 82% pregame (same as the rest: the edge is
  in holding 8-14 point leads).

## College basketball (separate pipeline like the NFL/CFB: own folder, workflows, concurrency groups `cbb-data`, `cbb-live`)

| Path | Purpose |
|---|---|
| `cbb/sources.py` | sportsdataverse team/player box-score releases (file year = season end: 2026-27 = 2027; cached in `data/cbb/cache/`, git-ignored) + ESPN catch-up for games the release lacks (`data/cbb/catchup/<date>.json`, committed); D-I teams from ESPN `groups=50` (`data/cbb/d1.json`) |
| `cbb/metrics.py` | NBA metrics (eFG%, Off/Def Eff, Opp eFG%, net; possessions with FT factor 0.475), D-I vs D-I games only, ranked among D-I (365); records/last 3 count every game; key players (as NBA); `b2b` = played yesterday |
| `cbb/scoring.py` | Analysis Score, tiers, gates, early-season cap (rules below) |
| `cbb/espn.py`, `cbb/kalshi.py` | ESPN D-I scoreboard/summaries/BPI (FITT powerindex, limit=400)/AP poll; Kalshi `KXNCAAMBGAME` (event `KXNCAAMBGAME-26NOV11FDUETAM`, codes = ESPN abbrs, else date + names) |
| `cbb/board.py` | Daily board → `docs/cbb/index.html`, `summary.json`, `context.json` (also `data/cbb/`), `data/cbb/boards/<date>.json`, tier locks `data/cbb/locks.json` |
| `scripts/cbb_scheduler.py`, `cbb_build.py`, `cbb_live.py`, `cbb_engine_cli.js` | Tick decisions; build (+ daily push); checkpoint logger (halftime, 2nd half 10:00; Kalshi + ESPN WP) + pushes |
| `docs/cbb/engine.js` | Live engine = the NBA engine adapted to two 20-min halves (`CbbEngine`); Live page `docs/cbb/game.html`, price log `docs/cbb/live.html`, prices on the `cbb-live-data` branch |
| `scripts/cbb_backtest.py`, `cbb_odds_history.py`, `cbb_probe.py` | One-off backtest (2025-26; closing DK lines from archived ESPN summaries in hoopR-mbb-raw, `data/cbb/backtest_odds_2026.csv`) → `data/cbb/backtest.json`; probe → `dev-cbb-samples` (`cbb-probe.yml`) |

Workflows: `cbb.yml` (tick, dispatched by the NBA Scheduler after the college football step; inputs `force_build`, `send`),
`cbb-live.yml` (logger; inputs `once`, `send`). Tests: `tests/test_cbb.py`, `node --test tests/cbb_engine.test.js`.

College basketball rules (owner decisions Nov 11 2026; spec "College Basketball Board"):
- Games: men's D-I vs D-I, spread favorite -10 to -20 inclusive (ESPN/DraftKings). Daily board: today's games (ET) until
  every in-range game today is final (from 12 PM PT), then tomorrow's as a preview; hourly on game days, every 15 min when
  an unlocked game tips within 75 min; tier LOCKS 1 h before tip. One phone push a day at board time (weekdays 12 PM PT,
  weekends 8 AM PT), only when a game today is Qualified.
- Ranks of ~365: strong 1-50 (elite 1-20), weak = bottom 50 (316+). Analysis Score 40 (NBA parts): fav metrics 16 (1-20 = 2,
  21-50 = 1), dog metrics 16 (outside top 50 = 1, 316+ = 2), net 2, last-3 form 2, power 1 (fav consensus top 50 and dog
  bottom 50), home 1, health 1, rest 1 (fav didn't play yesterday). Qualified = 28+ OR last-3 mismatch (fav last-3 top 50 in
  >= 3 of 4, dog last-3 316+ in >= 3 of 4, fav season top half 1-182 in all four, dog season top 50 in none). Watch list 18-27.
- Early season (owner Nov 11): until Dec 15 (`scoring.CUTOVER`, from the backtest: net-rank correlation with the final ranks
  reaches ~0.85 by mid-December) every game that would qualify is held on the Watch list (`would_qualify`).
- Gates: power = dog in the AP Top 25 or ESPN BPI top 50 → No track. Injury: ESPN has no college injury lists, so no list =
  yellow warning only (health assumed full); a key player listed Out/Doubtful would block. PR pill = consensus of BPI + own net.
- Live: Qualified + Watch list tracked; logger records halftime and 2nd half 10:00 (the NBA's end of the 3rd) with REAL
  Kalshi price + ESPN WP (`data/cbb/live/<season>.json`, `docs/cbb/live.json`); engine windows: 1st half scout, 2H 10:00-8:00
  lean (checklist: lead 10+, opp eFG/Def Eff top 50 last 3 + tonight, closer active < 4 fouls, no unanswered dog run, dog not
  hot from 3, fav didn't play yesterday), 8:00-6:00 primary, 6:00-4:00 confirm, under 4:00/OT read only. Closers = auto.
  Pushes Qualified only: 2H 10:00 + first BET.
- Backtest 2025-26 (894 games): favorites won 90.4% vs DK price 91.2%; Qualified 10-0 (price ~94%); Watch list 92% vs 92%;
  tracked favorites up 10+ at 2H 10:00 won 200/200 (ESPN WP ~98.5%). Review Kalshi price logs after a few weeks.
- Board grid (owner Nov 15, as NHL; `scoring.GRID`, card + L2 heat map + bars): rows read across, favorite season / last 3
  vs underdog season / last 3: offense vs defense, shooting vs shot D, defense vs offense, shot D vs shooting (offense rows first, owner Nov 15); colors unchanged.
  Matchups (`scoring.matchups`, INFORMATION ONLY, tiers unchanged): fav top 50 / dog bottom 50 over the last 3 in offense vs
  offense, defense vs defense or fav defense vs dog offense; last-3 cells outlined + a Matchup line. Backtest (spread pool
  2025-26): any of the three 98-7 (93%) vs 90% without; fav offense vs dog defense 88% (shown, doesn't count). Line also says
  leads held 98% at halftime and at 2H 10:00 (no-matchup games 97%).
- Analyst readouts: `data/cbb/readouts/<date>.json` (format: README there), owner's Claude scheduled task "College hoops
  analyst readouts" (5:13 AM + 10:13 PM PT; tracked or score over 20, no cap since Nov 25), commits only that file and dispatches `cbb.yml`
  force_build=true, send=false. The readout's injury line is the only injury check.

## NHL (separate pipeline like the others: own folder, workflows, concurrency groups `nhl-data`, `nhl-live`)

| Path | Purpose |
|---|---|
| `nhl/sources.py` | sportsdataverse fastRhockey releases (`nhl_pbp_full` play-by-play with expected goals per shot, `nhl_schedules`, player boxes; file year = season end), cached in `data/nhl/cache/` (git-ignored) |
| `nhl/metrics.py` | Four metrics, season + last 5, ranked 1-32, as of a date: 5v5 expected-goals share (xGF%), 5v5 expected goals against per 60 (xGA/60, team defense apart from the goalie; lower = better; owner Nov 13 replaced Corsi), goaltending (goals saved above expected), special teams (PP% + PK%); + offense 5v5 xG FOR per 60 (`xgf60`, `RANKED`, owner Nov 15: ranked + shown, NOT scored); records, L3, regular goalie, key skaters; own daily rank (xGF% rank + points-% rank) |
| `nhl/power.py` | Consensus power rank = average of own daily rank + ESPN weekly + NHL.com weekly (`data/nhl/power/<date>.json`, written by the owner's Claude task "NHL power rankings", Tue 10:47 AM PT; a list older than 10 days is dropped), ranks logged daily (`data/nhl/power_log.json`) |
| `nhl/scoring.py` | Range filter, Analysis Score, tiers, goalie/back-to-back caps (rules below) |
| `nhl/espn.py`, `nhl/kalshi.py` | ESPN scoreboard (moneyline text, probable goalies), summaries, injuries; Kalshi `KXNHLGAME` |
| `nhl/board.py` | Daily board → `docs/nhl/index.html`, `summary.json`, `context.json` (also `data/nhl/`), `data/nhl/boards/<date>.json`, tier locks `data/nhl/locks.json` |
| `scripts/nhl_scheduler.py`, `nhl_build.py`, `nhl_live.py`, `nhl_engine_cli.js` | Tick decisions; build (+ daily push); checkpoint logger (end of 1st, end of 2nd, 3rd 10:00; Kalshi price) + pushes |
| `docs/nhl/engine.js` | Live engine (`NhlEngine`): period readouts, control = expected-goals/shot-attempt share over the last 20 min (small xG model fitted on 2025-26 shots, run on ESPN shot coordinates), runs/answers, decision window; Live page `docs/nhl/game.html`, price log `docs/nhl/live.html`, prices on the `nhl-live-data` branch |
| `scripts/nhl_backtest.py`, `scripts/nhl_probe.py` | One-off backtest 2024-26 (closing DraftKings moneylines via ESPN for 2025-26, from the probe's `dev-nhl-samples` branch) → `data/nhl/backtest.json`; probe (`nhl-probe.yml`) |

Workflows: `nhl.yml` (tick, dispatched by the NBA Scheduler after college basketball; inputs `force_build`, `send`), `nhl-live.yml`
(logger; inputs `once`, `send`). Tests: `tests/test_nhl.py`, `node --test tests/nhl_engine.test.js` (fixture CAR@SEA 2026-11-12).

NHL rules (owner decisions Nov 12-13 2026; spec "NHL Board"):
- Range: only a top-7 team in the consensus power rank against a bottom-7 team (26-32) can qualify; every other game is listed
  under Did not qualify. Favorite = moneyline favorite.
- Analysis Score 40: fav metrics 16 (season + last 5; rank 1-5 = 2, 6-10 = 1), dog metrics 16 (outside top 10 = 1, 23-32 = 2),
  goalies + health 4 (fav regular goalie starts 2, dog starts its backup 1, no fav key skater out 1), home 1, rest 1 (fav
  didn't play yesterday), last-3 form 2 (3 wins = 2, 2 = 1). Ring bands: green 22+, yellow 18-21, red under 18.
- Tiers (owner Nov 15, replacing Nov 13's): Qualified = in range, score 22+, fav's regular goalie starts, AND a last-5 matchup
  (`scoring.matchups`, fav top 7 / dog 26-32): offense vs offense (xGF/60 both), defense vs defense (xGA/60 both) or fav defense
  (xGA/60) vs dog offense (xGF/60). Backtest 2024-26: 34-7 (83%; 18-3 / 16-4), ~20 games a season; 22+ regular goalie without a
  matchup 38-20 (66%). Fav offense vs dog defense is shown, doesn't count (70%). Watch list = in range, 22+ with a backup goalie
  or no matchup. Under 22 = No track (18-21 won 54% vs a 64% price). Rest rule dropped Nov 15 (added nothing; a back-to-back
  still costs the rest point + red B2B pill). No early-season hold. Goalie not posted = yellow warning.
- Board grid (owner Nov 15, `scoring.GRID`, card + L2 heat map + bars): rows read across as head-to-head, favorite season / last 5
  vs underdog season / last 5: offense vs defense, defense vs offense, shot share, goaltending, special teams; colors unchanged;
  last-5 cells of a counting matchup outlined, a "Matchup" line under the grid with "Pregame: favorites won 83% (34-7), vs 66%
  without. Leading after the 1st they held 92%, after the 2nd 23 of 23" (no-matchup leads after the 2nd also held 30 of 30).
  PR pill (owner Nov 20, as NBA/NFL): favorite 1-10 green, 11-22 yellow, 23-32 red; underdog flipped (top 10 red, bottom 10
  green). Not tied to the top-7/bottom-7 qualification range.
  Goalie label (owner Nov 15): "(starter)" / "(backup)" after the name; favorite starter green, backup red; underdog
  starter yellow, backup green; not posted grey.
- Board: daily like the NBA (today's games, then tomorrow's preview once today's are final), tier locks 1 h before puck drop;
  one phone push a day (weekdays 1 PM PT after goalies post, weekends 9 AM PT) only when a game today is Qualified.
- Live: Qualified + Watch list tracked. Readouts at the end of the 1st and 2nd (Live page + log), 3rd period before 10:00
  lean only, 10:00-5:00 DECISION window (BET needs a 2+ goal lead: range favorites up 2+ at 10:00 won 74 of 74; up 1 won
  94.5%), under 5:00 and OT read only. Pushes Qualified only: 3rd 10:00 + first BET. ESPN has no hockey
  win probability: the Kalshi price log is the only check of value.
- 1st-period hold check (owner Nov 13, information only, never a bet): favorite up exactly one after the 1st;
  meets = pregame score 22+ AND (outshot in the 1st OR dog xGA/60 rank 23-32); strong = meets + fav xGA/60 top 5.
  Backtest (all favorites up 1 after the 1st, 569 games, 71%): strong 84% (61), meets 74% (70), doesn't meet 69% (438).
  Engine `hold1` (Live page under the 1st-period readout); logger stores the level in `end1.hold1`; price log compares
  each level's record with the average Kalshi price. Context rows carry `fav_def_rank` / `dog_def_rank` (season xGA/60).
  End of the 2nd (engine `hold2`): check met and lead still 1 or 2 held 89% (71; strong 90% of 31, meets 88% of 40); tied or
  behind 47%; winning the 2nd's shots made no difference. Pushes (owner Nov 13, Qualified AND Watch list, `nhl_live.py`
  `hold_alerts`, kinds `hold1`/`hold2`, never repeated): end of 1st when up 1 and meets/strong; end of 2nd when that check
  met and the lead is 1 or 2. Each push: level, period shots, both defense ranks, control (xG share), Kalshi vs backtest.
  Late checkpoints (logger started after the period ended) don't push.
- Metric window = last 5 (owner Nov 15, after a last-3 test: at 22 the last-3 Qualified group won 70% at a 70% price, no
  edge; last 3 needed a 24 cutoff (76% vs 71%, 59 games). The owner kept last 5 (71% vs 69%, 94 games)).
- Backtest 2024-26: 246 range games, favorite won 65% (priced 2025-26: 71% vs a 67% moneyline); score 22+ with regular goalie
  and rested 71% (94 games; priced 76% vs 69%, 33 games; re-run Nov 13 after the xGA/60 swap); small samples, review after a month.

## Kalshi weather paper board (separate pipeline: `wx/`, `wx.yml`, concurrency group `wx-data`)

Paper only (owner Nov 26 2026): reads Kalshi's public prices, never trades. Board https://investment-analytics3.github.io/nba-pregame/wx/ ·
results .../wx/results.html · CSV .../wx/results.csv. Backtest + rationale: Claude project doc `weather/kalshi_longshot_backtest_findings.md`.

| Path | Purpose |
|---|---|
| `wx/config.py` | Series by group (main 7 = KXHIGHNY/CHI/MIA/AUS/DEN/LAX/PHIL; other 17 highs; 24 lows) with station time zones, rule settings, backtest reference numbers |
| `wx/kalshi.py` | `/markets?series_ticker=...&status=open`, `/markets/<ticker>` (`result` yes/no), Open-Meteo forecast high (display only) |
| `wx/paper.py` | Close-time rule, due windows, `qualifies` (YES bid 1-4c), `make_bet` (NO at 1 - YES bid, 25 contracts or the book's size at that price, Kalshi taker fee ceil(0.07·C·P·(1-P))), `settle`, `stats` (record, win% vs avg NO price, c/contract + 90% range, ROI) |
| `wx/pages.py`, `templates/wx_board.html.j2`, `templates/wx_results.html.j2` | `docs/wx/index.html`, `results.html`, `results.csv`, `summary.json` (landing card) |
| `scripts/wx_tick.py` | The tick: scan due events, settle closed ones, publish (on change or hourly), daily push (`--send`); `--no-fetch --force-publish` rebuilds pages offline |
| `data/wx/ledger.json`, `data/wx/state.json` | Every paper bet (frozen once settled) + checked events (pruned after 10 days); publish/push markers |

Rules: about 32 h before close (≈5 PM local the day before) buy NO on every bracket with a best YES bid of 1-4c. Close =
1:00 AM local clock time the day after the event (Phoenix: midnight), verified on 2,496 archived events; the tick still
reads each market's own `close_time`. A check logs on the first tick inside [target - 3 h, target]. Groups: `main` (the
rule, pushed), `evening` (main cities at 26.5 h), `other_highs`, `lows` (comparison, never pushed). One ntfy summary a day
from 5:20 PM PT (tomorrow's main bets, settled since yesterday, running record). Tests: `tests/test_wx.py` (fixture: real
Kalshi rows, `tests/fixtures/wx_markets.json`). Review with the owner after ~300-400 main-rule bets.

## Tennis board (separate pipeline: `tennis/`, `tennis.yml`, concurrency group `tennis-data`)

Tracking only (owner Nov 26 2026): no pushes, never trades. Board https://investment-analytics3.github.io/nba-pregame/tennis/ (tabs
`#main`, `#itf`; match view `#e-<event>`) · results .../tennis/results.html · CSV .../tennis/results.csv.

| Path | Purpose |
|---|---|
| `tennis/config.py` | Kalshi series → tab/tour/gender (main: KXATPMATCH, KXWTAMATCH, KXATPCHALLENGERMATCH, KXCHALLENGERMATCH, KXWTACHALLENGERMATCH; itf: KXITFMATCH, KXITFWMATCH), price tiers, rank cutoffs, metric point tables, log window |
| `tennis/sources.py` | Kalshi events (nested markets, paged), `match_from_event`, `parse_rules` (tournament + round from `rules_primary`), `moneyline`; Tennis Abstract Elo report (`parse_elo`, keys from `?p=`) and player summary files `jsfrags/<key>.js` (`parse_frags`: 2026 SPW/RPW/DR from tour-years + chall-years, last ~20 matches with minutes); Last Word On Tennis preview links |
| `tennis/history.py` | Settled Kalshi singles, 28 days, `data/tennis/history/<YYYY-MM>.json` (ITF form, played yesterday, change of event, grading) |
| `tennis/scoring.py` | `score_match`: metrics, hero score, tier, section, flags, readout |
| `tennis/ledger.py` | `data/tennis/ledger.json`: frozen rows, grading (void = Kalshi "scalar"), stats per $100 risked (taker fee included) |
| `tennis/pages.py`, `templates/tennis_board.html.j2` (NHL board styles/ring), `templates/tennis_results.html.j2` | `docs/tennis/index.html`, `results.html`, `results.csv`, `summary.json` (landing card) |
| `scripts/tennis_tick.py` | Tick: Elo daily, previews hourly, scan, player files (≤14/tick, cached 48 h in `data/tennis/players.json`), log, history hourly, grade, publish on change or hourly. `--no-fetch --force-publish` rebuilds offline |
| `scripts/tennis_probe.py`, `tennis-probe.yml` | Developer probe → `dev-tennis-samples` branch (Kalshi + Tennis Abstract samples) |

Rules (owner Nov 26): gate = favorite at -800 or shorter (Kalshi ask, 88.9c+), shown as American moneylines (cents in small print).
Tiers: -800 to -1000, -1000 to -2000, shorter than -2000. Qualified = -1000 to -2000 AND favorite Tennis Abstract Elo rank 1-25 AND
opponent 51+ or unrated; else Watch list; -2000+ = its own section. Rank pills: favorite 1-25 green / 26-50 yellow / 51+ red,
opponent flipped. Logged once on the first tick 3-6 h before Kalshi's listed start (`occurrence_datetime` is an estimate; some
matches settle before it), "late" down to 1 h. Main tab hero 0-20 (5 each): Elo edge (overall, 50/50 with surface Elo when the
favorite's current event is on Tennis Abstract), serve + return (2026 SPW + RPW, favorite minus opponent), form (last two
tournaments, wins weighted by opponent rank 1.5/1.2/1.0/0.8; <4 matches = thin, max 3), fatigue (7-day court time + 60 played
yesterday + 60 change of event; 3 + (opp - fav)/90). ITF hero 0-10: Elo edge + form from Kalshi results. Flags: Elo well above
official ranking (Elo ≤ 50, rank ≥ 2×Elo + 25), thin form. Kalshi, Tennis Abstract and Last Word On Tennis answer from GitHub;
Predict.Tennis and tennis-data.co.uk block it (403), and the workspace reaches none of them. Tests: `tests/test_tennis.py`
(fixtures `tests/fixtures/tennis/`).

## Workflows (Actions)

| Workflow file | Trigger | Notes |
|---|---|---|
| `scheduler.yml` | every 15 min from cron-job.org (workflow_dispatch, input `source`) + GitHub cron backup | the only automatic trigger: nightly update (from 3 AM PT, catch-up, marker `nightly` in `data/state.json`), board/Final (`board_decide`), starts `live.yml`; dispatches `nfl.yml`, `cfb.yml`, `cbb.yml`, `nhl.yml`, `wx.yml`, `tennis.yml` (continue-on-error); pings healthchecks.io. Input `dry_run=true` decides only. Setup: `SCHEDULER.md` |
| `update-data.yml` | manual | catch-up, grading, slate; commits `data/` and `docs/` |
| `board.yml` | manual | inputs: `kind` (preview/board/final/auto), `send` (true/false) |
| `rebuild-days.yml` | manual, input `days` | rebuild + grade unsent past days |
| `live.yml` | dispatched by the Scheduler (or manual: `send`, `once`) | live tracker; concurrency `nba-live`; up to ~5.5 h, the Scheduler restarts it |
| `live-backtest.yml` | manual | backtest + closers draft |
| `probe-live.yml` | manual | raw ESPN live / Kalshi samples + CORS headers → `dev-live-samples` branch |
| `check-sources.yml` | manual | confirms every data source answers from GitHub's servers |
| `fetch-samples.yml` | manual | saves raw source responses to the `dev-samples` branch (read them with `git fetch origin dev-samples`) |
| `test-email.yml`, `test-alert.yml` | manual | delivery checks |

All data-writing workflows share `concurrency: nba-data`. The bot commits to `main`
often: always `git pull --rebase origin main` before pushing.

### Operating from a Claude session

- Start a run: `gh api -X POST repos/investment-analytics3/nba-pregame/actions/workflows/<file>.yml/dispatches -f ref=main [-f "inputs[kind]=preview" -F "inputs[send]=false"]`
- Latest run of a workflow: `gh api "repos/investment-analytics3/nba-pregame/actions/workflows/<file>.yml/runs?per_page=1" --jq '.workflow_runs[0] | "\(.id) \(.status) \(.conclusion)"'`
- Scheduler ticks: `gh api "repos/investment-analytics3/nba-pregame/actions/workflows/scheduler.yml/runs?per_page=5"`. GitHub's own cron
  never fired after the account rename + history rewrite, which is why cron-job.org is the primary clock.
- Test the Scheduler without sending anything: dispatch `scheduler.yml` with `-F "inputs[dry_run]=true"`.
- Logs: `gh run view <id> -R investment-analytics3/nba-pregame --log`
- Artifact downloads are blocked from Claude's workspace; use the `dev-samples` branch pattern instead.
- ESPN, NBA.com and ntfy.sh are NOT reachable from Claude's workspace; test network code by running a workflow.
- When testing, never email or alert the owner unintentionally: use `board.yml` with `send=false`.
- Commit identity: `git -c user.name="investment-analytics3" -c user.email="investment-analytics3@users.noreply.github.com" commit ...`

## Secrets (Settings > Secrets and variables > Actions)

`GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` (Gmail app password), `NTFY_TOPIC` (phone alerts),
`HEALTHCHECK_URL` (healthchecks.io ping URL for the Scheduler), optional `ODDS_API_KEY`. Never print, log or commit their values.

## Rules and decisions (keep in sync with the design spec)

- Favorite = spread favorite (ESPN favorite flags; spread number is unsigned). Pick'em: moneyline decides.
- Tiers (since Nov 9, nba/scoring.py): Qualified = Analysis Score 28+ (route A) OR last-3 mismatch (route B, revised
  Nov 9: last 3 favorite top 10 in >= 3 of 4 AND underdog bottom 10 = rank 21-30 in >= 3 of 4; season favorite top 15
  in all four AND underdog top 10 in none). Watch list = score 18-27. No track = the rest. Opponent power gate on every
  tier (Nov 10): underdog top 10 in ANY power ranking (consensus `rank`, `own_net`, `bpi`, `nba_com`) -> No track, fail
  note names the ranking(s). Injury gate on every tier: favorite key player Out/Doubtful or no injury report ->
  No track (Questionable = yellow warning; underdog injuries info only). The earlier six checks are kept as
  `context` only; `qualifiers` still lists the favorite's top-10 (season+last 3) metrics. `qualified` stays the
  boolean every consumer reads; `tier`, `route`, `tracked` are new. `LIVE_TIERS` decides what the live tracker,
  L1 live chips and Live page follow (Qualified + Watch list since Nov 9).
- Metric grid (owner Nov 15, as NHL/college; `scoring.GRID` -> `sc.grid`, card + L2 heat map + bars): rows read across,
  favorite season / last 3 vs underdog season / last 3: offense vs defense, shooting vs shot D, defense vs offense,
  shot D vs shooting (offense rows first); colors unchanged; the template finds row labels by `key`. `sc.pills` is kept for older pages.
  Matchups (owner Nov 15, INFORMATION ONLY, tiers unchanged; `scoring.matchups`, `MATCHUP_PAIRS`): only in games where the
  favorite is top 10 and the underdog 21-30 in season net rating; met = fav top 10 / dog 21-30 over the last 3 in offense vs
  offense, defense vs defense, defense vs offense or offense vs defense (all four held up). Last-3 cells outlined + a Matchup
  line: "Pregame: favorites won 82%, vs 78% without. Leading at halftime they held 92%, after the 3rd 95%". Backtest
  `scripts/nba_matchup_backtest.py` (2023-26, 756 range games; outside the range the lift was 64% vs 61%, so not marked).
- L1: three sections (Qualified green, Watch list amber, Did not qualify red line). B2B pills by role (owner Nov 11):
  favorite Yes = red, No = green; underdog Yes = green (tired opponent), No = yellow (board, Results page, email text).
  L2 shows each team's season record in the second game of back-to-backs (`b2b_record`, build_slate `b2b_records`).
  Power rank + L3 record are pills (`prPill`/`formPill`): favorite top 10 / 3-0 green, 11-20 / 2-1 yellow, else red;
  underdog flipped (top 10 / 3-0 red, 11-20 / 2-1 yellow, 21-30 / 1-2 / 0-3 green).
- Analyst readouts, ALL boards (owner Nov 23): written for tracked games AND any game scoring over 20 (`scoring.readout_ok`,
  `READOUT_SCORE = 20`; JS `readoutOk`), even when a gate (injury, power, range) keeps it off the tracked list; context rows
  carry `readout`. Preferred sources (owner): Yahoo/NBC Sports (Rotoworld), FanDuel Research (numberFire), SI Betting,
  Action Network, Sports Betting Dime. NHL readouts: `data/nhl/readouts/<date>.json` (README there), task "NHL analyst readouts" (11:17 AM PT game-day refresh +
  10:17 PM PT night-before pass, owner Nov 24; NBA 9:41 AM / 10:41 PM, college hoops 5:13 AM / 10:13 PM, football 5:43 AM / 7:43 PM).
- Readout format v2 (owner Nov 24, all boards; spec in each `data/*/readouts/README.md`): `fav`/`dog` abbrs, a longer
  `summary` (4-6 sentences), `picks` table (source, side fav/dog, bet, price, note; the page shows the tally + a split
  bar), `scores` (fav/dog numbers; page adds margins + average), `injuries` {fav: [...], dog: [...], note}, NHL `goalies`.
  Rendered by `readoutBody(r)` in every board template; v1 text fields (`pick`, `predicted_score`, `injuries` string) still show.
- Analyst readout (Nov 10): L2 bottom panel (`readoutPanel`), from `data/readouts/<date>.json`
  (format + rules: `data/readouts/README.md`; loaded by `board.load_readouts`). Written by the owner's Claude scheduled
  task "NBA analyst readouts" (daily 9:41 AM PT), which commits only that file and dispatches `board.yml` preview with
  send=false. Information only.
- Board timing: `board_decide.decide(..., day)` puts the board time on the slate's ET date (fixed Nov 10: from 9 PM PT
  the next day's board used to go out the night before).
- Evening preview (owner Nov 10): once every game tonight is final (scheduler `preview_due`, from 5 PM PT or before 5 AM
  PT for the night just past; a night without games posts from 5 PM), the next tick catches up tonight's box scores
  (`update_data.py --before <tomorrow>`), grades them (`update_results.py`), builds tomorrow's slate and publishes it as a
  preview with `--no-send` (no email, no push); marker `preview` in `data/state.json`. The 3 AM nightly also republishes
  today's page as a preview (`--no-send`) unless the board/Final already went out (`scheduler.py can-preview`).
- Key player = started at least half of the team's games, or top 5 on the team in minutes per game.
- Analysis Score (max 40): favorite metrics 16 (season+last 3; top 5 = 2, top 10 = 1), underdog
  metrics 16 (bottom 5 = 2, bottom 10 = 1), net rating 2, last-3 form 2 (3-0 = 2, 2-1 = 1),
  power rank 1 (fav top 10 and dog bottom 10), home 1 (none at neutral sites), health 1, rest 1
  (favorite not on a back-to-back). Bands: green 28-40, yellow 18-27, red 0-17.
- Power-rank "split" (amber) only when NBA.com moves a team across a top-10/bottom-10 line.
- Underdog pill colors are flipped (red = strong underdog, deep red pulsing = top 5).
- Results are graded from the last board sent before tip (Final > board > rebuilt).
- Metrics are box-score based (TeamRankings-style possessions), validated against NBA.com:
  ranks match closely; values run ~2 points lower than NBA.com's play-by-play ratings.
- Not used: TeamRankings (terms unclear), stats.nba.com (blocks cloud servers). BPI has no history.
- Live mode (full table in the design spec "Live mode" section): tracks `LIVE_TIERS` games (Qualified + Watch list); BET only
  4th 10:00-4:00 for an A/A+ team that is LEADING (trailing A = comeback signal, not a bet); LEAN = same in the
  3rd / before 10:00; under 4:00 and OT read only. Alerts: phone only, end of 3rd (always) + first BET signal.
  End-of-3rd push = the 7-item checklist verdict (engine `checklist()`): lead 10+ at end of 3rd; opp eFG% top 10
  last 3 AND tonight; Def Eff top 10 last 3 AND tonight; a closer active (played in Q3, <5 fouls); underdog has no
  unanswered run; underdog not hot from 3 (40%+ on 15+ 3PA game, or 45%+ on 6+ last 12 min); favorite not on a
  back-to-back (`fav_b2b` in context). "7 of 7, parlay-ready" (high priority) needs a single-leg Kalshi price <= 94c;
  else "N of 7, skip: reasons". Parlay ceiling 80c for two legs; the tracker quotes the combined price when another
  tracked game was ready and is still on. Logged in alerts.end3 (checklist + Kalshi); backtest `checklist` section
  tracks win rate by score. The Live page card locks to the end-of-3rd snapshot (Kalshi stays live).
  Kalshi: public API (`api.elections.kalshi.com/trade-api/v2`, series `KXNBAGAME`, event
  `KXNBAGAME-26NOV08PHICHI`); it refuses requests that carry a browser `Origin` header, so only the tracker
  calls it. Price check never changes the grade.

## Results pages, NFL / college football / college basketball / NHL (owner Nov 24: mirror the NBA page)

`sportres/__init__.py` (one module for all four; `CONFIG` per sport) + `templates/sport_results.html.j2` →
`docs/<sport>/results.html`, `docs/<sport>/results.csv` (two rows per game), `data/<sport>/results.json` (kept; a graded game
is frozen). Each game is graded from the LAST saved board that held it (`data/<sport>/boards/*.json`; tiers lock before the
start). Scores come from that board when it shows the game final, else from the ESPN scoreboard for that date (games 3 h+
after the start; the last games of a night are usually still live when a daily board moves on). Runs after every build
(`scripts/<sport>_build.py`, try/except, never blocks the build); locally `python -m sportres [sport] --no-fetch`.
Cards: Qualified / Watch list / No track / All shown. Filters as the NBA page (Favorite/Opponent row toggle): date or week,
team, record, form (L2 football, L3 basketball/hockey), PR, rest (football days) or B2B, NHL goalie (starter/backup), line
bucket, winner, covered (NHL: puck line -1.5), tier, Analysis Score band or over 20, flag (matchup; college football: top-10
last-3 defense), metric colors season + window (last 5 for NHL). Rows link to the game's Live page. Tests `tests/test_sportres.py`.
The checkpoint / price log pages (`docs/<sport>/live.html`) are no longer linked from any page (owner Nov 24); the loggers
still run (they feed the pushes and the Live pages' Kalshi prices).

## Team logos (owner Nov 21)

Every board's matchup badge shows the team logo (`logo(t)` in each template; text abbreviation if the image fails):
ESPN CDN `a.espncdn.com/i/teamlogos/<nba|nfl>/500-dark/<espn abbr>.png`, college `ncaa/500-dark/<ESPN team id>.png`,
NHL `assets.nhle.com/logos/nhl/svg/<NHL tricode>_dark.svg`. Landing page cards show league logos (`leagues/500-dark/<nba|nfl|nhl>.png`;
both college cards use the NCAA logo `i/espn/misc_logos/500/ncaa.png`; hidden if the image fails). All verified from GitHub's servers Nov 21 (the workspace can't reach them).

## Privacy

- Every page carries `<meta name="robots" content="noindex, ...">`; keep it on all templates.
- No personal names/emails anywhere. History was rewritten once to remove them, and the 32 Actions runs whose
  logs showed the pre-rename username were deleted Nov 9 (owner approved).

## Open items

- Live mode built Nov 8. Owner confirmed Nov 8: trailing-A = no bet; opponent never ran = B max; 6:00-4:00 is a bet window.
  Kalshi is read-only; the system never places bets (Claude can't execute trades).
- Closers: `data/closers.json` is a draft until the owner marks teams `"source":"yours"`.
- Live grades are logged (`data/live/<date>.json`) but not yet shown on the Results page.
- Revisit the Analysis Score bands after 4-6 weeks of real boards (green is rarely reached early season).
