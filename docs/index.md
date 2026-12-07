---
hide:
  - toc
---

# Is Deadlock matchmaking rigged?

<p class="lede" markdown>
Players say the game forces everyone to a 50% win rate, punishes a win streak with bad teammates, and decides
matches before they start. This site tests those claims against every Ranked and Standard match played since the
July 30 matchmaking update.
</p>

<div class="answer" markdown>
**Ranked: no.** Long losing streaks are rarer than luck alone would produce, teams are evenly rated, and a
winning record climbs.

**Standard: partly.** It does not give you worse teammates, but it does make your next lobby harder after wins and
easier after losses, and the effect is large enough to measure in your win rate.
</div>

{{ tiles(
  (f.matches | big, "matches analysed"),
  (f.players | big, "players"),
  (f.ranked_share | pct0, "of matches are Ranked"),
  (f.one_sided | one_in, "games is one-sided by minute 20"),
  (f.winner_behind | pct0, "of winners were behind at some point"),
  (f.break_even | pct0, "win rate is enough to hold your rank in Season 2")
) }}

## What the data says

<div class="findings" markdown>
<div markdown>
### [Losing streaks](streaks.md)
In Ranked, {{ f.r_ge10_real | num }} players hit a losing streak of ten or more. Pure luck would have produced
about {{ f.r_ge10_coin | num }}.
</div>
<div markdown>
### [Standard's correction](standard-correction.md)
After five or more wins in Standard you win {{ f.s_after5w | mag }} points less often than your record predicts.
After five losses, {{ f.s_after5l | mag }} points more.
</div>
<div markdown>
### [Teammates and new players](teammates.md)
The best player in a ranked lobby has lower-rated teammates {{ f.top_team_weaker | pct0 }} of the time. That is
arithmetic, not sabotage. Brand-new players are a different story.
</div>
<div markdown>
### [Stomps and comebacks](stomps.md)
A team 20% ahead on souls at minute 20 almost always wins, but {{ f.winner_down10k | pct0 }} of winners were
down 10,000 souls or more at some point.
</div>
<div markdown>
### [Smurfs and leavers](smurfs-leavers.md)
About {{ f.smurf_excess | num }} low-ranked accounts started hotter than luck allows. A leaver shows up in
{{ f.s_leaver | one_in }} Standard games.
</div>
<div markdown>
### [Patches, regions, time of day](patches-regions.md)
One-sided ranked games rose from {{ f.r_os_early | pct }} to {{ f.r_os_peak | pct }} after a September patch, and
fell back when it was reversed.
</div>
<div markdown>
### [Climbing in Ranked](climbing.md)
A win pays more than a loss costs. {{ f.losing_up | pct0 }} of Season 2 players with a losing record still finished
at a higher rank.
</div>
<div markdown>
### [How predictable is a game?](predictability.md)
Knowing every player's long-run win rate lets you call the winner {{ f.r_predict | pct }} of the time in Ranked,
and no better than a coin in Standard.
</div>
</div>

## The data

{{ chart("daily_volume", "Matches per day", "Full 6v6 matches in the two main queues since July 30") }}

Everything here comes from the public [Deadlock API](https://deadlock-api.com/) match archive, which is a community
project and is not affiliated with Valve. The analysis covers {{ f.first_day | day_long }} to
{{ f.last_day | day_long }}: {{ f.ranked_matches | big }} Ranked and {{ f.standard_matches | big }} Standard
matches, {{ f.player_games | big }} individual player-games in total. Definitions and known gaps are on the
[methods page](methods.md).
