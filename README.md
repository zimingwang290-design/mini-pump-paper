# Pump Paper Sprint Bot

[![make.fun - u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/zimingwang290-design/mini-pump-paper/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/zimingwang290-design/mini-pump-paper/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/leaderboard)

A deterministic paper-trading bot for the pump.fun 6-hour replay: momentum entries on young coins with real liquidity, disciplined exits (take profit, stop loss, timeout), and fast slot cycling so many round trips complete inside the window. Paper money only; no real funds are traded.

## Run

The grader runs it as `python3 -P -s main.py`, speaking agent-fun/replay/v2 on stdin/stdout (hello, one batch per slot, done; one reply of orders per batch). `vendor/makefun_bot.py` is the kit's Python shim that owns the wire; `main.py` holds the strategy.
