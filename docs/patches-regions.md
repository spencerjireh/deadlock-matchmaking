# Patches and regions

<div class="answer" markdown>
Team balance has not changed since July. A September patch made games more one-sided; October reversed it.
</div>

## Patches

{{ chart("one_sided_weekly", "One-sided games by week") }}

{{ f.r_os_early | pct }} before September 16, {{ f.r_os_peak | pct }} at the peak, {{ f.r_os_late | pct }} after
October 30.

{{ chart("gap_weekly", "Rank gap between teams by week") }}

{{ chart("lobby_spread", "Rank spread inside a ranked lobby") }}

## Region

{{ chart("gap_region", "Team rank gap by region") }}

## Time of day

{{ chart("gap_hour", "Team rank gap by local hour") }}

North America: {{ f.na_gap_evening | round(2) }} sub-ranks at 6pm, {{ f.na_gap_night | round(2) }} at 5am.

??? note "Method"
    Region from the server cluster. One fixed time offset per region.

## Heroes

{{ chart("stomped_heroes", "Heroes most often on the losing side of a one-sided ranked game") }}
