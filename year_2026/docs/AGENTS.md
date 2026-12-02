# Advent of Code 2026 — agent notes

How this year's folder is set up and how to work in it. AoC 2026 has **12 days** (Dec 1–12).

## Layout

```
year_2026/
  input/          puzzle inputs, dayDD.txt (gitignored — never commit inputs)
  src/
    DayXX.py      Python template; copy to DayDD.py to start a day
    Day01.sh      Day 1, solved in bash
  docs/           this file
scripts/          (repo root)
  aoc-fetch.sh            downloads inputs
  com.aoc.fetch.plist     launchd job that runs aoc-fetch.sh daily in December
```

Earlier years live in `year_2020` … `year_2025` (2025 uses the same `src/` + `input/` layout).

## Languages

Use whatever fits the day. Every solution reads its input from `../input/dayDD.txt`
relative to `src/`. Name files `DayDD.<ext>` (e.g. `Day01.sh`, `Day02.py`).

- **Python:** copy `src/DayXX.py` to `src/DayDD.py`. The day number comes from the
  filename, and the template downloads the input on first run if it's missing.
  Run with `python3 year_2026/src/DayDD.py`.
- **Bash / other:** follow `Day01.sh` — fetch the input if absent, then solve.

## Inputs

`scripts/aoc-fetch.sh [year day]` saves to `year_YYYY/input/dayDD.txt`.
With no arguments it fetches today's puzzle (date reckoned in US Eastern, when
puzzles unlock); it skips files that already exist and stops after day 12
(`AOC_MAX_DAY` overrides).

Configuration (outside the repo, user-only):

| File | Purpose |
|---|---|
| `~/.config/aoc/session` | AoC `session` cookie (128 hex chars). Expires ~monthly or on logout; refresh from devtools → Network → Request Headers → `Cookie`. |
| `~/.config/aoc/user_agent` | Contact info sent as the User-Agent, as the AoC author requests. |

`AOC_SESSION` / `AOC_USER_AGENT` env vars override the files.
Never print, log, or commit the session token.

### Daily auto-fetch

`scripts/com.aoc.fetch.plist` is installed in `~/Library/LaunchAgents/` and loaded;
it runs `aoc-fetch.sh` at 00:01 local (Eastern) each day in December, catching up on
wake if the Mac was asleep. Log: `/tmp/aoc-fetch.log`.

- Check: `launchctl list | grep com.aoc.fetch`
- Uninstall: `launchctl unload ~/Library/LaunchAgents/com.aoc.fetch.plist && rm ~/Library/LaunchAgents/com.aoc.fetch.plist`

## Puzzle text

The puzzle page can be fetched with the same cookie and User-Agent
(`https://adventofcode.com/2026/day/N`). Once a part is solved the page shows
`Your puzzle answer was …`, which is useful for verifying a solution.
Be polite: don't fetch inputs before unlock, and cache rather than re-download.

## Progress

| Day | Language | Part 1 | Part 2 | Notes |
|---|---|---|---|---|
| 1 | bash | 99912526 | 544753692 | Product of the 3 most / least common IDs (`sort \| uniq -c`). No ties at the cutoffs. |
