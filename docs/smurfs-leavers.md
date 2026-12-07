# Smurfs and leavers

<div class="answer" markdown>
**Are smurfs and leavers ruining games?** Smurfs exist but are a small share of new ranked accounts. Leavers are
common, especially in Standard, and a team that loses a player rarely wins, though many players leave only once
the game is already lost.
</div>

## Counting smurfs

A smurf is an experienced player on a fresh account. The data cannot identify one directly, but it can count
accounts that start out far better than their starting rank suggests.

Take ranked accounts that were first placed in the lower ranks and played at least 20 ranked games:
{{ f.smurf_pool | num }} accounts. Of those, {{ f.smurf_found | num }} won 14 or more of their first 20. If every
one of those games were a coin flip, about {{ f.smurf_luck | num }} would have done so by luck.

The difference, about {{ f.smurf_excess | num }} accounts, is a rough estimate of how many were playing well below
their real level. That is {{ f.smurf_excess_share | pct }} of low-starting accounts. Some of them are quick
learners or returning players rather than deliberate smurfs.

## Does a hot start last?

{{ chart("hot_start", "A hot start carries over only a little", "Ranked accounts: wins in the first 10 games against win rate in the next 10") }}

Accounts that won seven or more of their first ten ranked games won {{ f.hot_next10 | pct }} of the following ten.
The system catches up fast: by the second ten games most of the advantage has been matched away.

??? note "How this was measured"
    "Lower ranks" means the first visible rank on the account was in the bottom four tiers. The luck figure is the
    chance of 14 or more heads in 20 fair coin flips (5.8%) times the number of accounts. Ranked games before an
    account's first visible rank are included in its first 20.

## Leavers

A leaver appears in {{ f.r_leaver | pct }} of Ranked games ({{ f.r_leaver | one_in }}) and {{ f.s_leaver | pct }}
of Standard games ({{ f.s_leaver | one_in }}).

{{ chart("leavers", "Win rate of the team that loses a player", "Games where exactly one team had a leaver, by when the first player left") }}

In Ranked, the team that goes a player down wins {{ f.r_short_wr | pct }} of the time. If the player leaves in the
first ten minutes it is {{ f.r_short_early | pct0 }}; after minute 30 it is {{ f.r_short_late | pct0 }}.

## Cause or symptom?

Those numbers overstate how much damage a leaver does, because a lot of leaving happens when the game is already
gone. In Ranked, {{ f.r_leave_at_end | pct0 }} of first leavers quit within two minutes of the end of the game,
and half quit within {{ f.r_leave_median | round(1) }} minutes of it. Someone who leaves as the enemy walks into
the base did not cause the loss. Early leavers are the ones who decide games.
