# Smurfs and leavers

<div class="answer" markdown>
Smurfs are few. Leavers are common, but most leave once the game is lost.
</div>

## Smurfs

Of {{ f.smurf_pool | num }} low-starting ranked accounts, {{ f.smurf_found | num }} won 14+ of their first 20.
Luck gives {{ f.smurf_luck | num }}. Excess: about {{ f.smurf_excess | num }} ({{ f.smurf_excess_share | pct }}).

{{ chart("hot_start", "First 10 ranked games against the next 10") }}

??? note "Method"
    Low-starting: first visible rank in the bottom four tiers.

## Leavers

A leaver in {{ f.r_leaver | one_in }} Ranked games and {{ f.s_leaver | one_in }} Standard games.

{{ chart("leavers", "Win rate of the team that loses a player") }}

{{ f.r_leave_at_end | pct0 }} of ranked leavers quit in the last two minutes.
