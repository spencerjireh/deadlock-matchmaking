# Is Deadlock matchmaking rigged?

<p class="meta" markdown>{{ f.matches | big }} matches · {{ f.players | big }} players · {{ f.first_day | day_short }} to {{ f.last_day | day_long }}</p>

<div class="verdicts" markdown>
<div class="ranked" markdown>
<span>Ranked</span>
**No**

No forced streaks, even teams, winning climbs.
</div>
<div class="standard" markdown>
<span>Standard</span>
**Partly**

Lobbies get harder after wins, easier after losses.
</div>
</div>

{{ chart("after_streak", "Next-game win rate against your own record, by streak") }}

<div class="chapters" markdown>
- [Streaks](streaks.md) Ten-loss streaks are rarer than luck predicts.
- [Standard's correction](standard-correction.md) After 5+ wins you win {{ f.s_after5w | mag }} points less.
- [Teammates](teammates.md) Ranked teams are even. New players tip Standard.
- [Stomps](stomps.md) {{ f.one_sided | one_in }} games is one-sided. {{ f.winner_behind | pct0 }} of winners trailed.
- [Smurfs and leavers](smurfs-leavers.md) Few smurfs. A leaver in {{ f.s_leaver | one_in }} Standard games.
- [Patches and regions](patches-regions.md) One patch took one-sided games from {{ f.r_os_early | pct0 }} to {{ f.r_os_peak | pct0 }}.
- [Climbing](climbing.md) {{ f.break_even | pct0 }} win rate holds your rank.
- [Predictability](predictability.md) Hindsight calls {{ f.r_predict | pct0 }} of ranked games.
- [Methods](methods.md) Data, definitions, limits.
</div>
