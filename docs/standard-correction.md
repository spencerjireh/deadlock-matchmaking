# Standard's correction

<div class="answer" markdown>
Standard reacts to your last few results: harder lobby after wins, easier after losses. Ranked does not.
</div>

## After a streak

{{ chart("after_streak", "Next-game win rate against your own record") }}

- **Standard:** {{ f.s_after5w | mag }} points worse after 5+ wins, {{ f.s_after5l | mag }} better after 5+ losses.
- **Ranked:** {{ f.r_after5w | mag }} better after 5+ wins, {{ f.r_after5l | mag }} worse after 5+ losses.

??? note "Method"
    Expected win rate after *k* straight losses is wins / (games − k); after *k* wins, (wins − k) / (games − k).

## A harder lobby, not worse teammates

{{ chart("next_lobby", "Long-run win rate of the other players in your next game") }}

After 5+ Standard wins, teammates average {{ f.s_mates_5w | pct }} and opponents {{ f.s_enemies_5w | pct }}. Both
sides move up together.

## Order matters, not record

{{ chart("last5_order", "Same 3-2 record, different order") }}

In Standard, WWWLL is followed by {{ f.s_wwwll | pts }} points and LLWWW by {{ f.s_llwww | pts }}.

## Memory

{{ chart("memory", "Effect of a win N games ago on your next game") }}

Standard: {{ f.s_lag1 | pts }}, {{ f.s_lag2 | pts }}, {{ f.s_lag3 | pts }} for the last three games, near zero
past five. Ranked: small and positive.

??? note "Method"
    Regression of each result on the player's previous twelve, 50+ games, shuffled baseline subtracted.
