# How predictable is a game?

<div class="answer" markdown>
**Is the result decided before the game starts?** No. Even with knowledge the matchmaker does not have, the
winner of a ranked game can be called {{ f.r_predict | pct0 }} of the time. In Standard the same method does no
better than a coin.
</div>

## A generous test

To test the idea that lobbies are stacked, build the most generous predictor possible: for every player in a
lobby, look up their win rate across the whole period, including games they had not played yet. Average it for
each team and pick the team with the higher number.

{{ chart("calibration", "Does the better team on paper win?", "Each point is a group of matches with a similar gap in the two teams' long-run win rates") }}

In Ranked this picks the winner {{ f.r_predict | pct }} of the time. In the 10% of games with the largest gap on
paper it is right {{ f.r_predict_top10 | pct0 }} of the time, and in the most lopsided one in a thousand,
{{ f.r_predict_top01 | pct0 }}. Nothing approaches certainty.

In Standard the same rule is right {{ f.s_predict | pct }} of the time. Long-run win rate tells you nothing about
who wins a Standard game. That fits the [earlier finding](standard-correction.md): Standard keeps adjusting
lobbies to recent results, so everyone's win rate is pulled towards the middle and stops carrying information.

??? note "How this was measured"
    Each player's long-run win rate leaves out the game being predicted and requires at least 21 games in the
    mode. Lobbies need at least five such players on each team. {{ f.r_predict_matches | big }} ranked and
    {{ f.s_predict_matches | big }} Standard matches qualify. Because it uses future games, this predictor knows
    more than any matchmaker could at the time.

## Tilt

One small, real effect: playing again straight after a ranked loss.

{{ chart("tilt", "Does queueing straight after a loss hurt?", "Next-game win rate against own record, by how long the player waited") }}

In Ranked, a game started within 50 minutes of the previous one, after a loss, goes {{ f.r_tilt_fast | mag }}
points worse than the player's record predicts. After a break of a few hours the penalty is
{{ f.r_tilt_break | mag }} points. It is a small edge, but it is free: stopping after a loss costs nothing.

In Standard the picture is dominated by the lobby adjustment described earlier, so a loss is followed by a better
result however long you wait.
