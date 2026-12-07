---
hide:
  - navigation
---

# Is Deadlock matchmaking rigged?

<p class="meta" markdown>{{ f.matches | big }} matches · {{ f.players | big }} players · {{ f.first_day | day_short }} to {{ f.last_day | day_long }}</p>

<div class="verdicts" markdown>
<div class="ranked" markdown>
<span>Ranked</span>
**No**

Teams are evenly matched, and a winning record gains rank.
</div>
<div class="standard" markdown>
<span>Standard</span>
**Partly**

Lobby difficulty rises after wins and falls after losses.
</div>
</div>

## "The game gives me losing streaks"

<span class="v no">False</span>

<p class="say" markdown>Fewer players lost 10 games in a row than chance alone would produce. Long losing streaks are a normal result of playing many games.</p>

{{ chart("streak10", "Players who lost 10 or more in a row") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: each player's longest losing streak, from their games in time order. Chance baseline: the same number of games simulated as coin flips weighted by the player's own win rate, averaged over five runs.

{{ table("streaks_vs_luck") }}

{{ source("a02_streaks") }}

</details>

## "It makes me lose after I win"

<span class="v yes">True in Standard</span>

<p class="say" markdown>In Standard, the game after a win streak is played against a stronger lobby, and the win rate falls below the player's average. After a losing streak the reverse happens. Ranked shows no such adjustment.</p>

{{ chart("after5", "Your chance of winning the next game") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: win rate in the game following a streak, minus the win rate expected from the player's overall record. Zero means the streak had no effect. Negative streak values are consecutive losses.

{{ chart("after_streak", "By exact streak length") }}

{{ table("after_streak") }}

{{ chart("last5_order", "Same 3-2 record in the last five, different order") }}

{{ source("a02_streaks", "a08_experiments") }}

</details>

## "My teammates are always worse"

<span class="v no">False</span>

<p class="say" markdown>Teams are balanced on average rank. The highest-ranked player in a lobby is therefore placed with lower-ranked teammates, and the lowest-ranked player with higher-ranked ones.</p>

{{ chart("team_weaker", "How often your teammates are ranked lower than your opponents") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: {{ f.rank_lobbies | big }} ranked games in which at least 10 of 12 players had a visible rank. Players are ordered by rank within the lobby; the average rank of a player's five teammates is compared with that of the six opponents.

{{ table("team_weaker") }}

{{ chart("better_team", "Win rate of the higher-ranked team, by rank gap in sub-ranks") }}

{{ table("better_team") }}

In {{ f.within_one | pct0 }} of ranked games the teams' average ranks differ by less than one sub-rank. Each rank contains six sub-ranks.

{{ source("a03_teams") }}

</details>

## "New players decide games"

<span class="v yes">True in Standard</span>

<p class="say" markdown>A team with one more new player than its opponent wins {{ f.new1 | pct0 }} of games. With two more, it wins {{ f.new2 | pct0 }}.</p>

{{ chart("new_players", "Win rate of the team with more new players") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: a new player is an account in its first ten games. Standard games in which the two teams had different numbers of new players.

{{ table("new_players") }}

{{ source("a03_teams") }}

</details>

## "Games are over by minute 20"

<span class="v partly">Sometimes</span>

<p class="say" markdown>{{ f.one_sided | one_in }} games is effectively decided by minute 20. In {{ f.winner_behind | pct0 }} of games, the winning team trailed at some point.</p>

{{ chart("lead20", "Chance of winning when you're ahead at minute 20") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: team soul totals at minute 20. A game is one-sided if one team leads by 20% or more at that point and wins.

{{ table("lead20") }}

{{ chart("comeback_deficit", "Furthest behind the winners ever were, souls (thousands)") }}

{{ source("a04_stomps") }}

</details>

## "Leavers lose games"

<span class="v yes">True</span>

<p class="say" markdown>A player abandons {{ f.s_leaver | one_in }} Standard games and {{ f.r_leaver | one_in }} Ranked games. The team left short wins rarely, and less often the earlier the player leaves.</p>

{{ chart("leavers", "Win rate of the team that lost a player") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: games in which exactly one team had a player abandon, grouped by the minute the first player left. {{ f.r_leave_at_end | pct0 }} of ranked leavers left in the final two minutes.

{{ table("leavers") }}

{{ source("a05_smurfs_leavers") }}

</details>

## "Matchmaking got worse"

<span class="v no">False</span>

<p class="say" markdown>One-sided games became more common after the September 16 patch reduced comeback souls, and less common after the October 30 patch restored them. The rank gap between teams did not change over the period.</p>

{{ chart("one_sided_weekly", "Stomps per week, % of games") }}

<details class="more" markdown>
<summary>Data and method</summary>

The chart shows the weekly difference between the two teams' average ranks, in sub-ranks. The table lists the weekly share of one-sided games.

{{ chart("gap_weekly", "Rank gap between teams, by week") }}

{{ table("one_sided_weekly") }}

{{ source("a04_stomps", "a06_matchmaker_quality") }}

</details>

## "You can't climb"

<span class="v no">False</span>

<p class="say" markdown>A win awards more points than a loss removes. A win rate of {{ f.break_even | pct0 }} is sufficient to hold rank.</p>

{{ ranks() }}

{{ chart("ranked_up", "Players who ranked up, by win rate") }}

<details class="more" markdown>
<summary>Data and method</summary>

Method: Season 2 players with at least 20 games after placement. The average win awards {{ f.avg_win | num }} points; the average loss removes {{ f.loss_actual | mag(0) }}. Demotion shields reduce {{ f.shield_share | pct0 }} of losses, and consecutive wins award a bonus.

{{ chart("win_points", "Points for a win, by win streak") }}

{{ table("ranked_up") }}

{{ source("a07_climb") }}

</details>

## Heroes that get stomped most

{{ chart("stomped_heroes", "Share of each hero's ranked games lost in a stomp") }}

<details class="more" markdown>
<summary>Data and method</summary>

Heroes with at least 20,000 ranked games.

{{ table("stomped_heroes") }}

{{ source("a06_matchmaker_quality") }}

</details>

## About

Data: [Deadlock API](https://deadlock-api.com/) match archive. Code: [GitHub](https://github.com/spencerjireh/deadlock-matchmaking).
Inspired by [SWOT's video](https://www.youtube.com/watch?v=aqL9HCxknVw). Not affiliated with Valve.
