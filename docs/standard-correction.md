# What Standard does after wins and losses

<div class="answer" markdown>
**Does the game make it harder after you win?** In Standard, yes. After a run of wins your next game is measurably
harder, and after a run of losses it is easier. It reacts to your last few results, not to your overall record.
Ranked does not do this.
</div>

## The game after a streak

For every game, compare whether the player won with what their own record says should happen. A player who wins
52% of the time should win about 52% of the games that follow a losing streak, if the order of results is random.

{{ chart("after_streak", "How you do in the game after a streak", "Win rate in the next game, compared with the player's own record. Zero means the streak made no difference.") }}

The two modes point in opposite directions.

**Standard** pushes back. After five or more wins, players win {{ f.s_after5w | mag }} points less often than
their record predicts. After five or more losses they win {{ f.s_after5l | mag }} points more often.

**Ranked** shows a small effect the other way. After five or more wins, players do {{ f.r_after5w | mag }} points
better than their record; after five or more losses, {{ f.r_after5l | mag }} points worse. That is what you would
expect from ordinary form and tilt, or from a player whose rank has not yet caught up with their skill. It is the
opposite of a system that punishes winning.

??? note "How this was measured"
    If a player's results came in random order, the chance of winning the game after *k* straight losses is
    wins / (games − k), and after *k* straight wins it is (wins − k) / (games − k). The chart shows the real win
    rate minus that expectation, in percentage points, averaged over every game that followed such a streak.
    Splitting accounts into two halves gives the same values to within a tenth of a point.

## How Standard does it: a harder lobby, not worse teammates

Standard has no visible rank, so lobby strength is measured by the other players' long-run win rates.

{{ chart("next_lobby", "Who you get matched with after a streak", "Average long-run win rate of the other players in your next game") }}

After five or more losses in Standard, the other eleven players in the next lobby have an average long-run win
rate of {{ f.s_lobby_5l | pct }}. After five or more wins it is {{ f.s_lobby_5w | pct }}. The whole lobby gets
stronger or weaker with your recent results.

It is not a case of weak teammates and strong opponents. After a win streak in Standard your teammates average
{{ f.s_mates_5w | pct }} and your opponents {{ f.s_enemies_5w | pct }}: both sides move up together. You are being
treated as a better player than you were five games ago and placed in a tougher game.

## It reacts to the order of results, not the record

Take players whose last five games were three wins and two losses. If the system looked at their record, the order
would not matter. It does.

{{ chart("last5_order", "Same record, different order", "Next-game win rate against own record, by the exact sequence of the last five results") }}

In Standard, ending on two losses (WWWLL) is followed by a game that goes {{ f.s_wwwll | mag }} points better than
expected. Ending on three wins (LLWWW) is followed by one that goes {{ f.s_llwww | mag }} points worse. Same
record, opposite treatment. In Ranked the same two sequences give {{ f.r_wwwll | pts }} and {{ f.r_llwww | pts }}.

## How far back it remembers

{{ chart("memory", "How much each past result moves your next game", "Effect of a win N games ago on the chance of winning the next game") }}

In Standard, a win one game ago lowers your next win chance by {{ f.s_lag1 | mag }} points, a win two games ago by
{{ f.s_lag2 | mag }}, three games ago by {{ f.s_lag3 | mag }}. Beyond about five games the effect is close to
zero ({{ f.s_lag_far | pts(2) }} on average for games seven to twelve back). On top of that, two results in a row
of the same kind add an extra {{ f.s_pair | mag }} points in the opposite direction.

In Ranked every weight is small and positive ({{ f.r_lag1 | pts(2) }} for the most recent game): past wins
slightly predict future wins, which is what skill looks like.

??? note "How this was measured"
    A linear regression of each game's result (minus the player's own win rate) on that player's previous twelve
    results, coded +1 for a win and −1 for a loss, plus one extra term for "the last two results were the same".
    Players need at least 50 games in the mode. The same regression on randomly shuffled results gives a small
    negative baseline, which has been subtracted.

## What this means for you

Standard is not trying to make you lose. It is trying to find a fair game quickly, using very recent results as
its guide. The side effect is that a hot streak is followed by tougher games and a cold streak by softer ones, and
that long losing streaks are much rarer in Standard than luck would produce. If you want your results to follow
your skill rather than your last three games, that is what Ranked does.
