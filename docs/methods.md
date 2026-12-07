# Methods and caveats

## Data

All data comes from the public [Deadlock API](https://deadlock-api.com/) match archive. It is a community project
that collects match records from the game; it is not run by or affiliated with Valve, and neither is this site.

The analysis includes every match that:

- started on or after July 30, when the current matchmaking system was introduced
- was played in the Ranked or Standard queue
- ended with a winning team

That is {{ f.matches | num }} matches and {{ f.players | num }} accounts up to {{ f.last_day | day_long }}. Unless
stated otherwise, only full 6v6 lobbies are counted. Where the same match record appears more than once in the
archive, the most recent copy is used.

No individual player or match is identified anywhere on this site apart from one record-setting comeback, and only
aggregate tables are published.

## Definitions

| Term | Meaning here |
|------|--------------|
| Standard | The unranked queue. It has no visible rank. |
| Sub-rank | The smallest step on the ranked ladder. Each of the eleven tiers has six. |
| Team rank | The average sub-rank of a team's players, from each player's own displayed rank. |
| Rank gap | The difference between the two teams' average sub-rank. |
| Own record | A player's overall win rate in that mode over the whole period. |
| Points vs own record | Real win rate minus the win rate expected from the player's own record if their results came in random order. |
| Lobby strength | In Standard, the average long-run win rate of the other players in the lobby (players with at least 20 games). |
| One-sided game | One team is at least 20% ahead on souls at minute 20, and wins. |
| Brand-new player | An account in its first ten games ever, counting games from before July 30. |
| Leaver | A player recorded as having abandoned the match. |
| Low-starting account | A ranked account whose first visible rank was in the bottom four tiers. |

## How luck is modelled

Three comparisons are used throughout:

- **Coin replay.** Each player's games are replayed as coin flips weighted by that player's own win rate. This
  keeps how much each person played and how good they are, and removes everything else.
- **Shuffle.** Each player's actual results are put in random order. This keeps their exact record and removes any
  pattern in the sequence.
- **Fair coin.** Every game is 50/50. Used only to show how streaky pure chance is.

## Known gaps

- **No party information.** The archive does not say who queued together, so premade groups cannot be separated
  from solo players.
- **No team rank field.** The archive's own team-average rank is empty for this period, so team rank is rebuilt
  from individual ranks, and lobbies need at least 10 of 12 players with a visible rank to be included.
- **Standard has no rank.** Lobby strength in Standard relies on long-run win rate, which Standard itself pulls
  towards 50%. The true size of its lobby adjustments is probably larger than measured.
- **Time of day is approximate.** One fixed time offset is used per server region.
- **Soul totals are sampled.** Leads and deficits are known only at fixed sample times, so brief swings between
  samples are missed.
- **The newest days are incomplete.** The archive takes a few days to collect every match, so the last days
  before the data cut-off are under-counted.
- **Correlation, not design.** The data shows what happens to players, not how the matchmaker is written.
  Descriptions of what the system "does" are inferences from outcomes.

## The last 30 days

Charts with a period switch can show the last 30 days on their own. In that view each player's "own record" is
their record within those 30 days, so numbers are a little noisier than the full-period view.

## Updates

The site is rebuilt by hand from a fresh copy of the archive from time to time. Every number in the text is filled
in from the results at build time, and a rebuild is blocked if any finding changes direction. The date of the
latest data is shown at the foot of every page.

## Code

The code is at [github.com/spencerjireh/deadlock-matchmaking](https://github.com/spencerjireh/deadlock-matchmaking).
The project was inspired by SWOT's video ["I Analyzed 15,818,220 Deadlock Games to See If It's Rigged"](https://www.youtube.com/watch?v=aqL9HCxknVw).
