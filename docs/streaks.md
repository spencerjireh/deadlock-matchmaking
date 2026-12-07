# Streaks

<div class="answer" markdown>
Long losing streaks are rarer than luck predicts.
</div>

## Real players against luck

{{ chart("streaks_vs_luck", "Players with a long losing streak, as % of what luck gives") }}

| 10+ losses in a row | Real | Luck |
|---|---|---|
| Ranked | {{ f.r_ge10_real | num }} | {{ f.r_ge10_coin | num }} |
| Standard | {{ f.s_ge10_real | num }} | {{ f.s_ge10_coin | num }} |

## Win streak, then losing streak?

No. Losing streaks that start right after a win streak:

| | Real | Shuffled |
|---|---|---|
| Ranked | {{ f.r_after_win_real | pct }} | {{ f.r_after_win_luck | pct }} |
| Standard | {{ f.s_after_win_real | pct }} | {{ f.s_after_win_luck | pct }} |

## Forced 50%?

{{ chart("near_50", "Players finishing between 45% and 55%") }}

Not in Ranked. Slightly in Standard.
