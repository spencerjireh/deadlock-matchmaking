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

Teams are fair, and if you win more than you lose you'll climb.
</div>
<div class="standard" markdown>
<span>Standard</span>
**Partly**

It isn't out to get you, but it does hand you tougher games after you win a few.
</div>
</div>

## "The game gives me losing streaks"

<span class="v no">False</span>

<p class="say" markdown>Losing streaks feel personal, but they're just what happens when you play a lot of games. Fewer people lost 10 in a row than you'd expect if every game were a dice roll.</p>

{{ chart("streak10", "Players who lost 10 or more in a row") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

We lined up each player's games in order and found their longest losing streak. For the luck comparison we replayed the same number of games as coin flips, weighted by that player's own win rate, five times over.

{{ table("streaks_vs_luck") }}

{{ source("a02_streaks") }}

</details>

## "It makes me lose after I win"

<span class="v yes">True in Standard</span>

<p class="say" markdown>This one is real, but only in Standard. Go on a win streak and your next lobby is stronger, so you win less than usual. Go on a losing streak and it eases off. Ranked doesn't do any of this.</p>

{{ chart("after5", "Your chance of winning the next game") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

For every game we compared whether the player won with how often they normally win. If streaks didn't matter, the line would sit flat on zero. Losses in a row are on the left, wins on the right.

{{ chart("after_streak", "By exact streak length") }}

{{ table("after_streak") }}

{{ chart("last5_order", "Same 3-2 record in the last five, different order") }}

{{ source("a02_streaks", "a08_experiments") }}

</details>

## "My teammates are always worse"

<span class="v no">False</span>

<p class="say" markdown>It feels that way if you're usually the best player in the lobby, and there's a boring reason. To keep the two teams even, the game has to put the weaker players on your side.</p>

{{ chart("team_weaker", "How often your teammates are ranked lower than your opponents") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

This uses {{ f.rank_lobbies | big }} ranked games where at least 10 of the 12 players had a visible rank. We sorted each lobby from best to worst and compared your five teammates' average rank with the six opponents'.

{{ table("team_weaker") }}

{{ chart("better_team", "Win rate of the higher-ranked team, by rank gap in sub-ranks") }}

{{ table("better_team") }}

In {{ f.within_one | pct0 }} of ranked games the two teams are within one sub-rank of each other. A sub-rank is the smallest step on the ladder; there are six in every rank.

{{ source("a03_teams") }}

</details>

## "New players decide games"

<span class="v yes">True in Standard</span>

<p class="say" markdown>Standard has no good way to rate someone on their first few games, and it shows. If your team has one more new player than theirs, you win about {{ f.new1 | pct0 }} of the time. With two more it drops to {{ f.new2 | pct0 }}.</p>

{{ chart("new_players", "Win rate of the team with more new players") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

A new player here means an account in its first ten games ever. These are Standard games where one team had more of them than the other.

{{ table("new_players") }}

{{ source("a03_teams") }}

</details>

## "Games are over by minute 20"

<span class="v partly">Sometimes</span>

<p class="say" markdown>About {{ f.one_sided | one_in }} games really is over by then. The rest aren't: {{ f.winner_behind | pct0 }} of winning teams were behind at some point in the game.</p>

{{ chart("lead20", "Chance of winning when you're ahead at minute 20") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

We took each team's total souls at minute 20. A stomp is a game where one team was at least 20% ahead at that point and went on to win.

{{ table("lead20") }}

{{ chart("comeback_deficit", "Furthest behind the winners ever were, souls (thousands)") }}

{{ source("a04_stomps") }}

</details>

## "Leavers lose games"

<span class="v yes">True</span>

<p class="say" markdown>Somebody quits in about {{ f.s_leaver | one_in }} Standard games and {{ f.r_leaver | one_in }} Ranked games, and the team that's down a player almost never comes back. The earlier they leave, the worse it gets.</p>

{{ chart("leavers", "Win rate of the team that lost a player") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

These are games where only one team had someone abandon, grouped by when the first player left. Worth knowing: {{ f.r_leave_at_end | pct0 }} of ranked leavers quit in the last two minutes, when the game was already lost.

{{ table("leavers") }}

{{ source("a05_smurfs_leavers") }}

</details>

## "Matchmaking got worse"

<span class="v no">False</span>

<p class="say" markdown>Games did get more one-sided in the autumn, but that was a balance patch, not the matchmaker. Stomps went up when comeback souls were cut in September and came back down when that was undone in October. The teams were just as even the whole time.</p>

{{ chart("one_sided_weekly", "Stomps per week, % of games") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

The first chart is how far apart the two teams' average ranks were each week, in sub-ranks. It barely moves, which is why we don't blame the matchmaker. The table has the weekly stomp numbers.

{{ chart("gap_weekly", "Rank gap between teams, by week") }}

{{ table("one_sided_weekly") }}

{{ source("a04_stomps", "a06_matchmaker_quality") }}

</details>

## "You can't climb"

<span class="v no">False</span>

<p class="say" markdown>The points are tilted in your favour: you gain more for a win than you lose for a loss. You only need to win about {{ f.break_even | pct0 }} of your games to stay where you are.</p>

{{ ranks() }}

{{ chart("ranked_up", "Players who ranked up, by win rate") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

This is Season 2, for players with at least 20 games after placements. The average win is worth +{{ f.avg_win | num }} points and the average loss costs {{ f.loss_actual | mag(0) }}, partly because demotion shields soften {{ f.shield_share | pct0 }} of losses. Win streaks pay extra.

{{ chart("win_points", "Points for a win, by win streak") }}

{{ table("ranked_up") }}

{{ source("a07_climb") }}

</details>

## Heroes that get stomped most

{{ chart("stomped_heroes", "Share of each hero's ranked games lost in a stomp") }}

<details class="more" markdown>
<summary>Show the numbers</summary>

Only heroes with at least 20,000 ranked games are included.

{{ table("stomped_heroes") }}

{{ source("a06_matchmaker_quality") }}

</details>

## About

All of this comes from the public [Deadlock API](https://deadlock-api.com/) match archive, and the
[code is on GitHub](https://github.com/spencerjireh/deadlock-matchmaking) if you want to rerun it. The idea came from
[SWOT's video](https://www.youtube.com/watch?v=aqL9HCxknVw) on the same question. This is a fan project and has nothing to do with Valve.
