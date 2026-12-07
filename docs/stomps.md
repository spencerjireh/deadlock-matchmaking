# Stomps

<div class="answer" markdown>
{{ f.one_sided | one_in }} games is one-sided. {{ f.winner_behind | pct0 }} of winners were behind at some point.
</div>

## Leads

{{ chart("lead20", "Win rate of the team ahead at minute 20") }}

A 20% soul lead at minute 20 wins {{ f.lead_big | pct0 }} of the time. That is a one-sided game:
{{ f.r_one_sided | pct }} of Ranked, {{ f.s_one_sided | pct }} of Standard.

## Comebacks

{{ chart("comeback_deficit", "Largest soul deficit the winners faced") }}

{{ f.winner_down10k | pct0 }} of winners were down 10,000 or more. Record: {{ f.comeback_deficit | num }}.
