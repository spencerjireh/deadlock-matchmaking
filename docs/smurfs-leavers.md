# Smurfs and leavers

<div class="answer" markdown>
Smurfs are few. Leavers are common, but most leave once the game is lost.
</div>

## Smurfs

About {{ f.smurf_excess | num }} low-ranked accounts started hotter than luck allows:
{{ f.smurf_excess_share | pct }} of them.

{{ chart("hot_start", "First 10 ranked games against the next 10") }}

## Leavers

A leaver in {{ f.r_leaver | one_in }} Ranked games and {{ f.s_leaver | one_in }} Standard games.

{{ chart("leavers", "Win rate of the team that loses a player") }}

{{ f.r_leave_at_end | pct0 }} of ranked leavers quit in the last two minutes.
