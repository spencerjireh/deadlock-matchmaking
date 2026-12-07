# Methods

## Data

[Deadlock API](https://deadlock-api.com/) match archive. Ranked and Standard matches from July 30 to
{{ f.last_day | day_long }}: {{ f.matches | num }} matches, {{ f.players | num }} accounts. Full 6v6 lobbies only.

## Definitions

| Term | Meaning |
|------|---------|
| Standard | The unranked queue |
| Sub-rank | Smallest ladder step; six per tier |
| Rank gap | Difference between the teams' average sub-rank |
| Own record | A player's win rate in that mode |
| One-sided | 20%+ ahead on souls at minute 20, and wins |
| Brand-new | First ten games ever |
| Low-starting | First visible rank in the bottom four tiers |

## Luck

- **Coin replay:** each player's games as coin flips at their own win rate.
- **Shuffle:** each player's real results in random order.

## Gaps

- No party data.
- Team rank is rebuilt from player ranks; lobbies need 10+ visible ranks.
- Standard has no rank, so its lobby shifts are likely understated.
- Souls are sampled at fixed times.
- The newest days are incomplete.
- Outcomes, not matchmaker code.

## Credits

[Code](https://github.com/spencerjireh/deadlock-matchmaking). Inspired by SWOT's
["I Analyzed 15,818,220 Deadlock Games to See If It's Rigged"](https://www.youtube.com/watch?v=aqL9HCxknVw).
Hero and rank artwork belongs to Valve.
