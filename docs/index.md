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

## "It makes me lose after I win"

<span class="v yes">True in Standard</span>

<p class="say" markdown>After a win streak, Standard puts you in a tougher game. After a losing streak, an easier one. Ranked doesn't do this.</p>

{{ chart("after5", "Your chance of winning the next game") }}

## "My teammates are always worse"

<span class="v no">False</span>

<p class="say" markdown>Teams are balanced. If you're the best player in the game, your teammates have to be weaker to make it fair.</p>

{{ chart("team_weaker", "How often your teammates are ranked lower than your opponents") }}

## "New players decide games"

<span class="v yes">True in Standard</span>

<p class="say" markdown>The team with one more new player wins only {{ f.new1 | pct0 }} of the time. With two more, {{ f.new2 | pct0 }}.</p>

{{ chart("new_players", "Win rate of the team with more new players") }}

## "Games are over by minute 20"

<span class="v partly">Sometimes</span>

<p class="say" markdown>{{ f.one_sided | one_in }} games is a stomp. But {{ f.winner_behind | pct0 }} of winning teams were behind at some point.</p>

{{ chart("lead20", "Chance of winning when you're ahead at minute 20") }}

## "Leavers lose games"

<span class="v yes">True</span>

<p class="say" markdown>Someone leaves in {{ f.s_leaver | one_in }} Standard games and {{ f.r_leaver | one_in }} Ranked games. The team left short rarely wins.</p>

{{ chart("leavers", "Win rate of the team that lost a player") }}

## "Matchmaking got worse"

<span class="v no">False</span>

<p class="say" markdown>Stomps rose after a September patch and fell when it was reversed. Team balance never changed.</p>

{{ chart("one_sided_weekly", "Stomps per week, % of games") }}

## "You can't climb"

<span class="v no">False</span>

<p class="say" markdown>A win gives more points than a loss takes. Winning {{ f.break_even | pct0 }} of your games is enough to hold your rank.</p>

{{ ranks() }}

{{ chart("ranked_up", "Players who ranked up, by win rate") }}

## Heroes that get stomped most

{{ chart("stomped_heroes", "Share of each hero's ranked games lost in a stomp") }}

## About

Data: [Deadlock API](https://deadlock-api.com/). Stomp: 20%+ ahead on souls at minute 20, and wins. New player: first ten
games. Pure luck: every player's games replayed as coin flips at their own win rate.
[Code](https://github.com/spencerjireh/deadlock-matchmaking). Inspired by
[SWOT's video](https://www.youtube.com/watch?v=aqL9HCxknVw).
