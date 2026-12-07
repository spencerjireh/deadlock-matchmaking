# Streaks

<div class="answer" markdown>
Long losing streaks are rarer than luck predicts, in both modes.
</div>

## Luck is streaky

In 100 fair coin flips, {{ f.coin_ge5 | pct0 }} of runs contain five tails in a row, {{ f.coin_ge7 | pct0 }} seven,
{{ f.coin_ge10 | pct }} ten.

## Real players against luck

{{ chart("streaks_vs_luck", "Players with a long losing streak, as % of what luck gives") }}

| 10+ loss streak | Real | Luck |
|---|---|---|
| Ranked | {{ f.r_ge10_real | num }} | {{ f.r_ge10_coin | num }} |
| Standard | {{ f.s_ge10_real | num }} | {{ f.s_ge10_coin | num }} |

??? note "Method"
    Luck: each player's games replayed as coin flips weighted by their own win rate, averaged over five runs.

## Win streak, then losing streak?

Share of 3+ losing streaks that start right after a 3+ win streak:

| | Real | Shuffled |
|---|---|---|
| Ranked | {{ f.r_after_win_real | pct }} | {{ f.r_after_win_luck | pct }} |
| Standard | {{ f.s_after_win_real | pct }} | {{ f.s_after_win_luck | pct }} |

## Forced 50%?

{{ chart("near_50", "Players finishing between 45% and 55%") }}

Ranked spreads players out more than coin flips would. Standard bunches them slightly.

??? note "Method"
    Players with 50+ games. Ranked uses Season 1 only.
