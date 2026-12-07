# Climbing in Ranked

<div class="answer" markdown>
**Can you climb?** Yes, and the system leans in your favour. In Season 2 a win pays more than a loss costs, so a
win rate of about {{ f.break_even | pct0 }} is enough to hold your rank. Players who won 60% of a long stretch
ranked up every single time.
</div>

## What a win pays

{{ chart("win_points", "Rank points for a ranked win", "Season 2, by how many wins in a row the player had going into the game") }}

A ranked win is worth {{ f.win_base | num }} points. From the third win in a row a streak bonus applies:
{{ f.win_s2 | num }}, then {{ f.win_s3 | num }}, {{ f.win_s4 | num }}, and {{ f.win_s5 | num }} from the sixth
straight win on. Each sub-rank is roughly 1,000 points wide.

## What a loss costs

On paper a loss costs {{ f.loss_plain | mag(0) }} points. In practice the average loss costs
{{ f.loss_actual | mag(0) }}, because demotion shields absorb part or all of the hit on
{{ f.shield_share | pct0 }} of losses.

Put together, the average win is worth about {{ f.avg_win | num }} points and the average loss about
{{ f.loss_actual | mag(0) }}. The win rate at which those cancel out is {{ f.break_even | pct }}. Anyone winning
more often than that gains points over time.

## Who ranked up

{{ chart("ranked_up", "Who finished at a higher rank, by season win rate", "Season 2 players with at least 20 placed games") }}

Among players with a losing record in Season 2, {{ f.losing_up | pct0 }} finished at least one sub-rank higher than
they started and {{ f.losing_gained | pct0 }} gained points. Even with a win rate between 45% and 48%,
{{ f.up_45_48 | pct0 }} ranked up. Below 45% it drops to {{ f.up_u45 | pct0 }}.

The grey bars show what would happen if every game were worth a flat 350 points either way: nobody below 50%
would gain anything. The streak bonus and the shields are doing the lifting.

## If you are good, you climb

Take every account's first 48 placed games of Season 2 and keep the ones with at least a 60% win rate over that
stretch: {{ f.stretches | num }} accounts. {{ f.stretch_up | pct0 }} of them ranked up, gaining
{{ f.stretch_gain | num }} points on average, about {{ (f.stretch_gain / 1000) | round | int }} sub-ranks.

??? note "How this was measured"
    Season 2 began on November 5. Only games after an account's placement games are counted. Points are the game's
    own record of each player's rank progress before and after the match; "on paper" is the change the game
    recorded as intended before shields were applied. Sub-rank boundaries were read off the data.
