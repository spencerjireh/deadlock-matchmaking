# Is Deadlock matchmaking rigged? A replication

Independent replication of SWOT's video
["I Analyzed 15,818,220 Deadlock Games to See If It's Rigged"](https://www.youtube.com/watch?v=aqL9HCxknVw)
(uploaded 2026-12-01), plus extra experiments.

Data: the public [Deadlock API data lake](https://deadlock-api.com/data-dumps) (not affiliated with Valve).
Every Ranked and Standard (unranked) 6v6 match started on or after the 2026-07-30 matchmaking update.
Snapshot taken 2026-12-04: **17,014,113 matches, 4,432,953 players, 204M player-games** (the video,
a few days earlier, had 15.8M matches and 4.3M players). Ranked is 18.0% of matches (video: 18%).

## Replication scorecard

"Video" is the number stated or shown in the video; "Here" is this repo on the later snapshot.

| # | Claim | Video | Here | Verdict |
|---|-------|-------|------|---------|
| 1 | Coin flips, 100 games: share with a 5+ / 7+ / 10+ losing streak | 82% / a third / 1 in 20 | 81% / 32% / 4.3% | replicated |
| 2 | Losing streaks that start right after a win streak, real vs luck | ~1 in 5 both | Ranked 22.7% vs 22.7%; Standard 21.5% vs 23.2% | replicated |
| 3 | Ranked players with a 10+ losing streak, real vs coin replay | 18,400 vs 24,200 | 19,678 vs 25,796 (0.76x); both halves agree | replicated |
| 4 | Longest ranked losing streak | 34 (coin: 35) | 34 (coin: 38) | replicated |
| 5 | Ranked, game after 5+ losses / 5+ wins, vs own record | -1.2 / about +2 pts | -1.1 / +1.9 pts | replicated |
| 6 | Standard, game after 5+ losses / 5+ wins | +4.7 / -5.0 pts | +4.8 / -5.1 pts | replicated |
| 7 | Standard next lobby strength after 5+ losses / 5+ wins | 49.5% / 51.1% | 49.6% / 51.1% | replicated |
| 8 | Players finishing 45-55%: Standard real vs coin; Ranked real vs coin | 68 vs 65; 57 vs 69 | 71 vs 68 (50+ games); 57 vs 69 (S1, 50+ games) | replicated (game threshold not stated in video) |
| 9 | Ranked: best player's teammates are lower-rated than the enemies | 88% | 79% | direction replicated; size differs (tie handling) |
| 10 | Worst player lands on the best player's team | 4 in 5 | 79% | replicated |
| 11 | Ranked teammates after a win streak | 0.01 sub-rank worse | 0.010 to 0.015 worse | replicated |
| 12 | Standard: team with 1/2/3/4 more brand-new players wins | 45.9 / 41.1 / 36.4 / 30.3% | 45.8 / 41.0 / 36.2 / 31.8% counting games since July 30 only; 42.9 / 35.0 / 27.7 / 21.3% using full account history | replicated; the true effect is larger (see below) |
| 13 | Ranked teams within one sub-rank; higher-rated team wins | 95%; 50.7% | 95.5%; 50.7% | replicated |
| 14 | Most lopsided ranked lobbies, better team wins | ~59% | 56-61% (gap 2+ sub-ranks) | replicated |
| 15 | One-sided games (20% soul lead at minute 20 that held) | 1 in 8 | 12.4% | replicated |
| 16 | "Full stomp over before minute 25" | 1 in 20 | 2.4% by my definition (4.2% incl. games over before minute 20) | partly; the video's exact definition is unclear |
| 17 | Team ahead at minute 20 wins, by lead bin (0-5 ... 30%+) | 57/70/82/90/97/100% | 57/69/79/86/93/98% | replicated in shape; my bins use lead relative to the trailing team |
| 18 | Winners that were behind at some point; down 10k+ | 3 in 4; 1 in 5 | 76%; 20% | replicated |
| 19 | Biggest comeback with no leavers | 170k down at minute 60, Standard, Oct 28 | 170,018 down at minute 60, Standard, Oct 28 | replicated exactly |
| 20 | Low-start ranked accounts winning 14 of first 20: found vs luck | 18,718 vs 13,200 | 19,589 vs 13,994 (excess ~5,600) | replicated |
| 21 | Won 7+ of first 10 -> next 10 win rate | ~54% | 53.4% | replicated |
| 22 | Games with a leaver: Ranked / Standard | 1 in 20 / 1 in 9 | 4.7% / 11.1% | replicated |
| 23 | Ranked team down a player wins (overall / left before 10 min / after 30) | 12% / 5% / under 1 in 5 | 12.2% / 5.0% / 19.1% | replicated |
| 24 | Ranked one-sided share: before Sep 16 / late Oct peak / after Oct 30 | 8.5% / 15% / ~9.5% | 8.4% / 14.6% / 9.3-9.6% | replicated |
| 25 | Rank gap by region (NA / EU / Asia / SA / Oceania) | .26 / .29 / .65 / .70 / .73 | .26 / .29 / .66 / .71 / .75 | replicated |
| 26 | Rank gap at 6pm vs 5am | 0.30 vs 0.47 | 0.24 vs 0.38 (NA only, approx. local time) | direction replicated |
| 27 | Heroes most often on the losing side of ranked stomps | Baba, Nurse Harrow, Solomon, Violet, Deadman Danny | same five | replicated |
| 28 | Ranked win pays 350, then 420/440/460/480 on a streak | same | 350 / 420 / 440 / 460 / 480 | replicated exactly |
| 29 | Ranked loss: without shields vs actual; shields on share of losses | -331 vs -217; 36% | -350 vs -241; 40% (placed games only) | replicated in substance |
| 30 | 48-game stretches at 60%+ in Season 2 that ranked up | 8,751; 100% | 12,023; 100%; +7,017 points on average | replicated |
| 31 | Losing record but still ranked up (S2): under 45% / 45-48 / 48-50 | 28% / 78% / 91% | 23% / 70% / 87% (20+ games) | replicated in shape |
| 32 | More than half of losing-record players still ranked up | yes | 48% finished a sub-rank higher; 55% gained points | borderline |

Every qualitative verdict in the video holds up on this data.

## What the video did not show (extra experiments)

- **Standard reacts to recent results, not to your record.** With the same 3-2 record over the last
  five games, ending on two losses gives +3.1 points next game, ending on three wins gives -4.2.
  A regression on the last 12 results puts the weight at -1.9 points per win one game ago, -1.2 two
  games ago, -0.7 three ago, and essentially nothing beyond five games. On top of that there is an
  extra -3.0 point term when the last two results were both wins (and +3.0 after two losses).
  Ranked shows the opposite sign: small positive weights (+0.1 to +0.35) at every lag.
- **Genuinely new players hurt more than the video says.** The video's numbers match a definition
  of "new" that only counts games since July 30, which labels returning veterans as new. Using each
  account's full history (5.2M accounts, 368M earlier games), a team with one extra player in their
  first 10 games ever wins 42.9%, two extra 35.0%, four extra 21.3%. 41% of Standard lobbies contain
  at least one such player, and 21% put one against someone with 200+ games.
- **The break-even win rate in Ranked Season 2 is about 39%.** An average win pays +373, an average
  loss costs -241, because of streak bonuses and demotion shields.
- **Nothing is close to "90% predictable".** Picking the team whose players have the higher long-run
  win rate (a generous predictor that even uses future games) is right 56.8% of the time in Ranked
  (AUC 0.60); the most lopsided 0.1% of lobbies reach 78%. In Standard the same predictor scores
  49.2%: long-run win rate carries no information there, which is what a mode that pulls everyone
  toward 50% would produce. It also means "lobby strength measured by win rate" understates what
  the Standard matchmaker is doing.
- **Leaving is mostly a symptom.** In Ranked, 32% of first leavers quit within two minutes of the
  end, and the median leaver quits 3.3 minutes before the game ends. The 12% win rate of the short
  team mixes cause and effect.
- **A small tilt effect in Ranked.** Queueing again within 50 minutes of a loss costs about 0.7
  points versus about 0.2 after a break.
- **Lobby skill spread grew through Season 1.** The max-minus-min rank spread within a ranked lobby
  rose from 3.9 sub-ranks in early August to 6.3 at the start of November, then eased to 5.9 after
  the Season 2 rank redistribution.

## Caveats

- `average_badge_team0/1` is zero for this whole period, so team ranks are averaged from each
  player's own displayed rank; lobbies need at least 10 players with a visible rank.
- Party information is empty in the data lake, so premade groups cannot be controlled for.
- Standard has no visible rank at all. "Lobby strength" there is the other players' long-run win rate.
- "Brand new" means first 10 games on the account, counting pre-July games from `prior_games.parquet`.
- Hour-of-day uses rough fixed UTC offsets per server region.
- The snapshot is later than the video's, so counts are larger.

## Layout

```
src/extract.py        column-subset pull from the data lake (resumable, ~18 min, 8.6 GB)
src/extract_prior.py  per-account game counts before July 30
src/build.py          raw -> data/derived/{players,matches} (one file per million match ids)
src/common.py         loaders, streak helpers, chart style
src/a01..a09_*.py     analyses; each writes results/*.json and figures/*.png
run_all.sh            runs every analysis
reference/            video captions and contact sheets of the video's charts
```

Reproduce: `uv sync`, fetch `data/manifest.json` from `https://data.deadlock-api.com/v1/manifest.json`,
then `uv run python src/extract.py && uv run python src/build.py && ./run_all.sh`.
