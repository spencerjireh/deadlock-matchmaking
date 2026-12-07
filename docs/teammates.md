# Teammates and new players

<div class="answer" markdown>
**Do good players get worse teammates?** On paper, yes, and it cannot be otherwise: if you are the best player in
the lobby, balancing the teams means your teammates must be lower-rated than your opponents. Ranked teams are
almost always within one sub-rank of each other. The real imbalance is brand-new players in Standard.
</div>

## "My team is always worse than theirs"

Rank every player in a ranked lobby from 1 (highest rank) to 12 (lowest). For each position, how often are that
player's five teammates lower-rated, on average, than the six opponents?

{{ chart("team_weaker", "How often your teammates are lower-rated than your opponents", "Ranked lobbies, by where you sit in the lobby's rank order") }}

The highest-ranked player has weaker teammates in {{ f.top_team_weaker | pct0 }} of games. The lowest-ranked
player has weaker teammates in only {{ f.bottom_team_weaker | pct0 }}. In the middle it is close to even
({{ f.sixth_team_weaker | pct0 }} for the sixth-ranked player, {{ f.seventh_team_weaker | pct0 }} for the
seventh).

This is what fair teams look like from the inside. To make two teams add up to the same total, the system has to
put weaker players next to the strongest one. When a lobby has a single best and a single worst player, they are
on the same team {{ f.worst_on_best | pct0 }} of the time. If you are usually the best player in your games, your
teammates really are usually worse than your opponents, and the match is still even.

??? note "How this was measured"
    Ranked 6v6 lobbies where at least 10 of the 12 players have a visible rank ({{ f.rank_lobbies | big }}
    matches). Ranks are converted to a continuous sub-rank scale (six sub-ranks per tier). Ties in rank order are
    broken at random, and exact ties between the two averages count as half.

## Are the teams actually even?

{{ chart("better_team", "Does the higher-rated team win?", "Ranked lobbies, by the gap between the two teams' average rank") }}

In {{ f.within_one | pct0 }} of ranked games the two teams' average ranks are within one sub-rank of each other;
the average gap is {{ f.mean_gap | round(2) }} of a sub-rank. In those close games the higher-rated team wins
{{ f.better_wr_close | pct }} of the time, which is as near to a coin flip as it gets. Across all ranked games the
higher-rated team wins {{ f.better_wr | pct }}.

When the gap does open up to two or three sub-ranks, the better team wins {{ f.better_wr_far | pct0 }} of the time.
Those games are rare.

## Is there a "loser's queue" in Ranked?

If Ranked gave you worse teammates after a win streak, the gap between your teammates and your opponents would
shift. After five or more ranked wins it moves by {{ f.lq_5w | abs | round(3) }} of a sub-rank against you; after
five or more losses it moves {{ f.lq_5l | abs | round(3) }} in your favour. One sub-rank is the smallest step on
the rank ladder, so this is about one hundredth of the smallest visible difference. There is no loser's queue in
Ranked.

## Brand-new players are the real imbalance

Standard is where new accounts start, and it has to guess how good they are.

{{ chart("new_players", "Win rate of the team with more brand-new players", "Standard lobbies. Brand-new means one of the account's first ten games ever.") }}

A team with one more brand-new player than the other side wins {{ f.new1 | pct }} of the time. With two more it
wins {{ f.new2 | pct }}, with three more {{ f.new3 | pct }}, with four more {{ f.new4 | pct }}.

This is common. {{ f.any_new | pct0 }} of Standard lobbies contain at least one player in their first ten games,
and {{ f.new_vs_200 | pct0 }} put such a player in the same game as someone with 200 or more games behind them.
If a Standard game feels decided by who got the new player, it often was.

??? note "How this was measured"
    "First ten games ever" counts each account's full history, including games played before July 30, so that returning veterans are not mistaken for new players. Only 6v6 Standard lobbies where
    the two teams have different numbers of new players are included.
