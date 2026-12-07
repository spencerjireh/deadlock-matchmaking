# Teammates

<div class="answer" markdown>
Ranked teams are even. New players in Standard are the real imbalance.
</div>

## "My team is always worse"

{{ chart("team_weaker", "How often your teammates are lower-rated than your opponents") }}

True for the best player in the lobby, by arithmetic: even teams put weaker players beside the strongest.

## Are teams even?

{{ chart("better_team", "Does the higher-rated team win?") }}

{{ f.within_one | pct0 }} of ranked games are within one sub-rank.

## Loser's queue?

No. After 5+ ranked wins, teammates shift by {{ f.lq_5w | abs | round(3) }} of a sub-rank.

## New players

{{ chart("new_players", "Win rate of the team with more new players") }}

{{ f.any_new | pct0 }} of Standard lobbies have a player in their first ten games.
