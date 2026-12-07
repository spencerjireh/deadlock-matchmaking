# Patches, regions and time of day

<div class="answer" markdown>
**Did matchmaking get worse?** The rank gap between teams has stayed flat since July. What changed was the game:
a September patch that reduced comeback souls made one-sided games much more common, and reversing it at the end
of October brought them back down. Where and when you play matters more than any patch.
</div>

## One-sided games followed the patches

{{ chart("one_sided_weekly", "One-sided games, week by week", "Share of games where one team led by 20% or more on souls at minute 20 and won") }}

Until mid-September about {{ f.r_os_early | pct }} of ranked games were one-sided. After the September 16 patch
cut comeback souls, the share climbed week after week to a peak of {{ f.r_os_peak | pct }}. The October 30 patch
raised the comeback bonus again and the share fell to about {{ f.r_os_late | pct }}.

Over the same period the matchmaker's own output barely moved:

{{ chart("gap_weekly", "The rank gap between teams stayed flat", "Ranked: average difference between the two teams' average rank, in sub-ranks") }}

Games became more lopsided because leads became harder to overturn, not because teams became less even.

## Lobbies did get wider

One thing did drift. The spread between the highest- and lowest-ranked player in a ranked lobby grew through
Season 1.

{{ chart("lobby_spread", "Rank spread inside a ranked lobby", "Average difference between the highest- and lowest-ranked player, in sub-ranks") }}

It went from {{ f.spread_start | round(1) }} sub-ranks in early August to a peak of {{ f.spread_peak | round(1) }},
and now sits at {{ f.spread_now | round(1) }}. The two teams stay balanced against each other, but each team
contains a wider mix of skill than it did in the summer.

## Region

{{ chart("gap_region", "How far apart the teams are, by server region", "Ranked: average gap between team average ranks, in sub-ranks") }}

North America ({{ f.gap_na | round(2) }}) and Europe ({{ f.gap_eu | round(2) }}) get the tightest ranked games.
Asia ({{ f.gap_asia | round(2) }}), South America ({{ f.gap_sa | round(2) }}) and Oceania
({{ f.gap_oce | round(2) }}) have gaps more than twice as large. Fewer players in the queue means the matchmaker
has to accept looser games.

## Time of day

{{ chart("gap_hour", "Team rank gap by local hour", "Ranked: average gap between team average ranks through the day") }}

The same thing happens within a region across the day. In North America the gap is {{ f.na_gap_evening | round(2) }}
sub-ranks at 6pm and {{ f.na_gap_night | round(2) }} at 5am. Queueing at peak hours gets you a fairer game.

??? note "How this was measured"
    Region comes from the server cluster each match was hosted on. Local hour uses one fixed time offset per
    region, so it is approximate, especially for regions that span several time zones.

## Heroes on the wrong end of stomps

{{ chart("stomped_heroes", "Heroes most often on the losing side of a one-sided ranked game", "Share of each hero's ranked games; top 15 heroes with at least 20,000 ranked games") }}

The five heroes most often found on the losing side of a one-sided ranked game are {{ f.stomped_heroes }}. This is
partly win rate and partly play style: heroes that need time to come online suffer most when a game is decided
early.
