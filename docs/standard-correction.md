# Standard's correction

<div class="answer" markdown>
Standard gives you a harder lobby after wins and an easier one after losses. Ranked does not.
</div>

## After a streak

{{ chart("after_streak", "Next-game win rate against your own record") }}

After 5+ wins: {{ f.s_after5w | pts }} points in Standard, {{ f.r_after5w | pts }} in Ranked.

## The whole lobby shifts

{{ chart("next_lobby", "Win rate of the other players in your next game") }}

Teammates and opponents get stronger together.

## Order matters, not record

{{ chart("last5_order", "Same 3-2 record, different order") }}

Standard reacts to your last two or three games.
