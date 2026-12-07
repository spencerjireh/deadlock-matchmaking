# Climbing

<div class="answer" markdown>
A win pays more than a loss costs. {{ f.break_even | pct0 }} holds your rank.
</div>

{{ ranks() }}

## Points

{{ chart("win_points", "Rank points for a win, by win streak") }}

| | Points |
|---|---|
| Average win | +{{ f.avg_win | num }} |
| Average loss | −{{ f.loss_actual | mag(0) }} |

Shields soften {{ f.shield_share | pct0 }} of losses.

## Who ranked up

{{ chart("ranked_up", "Finished a sub-rank higher, by season win rate") }}

{{ f.losing_up | pct0 }} of players with a losing record ranked up.
