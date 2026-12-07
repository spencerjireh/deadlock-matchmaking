# Is Deadlock matchmaking rigged?

<div class="answer" markdown>
**Ranked: no.** **Standard: partly.** Lobbies get harder after wins and easier after losses.
</div>

{{ heroes() }}

{{ tiles(
  (f.matches | big, "matches"),
  (f.players | big, "players"),
  (f.ranked_share | pct0, "ranked")
) }}

<div class="findings" markdown>
<div markdown>
### [Streaks](streaks.md)
Ten-loss streaks are rarer than luck predicts.
</div>
<div markdown>
### [Standard's correction](standard-correction.md)
After 5+ wins you win {{ f.s_after5w | mag }} points less.
</div>
<div markdown>
### [Teammates](teammates.md)
Ranked teams are even. New players tip Standard.
</div>
<div markdown>
### [Stomps](stomps.md)
{{ f.one_sided | one_in }} games is one-sided. {{ f.winner_behind | pct0 }} of winners trailed.
</div>
<div markdown>
### [Smurfs and leavers](smurfs-leavers.md)
Few smurfs. A leaver in {{ f.s_leaver | one_in }} Standard games.
</div>
<div markdown>
### [Patches and regions](patches-regions.md)
One-sided ranked games: {{ f.r_os_early | pct0 }} to {{ f.r_os_peak | pct0 }} after one patch.
</div>
<div markdown>
### [Climbing](climbing.md)
{{ f.break_even | pct0 }} win rate holds your rank.
</div>
<div markdown>
### [Predictability](predictability.md)
Hindsight calls {{ f.r_predict | pct0 }} of ranked games.
</div>
</div>

{{ f.first_day | day_short }} to {{ f.last_day | day_long }}. [Methods](methods.md).
