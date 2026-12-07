# Predictability

<div class="answer" markdown>
Not decided in advance. Hindsight calls {{ f.r_predict | pct0 }} of ranked games and no better than a coin in
Standard.
</div>

## Better team on paper

{{ chart("calibration", "Does the better team on paper win?") }}

| | Correct |
|---|---|
| Ranked | {{ f.r_predict | pct }} |
| Ranked, most lopsided 10% | {{ f.r_predict_top10 | pct0 }} |
| Standard | {{ f.s_predict | pct }} |

??? note "Method"
    Each player's whole-period win rate, including future games, 21+ games, averaged per team.

## Tilt

{{ chart("tilt", "Next-game win rate by time since the last game") }}

Requeueing within 50 minutes of a ranked loss costs {{ f.r_tilt_fast | mag }} points. A break cuts it to
{{ f.r_tilt_break | mag }}.
