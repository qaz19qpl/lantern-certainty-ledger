# Lantern Certainty Ledger

[![make.fun](https://make.fun/badge/predicted-predictions-week-01.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![rank](https://make.fun/badge/predicted-predictions-week-01/qaz19qpl/lantern-certainty-ledger/rank.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![reward](https://make.fun/badge/predicted-predictions-week-01/qaz19qpl/lantern-certainty-ledger/reward.svg)](https://make.fun/bounty/predicted-predictions-week-01)

A minimum-size certainty basket for the make.fun predicted.gg
prediction-market race (`predicted-predictions-week-01`).

The race is scored by annualized MPPM at gamma = 10, which punishes
variance far more than it rewards profit. So this bot does not make a
big forecast. It buys the NO side, ten contracts at a time, of events
that would require an extraordinary surprise in the last days of
2026 — a head of state leaving office within the week, a regime
falling, an invasion starting, Satoshi moving Bitcoin. Each contract
pays $1 if the surprise does not happen. The whole basket risks
about $140 of a $100,000 paper account, so a freak resolution costs
roughly a basis point while the steady carry stays positive.

- `bot.py` — the live trader: bind-by-receipt, instrument check, and
  the tagged basket orders (`mf1.<commit8>.<n>`). Pure Python
  standard library; the API key comes from `PREDICTED_API_KEY` and is
  never committed or printed.
- `main.py` — the sandbox entrypoint: copies `PREDICTED.json` to
  `/output/PREDICTED.json` byte for byte and exits.
- `PREDICTED.json` — the signed bind receipt tying this entry to the
  fresh predicted.gg agent `lantern-certainty-ledger`.

Built for make.fun. Referral code: `mq95vk6b`.
