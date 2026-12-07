# Stomps

<div class="answer" markdown>
{{ f.one_sided | one_in }} games is one-sided by minute 20. {{ f.winner_behind | pct0 }} of winners were behind at
some point.
</div>

## One-sided games

One team 20%+ ahead on souls at minute 20, and wins: {{ f.r_one_sided | pct }} of Ranked,
{{ f.s_one_sided | pct }} of Standard.

## What a lead is worth

{{ chart("lead20", "Win rate of the team ahead at minute 20") }}

{{ chart("snowball", "The same lead is worth more later") }}

??? note "Method"
    Team souls at fixed sample times; lead is the ratio minus one.

## Comebacks

{{ chart("comeback_deficit", "Largest soul deficit the winners faced") }}

{{ f.winner_down10k | pct0 }} of winners were down 10,000+. The record: {{ f.comeback_deficit | num }} souls down
at minute {{ f.comeback_minute | round | int }}, {{ f.comeback_mode }}, {{ f.comeback_day | day_short }}.
