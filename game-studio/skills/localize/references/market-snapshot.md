# Steam language snapshot, 2026-11-16

`/localize plan` uses this table only when `scripts/fetch_market.py` exits 2 or has no
network. When you use it, give its date in the report. When the snapshot is more than six
months old, say that the ranking may have moved.

| Language | Survey share, Oct 2026 | Top 100 that ship it | Indie 100 that ship it |
| --- | --- | --- | --- |
| English | 39.04% | 100 | 99 |
| Simplified Chinese | 21.98% | 71 | 91 |
| Russian | 10.14% | 77 | 84 |
| Spanish - Spain | 4.83% | 83 | 82 |
| Portuguese - Brazil | 4.46% | 67 | 83 |
| German | 2.89% | 88 | 88 |
| Japanese | 2.47% | 71 | 84 |
| French | 2.41% | 88 | 89 |
| Polish | 1.73% | 67 | 68 |
| Korean | 1.36% | 67 | 83 |
| Turkish | 1.35% | 36 | 47 |
| Traditional Chinese | 1.30% | 58 | 64 |
| Spanish - Latin America | 0.89% | 30 | 31 |
| Thai | 0.83% | 15 | 19 |
| Ukrainian | 0.73% | 19 | 30 |
| Italian | 0.64% | 80 | 75 |
| Czech | 0.58% | 32 | 31 |

## What each column measures

- **Survey share:** the Steam client language in Valve's opt-in Hardware & Software
  Survey for one month. It is not revenue. Simplified Chinese moves most from month to
  month: 31.39% in September 2026 and 21.98% in October (both on Valve's page). A
  secondary source gives 54.6% in February 2026, the Chinese New Year month.
- **Top 100:** SteamSpy `top100in2weeks` (players in the last two weeks), heavy with AAA
  and free-to-play games. It shows what large studios ship, not what to target.
- **Indie 100:** the 100 rows with the most concurrent players among the 1527 rows that
  SteamSpy's `tag=Indie` request returned. SteamSpy tags some large games as indie
  (PUBG, Palworld); 25 games are in both lists.
- Neither game count proves that localization made a game sell.
- No source found gives Steam revenue by language.

## Sources

- Valve, Steam Hardware & Software Survey:
  https://store.steampowered.com/hwsurvey/Steam-Hardware-Software-Survey-Welcome-to-Steam
- SteamSpy API: https://steamspy.com/api.php?request=top100in2weeks and
  https://steamspy.com/api.php?request=tag&tag=Indie
- Steam store appdetails (`supported_languages`):
  https://store.steampowered.com/api/appdetails
- February 2026 share (secondary): https://www.quantumrun.com/consulting/steam-language-statistics/
