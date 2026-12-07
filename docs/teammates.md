# Teammates

<div class="answer" markdown>
Ranked teams are even. The best player's teammates are weaker by arithmetic. New players in Standard are the real
imbalance.
</div>

## "My team is always worse"

{{ chart("team_weaker", "How often your teammates are lower-rated than your opponents") }}

{{ f.top_team_weaker | pct0 }} for the top-ranked player, {{ f.bottom_team_weaker | pct0 }} for the lowest.
Balanced totals require it: the best and worst player share a team {{ f.worst_on_best | pct0 }} of the time.

??? note "Method"
    Ranked 6v6 lobbies with 10+ visible ranks ({{ f.rank_lobbies | big }} matches).

## Are teams even?

{{ chart("better_team", "Does the higher-rated team win?") }}

{{ f.within_one | pct0 }} of ranked games are within one sub-rank. The higher-rated team wins
{{ f.better_wr | pct }} overall.

## Loser's queue?

After 5+ ranked wins, teammates shift {{ f.lq_5w | abs | round(3) }} of a sub-rank against you. Nothing.

## New players

{{ chart("new_players", "Win rate of the team with more brand-new players") }}

One extra new player: {{ f.new1 | pct }}. Two: {{ f.new2 | pct }}. {{ f.any_new | pct0 }} of Standard lobbies have
at least one.

??? note "Method"
    Brand-new: first ten games ever, including before July 30.
