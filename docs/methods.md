# Methods

[Deadlock API](https://deadlock-api.com/) archive. Ranked and Standard 6v6 matches, July 30 to
{{ f.last_day | day_long }}: {{ f.matches | num }} matches, {{ f.players | num }} accounts.

## Definitions

| Term | Meaning |
|------|---------|
| Standard | The unranked queue |
| Sub-rank | Smallest ladder step; six per tier |
| Rank gap | Difference between the teams' average sub-rank |
| Own record | A player's win rate in that mode |
| Luck | Each player's games replayed as coin flips at their own win rate |
| Shuffled | Each player's real results in random order |
| One-sided | 20%+ ahead on souls at minute 20, and wins |
| New player | First ten games ever |
| Low-ranked account | First visible rank in the bottom four tiers |

## Limits

- No party data.
- Team rank is rebuilt from player ranks.
- Standard has no rank, so its lobby shifts are likely understated.
- The newest days are incomplete.
- Outcomes, not matchmaker code.

## Credits

[Code](https://github.com/spencerjireh/deadlock-matchmaking). Inspired by SWOT's
["I Analyzed 15,818,220 Deadlock Games to See If It's Rigged"](https://www.youtube.com/watch?v=aqL9HCxknVw).
Artwork belongs to Valve.
