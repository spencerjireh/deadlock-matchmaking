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

Fair teams. Win and you climb.
</div>
<div class="standard" markdown>
<span>Standard</span>
**Partly**

Win a few and your next game gets harder.
</div>
</div>

## "The game gives me losing streaks"

<span class="v no">False</span>

<p class="say" markdown>Losing 10 in a row happens less often than it would by pure luck.</p>

{{ chart("streak10", "Players who lost 10 or more in a row") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Every player's games in order; their longest losing streak. Pure luck: the same games replayed as coin flips at that player's own win rate, average of five runs.

{{ table("streaks_vs_luck") }}

{{ source("a02_streaks") }}

</details>

## "It makes me lose after I win"

<span class="v yes">True in Standard</span>

<p class="say" markdown>After a win streak, Standard puts you in a tougher game. After a losing streak, an easier one. Ranked doesn't do this.</p>

{{ chart("after5", "Your chance of winning the next game") }}

<details class="more" markdown>
<summary>Breakdown</summary>

For each game: did the player win, minus what their own record predicts if results came in random order. Negative streak = losses in a row.

{{ chart("after_streak", "By exact streak length") }}

{{ table("after_streak") }}

{{ chart("last5_order", "Same 3-2 record in the last five, different order") }}

{{ source("a02_streaks", "a08_experiments") }}

</details>

## "My teammates are always worse"

<span class="v no">False</span>

<p class="say" markdown>Teams are balanced. If you're the best player in the game, your teammates have to be weaker to make it fair.</p>

{{ chart("team_weaker", "How often your teammates are ranked lower than your opponents") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Ranked 6v6 games with 10+ visible ranks ({{ f.rank_lobbies | big }}). Players ordered by rank; teammates' average rank against opponents' average.

{{ table("team_weaker") }}

{{ chart("better_team", "Win rate of the higher-ranked team, by rank gap in sub-ranks") }}

{{ table("better_team") }}

{{ f.within_one | pct0 }} of ranked games have teams within one sub-rank (six sub-ranks per rank).

{{ source("a03_teams") }}

</details>

## "New players decide games"

<span class="v yes">True in Standard</span>

<p class="say" markdown>The team with one more new player wins only {{ f.new1 | pct0 }} of the time. With two more, {{ f.new2 | pct0 }}.</p>

{{ chart("new_players", "Win rate of the team with more new players") }}

<details class="more" markdown>
<summary>Breakdown</summary>

New player: an account in its first ten games ever. Standard 6v6 games where the teams have different numbers of new players.

{{ table("new_players") }}

{{ source("a03_teams") }}

</details>

## "Games are over by minute 20"

<span class="v partly">Sometimes</span>

<p class="say" markdown>{{ f.one_sided | one_in }} games is a stomp. But {{ f.winner_behind | pct0 }} of winning teams were behind at some point.</p>

{{ chart("lead20", "Chance of winning when you're ahead at minute 20") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Team souls at minute 20, leader divided by trailer. Stomp: 20%+ ahead and wins.

{{ table("lead20") }}

{{ chart("comeback_deficit", "Furthest behind the winners ever were, souls (thousands)") }}

{{ source("a04_stomps") }}

</details>

## "Leavers lose games"

<span class="v yes">True</span>

<p class="say" markdown>Someone leaves in {{ f.s_leaver | one_in }} Standard games and {{ f.r_leaver | one_in }} Ranked games. The team left short rarely wins.</p>

{{ chart("leavers", "Win rate of the team that lost a player") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Games where exactly one team had a player abandon, by when the first one left. {{ f.r_leave_at_end | pct0 }} of ranked leavers quit in the last two minutes, after the game was lost.

{{ table("leavers") }}

{{ source("a05_smurfs_leavers") }}

</details>

## "Matchmaking got worse"

<span class="v no">False</span>

<p class="say" markdown>Stomps rose after a September patch and fell when it was reversed. Team balance never changed.</p>

{{ chart("one_sided_weekly", "Stomps per week, % of games") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Stomps as a share of each week's games. Rank gap: difference between the two teams' average rank, in sub-ranks.

{{ chart("gap_weekly", "Rank gap between teams, by week") }}

{{ table("one_sided_weekly") }}

{{ source("a04_stomps", "a06_matchmaker_quality") }}

</details>

## "You can't climb"

<span class="v no">False</span>

<p class="say" markdown>A win gives more points than a loss takes. Winning {{ f.break_even | pct0 }} of your games is enough to hold your rank.</p>

{{ ranks() }}

{{ chart("ranked_up", "Players who ranked up, by win rate") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Season 2, players with 20+ games after placement. Average win +{{ f.avg_win | num }} points, average loss −{{ f.loss_actual | mag(0) }}; shields soften {{ f.shield_share | pct0 }} of losses.

{{ chart("win_points", "Points for a win, by win streak") }}

{{ table("ranked_up") }}

{{ source("a07_climb") }}

</details>

## Heroes that get stomped most

{{ chart("stomped_heroes", "Share of each hero's ranked games lost in a stomp") }}

<details class="more" markdown>
<summary>Breakdown</summary>

Heroes with 20,000+ ranked games.

{{ table("stomped_heroes") }}

{{ source("a06_matchmaker_quality") }}

</details>

## About

Data: [Deadlock API](https://deadlock-api.com/). Stomp: 20%+ ahead on souls at minute 20, and wins. New player: first ten
games. Pure luck: every player's games replayed as coin flips at their own win rate.
[Code](https://github.com/spencerjireh/deadlock-matchmaking). Inspired by
[SWOT's video](https://www.youtube.com/watch?v=aqL9HCxknVw).
