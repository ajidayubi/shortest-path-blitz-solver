# shortest-path-blitz-solver

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ajidayubi/shortest-path-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/ajidayubi/shortest-path-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Exact single-source shortest path solver in pure Python 3.13 (standard library only). It reads each case from `/input/<id>.in` and writes answers to `/output/<id>.out`, with a stdin/stdout fallback for local runs. Input: `N M Q`, then M directed edges `u v w` with `0 <= w <= 10^12`, then Q queries `s t`; output is the exact least total weight per query, or `-1` when unreachable, with exact integer arithmetic throughout. Method: C-scanner integer parsing for large inputs, edges packed into single ints, queries grouped by source, one Dijkstra per distinct source with packed heap keys and early stop once every owed target is settled, a circular Dial bucket queue when every weight is tiny, and distance arrays either fresh per source or reset through a touched list.

## Run it

```sh
python3 main.py < input.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=cbk8hpf3&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
