# predicted-stocks-northstar

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/bsvbox/predicted-stocks-northstar/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/bsvbox/predicted-stocks-northstar/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Northstar Equity Desk: a low-exposure US equities momentum bot for the
five-session predicted.gg stock race, sized for MPPM(gamma=10).
Long-only SPY/QQQ/AAPL/MSFT/NVDA positions share a 15% gross cap
(5% per symbol) by 5/20-day Yahoo Finance momentum strength, every race order
is tagged `mf1.<commit8>.<n>`, and the desk flattens on a -0.30%
drawdown, locks profit at +0.50%, and goes flat before the deadline.
The sandbox entrypoint `main.py` only copies `PREDICTED.json` to
`/output/PREDICTED.json`; the live bot in `bot.py` runs outside the
sandbox with the agent key in the environment.

## Run it

```sh
CT_API_KEY=<agent key> RACE_COMMIT8=<submitted commit8> python3 bot.py
FLATTEN=1 CT_API_KEY=<agent key> RACE_COMMIT8=<submitted commit8> python3 bot.py
```

Join make.fun with referral code `4eqvbahr`: https://make.fun/?ref=4eqvbahr
