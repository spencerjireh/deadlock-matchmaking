# Predictability

<div class="answer" markdown>
Games are not decided in advance.
</div>

## Better team on paper

{{ chart("calibration", "Does the better team on paper win?") }}

Knowing every player's full-season win rate calls {{ f.r_predict | pct }} of ranked games and
{{ f.s_predict | pct }} of Standard games.

## Tilt

{{ chart("tilt", "Next-game win rate by time since the last game") }}

Requeueing right after a ranked loss costs {{ f.r_tilt_fast | mag }} points.
