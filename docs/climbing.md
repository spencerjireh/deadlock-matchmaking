# Climbing

<div class="answer" markdown>
A win pays more than a loss costs. {{ f.break_even | pct0 }} holds your rank.
</div>

{{ ranks() }}

## Points

{{ chart("win_points", "Rank points for a win, by current win streak") }}

| | Points |
|---|---|
| Win | {{ f.win_base | num }}, up to {{ f.win_s5 | num }} on a streak |
| Average win | {{ f.avg_win | num }} |
| Loss on paper | {{ f.loss_plain | mag(0) }} |
| Average loss | {{ f.loss_actual | mag(0) }} |

Shields soften {{ f.shield_share | pct0 }} of losses.

## Who ranked up

{{ chart("ranked_up", "Finished a sub-rank higher, by season win rate") }}

{{ f.losing_up | pct0 }} of players with a losing record ranked up. At 60%+ over 48 games,
{{ f.stretch_up | pct0 }} did.

??? note "Method"
    Season 2, from November 5, after placement games.
