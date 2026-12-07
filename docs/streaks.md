# Losing streaks and forced 50%

<div class="answer" markdown>
**Is the game handing out losing streaks?** In Ranked, no: long losing streaks are less common than coin flips
would make them. In Standard they are far less common, because the mode actively breaks streaks up.
</div>

## Streaks happen to everyone

Before looking at real games, it helps to know how streaky pure luck is. Flip a fair coin 100 times and count the
longest run of tails. Across 10,000 such sequences:

- {{ f.coin_ge5 | pct0 }} contain a run of five or more
- {{ f.coin_ge7 | pct0 }} contain a run of seven or more
- {{ f.coin_ge10 | pct }} contain a run of ten or more

A player with a perfectly fair 50% chance every game should expect a five-game losing streak in most
hundred-game stretches. A streak on its own is not evidence of anything.

## Real players against luck

The fair comparison is each player against themselves. Take every player's actual number of games and actual win
rate, replay their season as weighted coin flips, and count how many players end up with a long losing streak.
Then compare with what really happened.

{{ chart("streaks_vs_luck", "Long losing streaks are rarer than luck predicts", "Players whose longest losing streak reached this length: real count as a percentage of the coin-flip count") }}

In Ranked, {{ f.r_ge10_real | num }} players had a losing streak of ten or more. The coin-flip replay produced
{{ f.r_ge10_coin | num }}. The longest real streak was {{ f.r_longest_real | num }} games; the longest in the
replay was {{ f.r_longest_coin | num }}.

In Standard the gap is much wider: {{ f.s_ge10_real | num }} real players against {{ f.s_ge10_coin | num }}
expected. Standard has only {{ f.s_ge10_ratio | pct0 }} as many ten-game losing streaks as chance would give it. The
[next chapter](standard-correction.md) shows why.

??? note "How this was measured"
    For each mode, every account's games were put in time order. The "coin" figure is the average of five
    simulations in which each of a player's games is won with probability equal to that player's overall win rate
    in the mode. Only the player's longest losing streak is counted. Splitting the players into two random halves
    gives the same ratio in each half.

## Does a win streak set you up to lose?

A common version of the claim is that the game lets you win a few, then drops you into a losing streak. If that
were true, losing streaks would start right after win streaks more often than chance allows.

They do not. In Ranked, {{ f.r_after_win_real | pct }} of losing streaks of three or more began immediately after
a win streak of three or more. Shuffling each player's results into a random order gives
{{ f.r_after_win_luck | pct }}. In Standard the real figure is {{ f.s_after_win_real | pct }} against
{{ f.s_after_win_luck | pct }} from shuffling.

## Are players squeezed towards 50%?

If matchmaking forced everyone to 50%, more players would finish near 50% than luck predicts.

{{ chart("near_50", "Share of players who finish between 45% and 55%", "Players with at least 50 games in the mode, against the same players replayed as fair coin flips") }}

In Ranked the opposite is true. Only {{ f.r_near50_real | pct0 }} of players finished between 45% and 55%, where
fair coins would put {{ f.r_near50_coin | pct0 }}. Ranked lets good players win more than half their games and
weaker players lose more than half, at least until their rank catches up. Standard does bunch players slightly
more tightly than chance: {{ f.s_near50_real | pct0 }} against {{ f.s_near50_coin | pct0 }}.

??? note "How this was measured"
    Ranked uses Season 1 only, so that a mid-season rank reset does not blur the picture. The coin-flip comparison
    gives each player the same number of games at exactly 50%.
