---
hide:
  - toc
---

# Is Deadlock matchmaking rigged?

<div class="answer" markdown>
**Ranked: no.** **Standard: partly.** It makes your next lobby harder after wins and easier after losses.
</div>

{{ heroes() }}

{{ tiles(
  (f.matches | big, "matches"),
  (f.players | big, "players"),
  (f.ranked_share | pct0, "ranked"),
  (f.one_sided | one_in, "games one-sided at 20 min"),
  (f.winner_behind | pct0, "of winners were behind"),
  (f.break_even | pct0, "win rate holds your rank")
) }}

<div class="findings" markdown>
<div markdown>
### [Streaks](streaks.md)
{{ f.r_ge10_real | num }} ranked players lost ten in a row. Luck predicts {{ f.r_ge10_coin | num }}.
</div>
<div markdown>
### [Standard's correction](standard-correction.md)
After 5+ wins in Standard you win {{ f.s_after5w | mag }} points less than your record predicts.
</div>
<div markdown>
### [Teammates](teammates.md)
The top player in a lobby has weaker teammates {{ f.top_team_weaker | pct0 }} of the time. That is arithmetic.
</div>
<div markdown>
### [Stomps](stomps.md)
{{ f.winner_down10k | pct0 }} of winners were down 10,000 souls at some point.
</div>
<div markdown>
### [Smurfs and leavers](smurfs-leavers.md)
About {{ f.smurf_excess | num }} likely smurfs. A leaver in {{ f.s_leaver | one_in }} Standard games.
</div>
<div markdown>
### [Patches and regions](patches-regions.md)
One-sided ranked games went from {{ f.r_os_early | pct }} to {{ f.r_os_peak | pct }} after one patch.
</div>
<div markdown>
### [Climbing](climbing.md)
{{ f.losing_up | pct0 }} of players with a losing record still ranked up.
</div>
<div markdown>
### [Predictability](predictability.md)
Perfect hindsight calls a ranked winner only {{ f.r_predict | pct }} of the time.
</div>
</div>

{{ chart("daily_volume", "Matches per day") }}

{{ f.first_day | day_long }} to {{ f.last_day | day_long }}, from the [Deadlock API](https://deadlock-api.com/). [Methods](methods.md).
