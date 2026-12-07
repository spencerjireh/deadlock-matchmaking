# Stomps and comebacks

<div class="answer" markdown>
**Are games decided early?** About {{ f.one_sided | one_in }} are. A large soul lead at minute 20 is very hard to
overturn, but most games are not like that: {{ f.winner_behind | pct0 }} of winning teams were behind at some
point.
</div>

## How many games are one-sided?

Call a game one-sided if one team is at least 20% ahead on souls at minute 20 and goes on to win.

- {{ f.one_sided | pct }} of all games are one-sided by that definition
- {{ f.r_one_sided | pct }} in Ranked, {{ f.s_one_sided | pct }} in Standard
- {{ f.stomp_lt25 | pct }} are one-sided and over before minute 25

The other {{ (1 - f.one_sided) | pct0 }} are still a contest at minute 20.

## What a lead is worth

{{ chart("lead20", "Ahead at minute 20: how often that team wins", "By the size of the leading team's soul advantage") }}

A lead under 5% barely matters: the team in front wins {{ f.lead_small | pct0 }} of the time. At 10 to 15% it is
{{ f.lead_mid | pct0 }}. Past 20% the game is nearly over ({{ f.lead_big | pct0 }}), and a 30% lead wins
{{ f.lead_huge | pct0 }} of the time.

The same lead is worth more the later it comes, because there is less time left to undo it:

{{ chart("snowball", "The same lead is worth more later in the game", "Leading team's win rate by size of soul lead, measured at different minutes") }}

??? note "How this was measured"
    Team souls are the sum of the six players' net worth at fixed sample times (minutes 3, 6, 9, 12, 15, 20, 25
    and every five minutes after). The lead is the leading team's souls divided by the trailing team's, minus one.
    Only full 6v6 games that reached the sample time are counted.

## Comebacks are normal

In {{ f.winner_behind | pct0 }} of games the winning team trailed on souls at some sample point. In
{{ f.winner_down10k | pct0 }} the winners were down by 10,000 souls or more.

{{ chart("comeback_deficit", "How far behind were eventual winners at their worst?", "Largest soul deficit the winning team faced during the game") }}

The largest comeback with nobody leaving was a {{ f.comeback_mode }} game on {{ f.comeback_day | day_short }}. The
eventual winners were {{ f.comeback_deficit | num }} souls behind at minute {{ f.comeback_minute | round | int }}
of a game that lasted {{ f.comeback_length | round | int }} minutes.
