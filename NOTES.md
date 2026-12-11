# Build notes

- Read the kit RULES and competition.yaml: pumpfun-replay template, 10 SOL paper capital, caps of 5 open positions / 16 orders per batch / buy size at most 1% of real quote reserves, guardrails of 20+ distinct coins with a 0.01 SOL round trip and max drawdown 50%. Paper only, no wallet or real funds needed, so the entry is buildable.
- Copied the kit's sanctioned Python shim to vendor/makefun_bot.py (the kit says vendor/ keeps it out of authorship counts); the strategy in main.py is original.
- Strategy: buy young coins (age <= 9000 slots) with at least 3 trades, real quote reserves >= 1.2 SOL (so the 1% cap allows a >= 0.012 SOL buy, above the round-trip floor), and price at least 5% above first observed (momentum). Stake is min(cap, 0.05 SOL). Never rebuy a mint.
- Exits: sell the whole position at +25% value vs cost, -18% stop loss, or after 1500 slots held, so position slots cycle fast enough for 20+ round trips in 6 hours. Wide sell slippage (3000 bps) so exits fill; buy slippage 1500 bps.
- Deterministic: no clock, randomness, or environment reads; dicts iterated in insertion order only.
- Gemini CLI recorded session wrote main.py, ran synthetic buy and take-profit-sell validations through the vendor BotState, then self-critiqued and added the pending-order safeguard (no second sell / no buy while an order for the mint is in flight), then re-validated. The session hit per-minute rate limits twice and was resumed.
- Verified locally with py_compile; full dev grading needs the kit's grade-local (docker driver), not run here.
