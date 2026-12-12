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

> **Status:** both launchd jobs (fetch and solve) were unloaded and removed from
> `~/Library/LaunchAgents/` on 2026-12-12, after day 12. The plists stay in
> `scripts/`. To reinstall for next year:
>
> ```
> cp scripts/com.aoc.{fetch,solve}.plist ~/Library/LaunchAgents/
> launchctl load ~/Library/LaunchAgents/com.aoc.{fetch,solve}.plist
> ```
>
> First refresh `~/.config/aoc/session`, and check the number of days: the plists
> list Dec 1–12 only, and `aoc-fetch.sh` stops after `AOC_MAX_DAY` (default 12).

### Daily auto-fetch

`scripts/com.aoc.fetch.plist`, when installed in `~/Library/LaunchAgents/` and loaded,
runs `aoc-fetch.sh` at 00:01 local (Eastern) each day in December, catching up on
wake if the Mac was asleep. Log: `/tmp/aoc-fetch.log`.

- Check: `launchctl list | grep com.aoc.fetch`
- Uninstall: `launchctl unload ~/Library/LaunchAgents/com.aoc.fetch.plist && rm ~/Library/LaunchAgents/com.aoc.fetch.plist`

### Nightly auto-solve

`scripts/aoc-solve.sh [year day]` has Claude Code attempt a day unattended. The
launchd job `scripts/com.aoc.solve.plist` runs it at 00:02 each day in December.
Log: `/tmp/aoc-solve.log`.

1. Fetches the input and the puzzle text (`input/dayDD.puzzle.md`, gitignored).
2. Creates a git worktree at `~/.cache/aoc-worktrees/YYYY-dayDD` on branch
   `aoc/YYYY-dayDD` (from `origin/main`). The main checkout is never touched.
3. Runs `claude -p` there to write `src/DayDD.<ext>`, update the Progress table,
   and write `input/dayDD.notes.md` (answers, example check, approach, doubts).
   Claude can't use git or the network, and never submits answers.
4. The script commits with the notes as the commit message, pushes the branch, and
   sends a macOS notification. Open a PR at
   `https://github.com/krj9cr/advent-of-code/compare/main...aoc/YYYY-dayDD?expand=1`
   (the URL is also in the log; `gh` isn't installed).

Part 2 only appears after part 1 is submitted on the site, so after submitting
part 1, rerun `scripts/aoc-solve.sh` to add a part 2 commit to the same branch.
`AOC_NO_PUSH=1` commits without pushing, for testing.
After merging, clean up with `git worktree remove ~/.cache/aoc-worktrees/YYYY-dayDD`.

### Checking last night's runs

Jobs run at 00:01/00:02 if the Mac is awake; if it was asleep they run on wake,
and if it was off they're skipped. To see what happened:

- `/tmp/aoc-fetch.log`, `/tmp/aoc-solve.log`: each run starts with `=== <date>`.
- `launchctl list | grep com.aoc`: second column is the last exit status (0 = ok).
- `git ls-remote --heads origin 'aoc/*'`: branches pushed by the solve job.
- `year_2026/input/dayDD.notes.md`: Claude's answers and notes for the day.
- If a run was missed, run `scripts/aoc-solve.sh` by hand.

## Puzzle text

The puzzle page can be fetched with the same cookie and User-Agent
(`https://adventofcode.com/2026/day/N`). Once a part is solved the page shows
`Your puzzle answer was …`, which is useful for verifying a solution.
Be polite: don't fetch inputs before unlock, and cache rather than re-download.

## Progress

| Day | Language | Part 1 | Part 2 | Notes |
|---|---|---|---|---|
| 1 | bash | 99912526 | 544753692 | Product of the 3 most / least common IDs (`sort \| uniq -c`). No ties at the cutoffs. |
| 2 | python | 3415 | 5467 | P1: distance to next waypoint of color c = `(c - pos - 1) % 6 + 1`. P2: greedy, always take the remaining color that moves farthest (same color first, then pos-1, …). |
| 3 | python | 270 | 821 | Count axis-aligned squares with `#` corners. Rows as bitmasks: for each row pair at distance d, `popcount(common & (common >> d))` where `common = row_i & row_j`. P2: any rotation — for each side vector (a≥1, b≥0) and row y, AND the four shifted row bitmasks for corners p, p+(a,b), p+(a−b,a+b), p+(−b,a). |
| 4 | python | 8073 | 1861 | Smallest period p where known colors in each residue class mod p agree (`?` = wildcard). P2: same on all lines joined, scanning only known positions with early exit on conflict. |
| 5 | python | 20946 | 38466243 | P1: BFS over display values for 3 presses (set of reachable values per step), sum all distinct values. P2: unbounded BFS, dropping any result > 9999 (that press is a no-op, so the state is already seen). |
| 6 | python | 1480 | 38,37 | Grid-graph center = unique node with minimum BFS eccentricity (n−1 for odd n×n). Input is 41×41. P2: coords from BFS distances to two adjacent corners (x=(d1−d2+n−1)/2, y=(d1+d2−n+1)/2), then try the 8 square symmetries + translation to match IDs 1–3. |
| 7 | python | 15589,12211 | 15026,12341 | Resolve SHOVEL's position by memoized iterative DFS over the location rules (at / offset / midpoint), using `Fraction` so midpoints stay exact. P2: location `X` isn't reachable forward (names have duplicate defs, refs are undefined); treat every line as a linear equation and do sparse Gauss-Jordan over Fractions — 788 eqs, 891 names, 597 determined, no conflicts. |
| 8 | python | kpsjpdjmkpdqvmkp | vmmjdpsjqvpkmjds | Direct simulation: step n appends `s[n-1:2n-1]` reversed until the string covers the (1-indexed) password range. P2 (start +1e14): trace each char back — position p≥k lies in step n's block (n from isqrt of triangular numbers), offset j maps to source `2n-2-j`; repeat until inside the seed. |
| 9 | python | 7942478303 | 8743376654 | Pipe-shape deduction: each non-`#` cell has a domain of the 6 shapes; arc-consistency worklist keeps shapes whose connection in each direction is possible for the neighbour (wall/edge = no connection). Score fixed cells with cost × (1 + row + 1000·col). P2: Hamiltonian cycle over all open cells. Edge on/off model, degree-2 per cell, plus no-premature-cycle (track path endpoints; forbid the edge joining a path's two ends). Propagation alone solves the input with 0 guesses (backtracking is a fallback). |
| 10 | python | 45164500992 | 946033200 | Each region splits into connected components with exactly 1 robot + 1 shelter, so cost = BFS distance; sum per region, multiply regions. General fallback: A* over unlabeled joint positions with min-cost-assignment heuristic. P2 (broadcast): robots never collide (separate components), so each component is a deterministic automaton; A* over the joint state with h = max per-robot distance to shelter, identical components deduped. ~1.8 s. |
| 11 | python | 72868401 | 164736385483806 | Direct simulation of the accumulator program (add / reflect `X - acc`, optional `if acc < Y` / `> Y`) starting at 2026; Python ints so the ~1e13 values are exact. P2: count inputs mapping to 2026. Backward point-set blows up; instead push a coverage step function forward (`cov(v)` = #inputs currently at v, start 1 on all of ℤ). Each instruction splits segments at Y and shifts/reflects the active part; re-merge via sweep. ~15 ms. |
| 12 | python | 1085297495212580 | — | Fractal maze: every mundane room has one doorway at the centre of each wall, so a room is a 4-port tile (BFS for its port distances) and facing doorways always line up at every scale. Compose levels: a level-k block of type X = 19×19 grid of level-(k-1) blocks per X's name grid; Dijkstra gives exact port-to-port distances for the level-k boundary. Pruning ports that reach no other port of the same block collapses each block to ≤4 live ports, so 9 levels (19^10 cells) run in 0.7 s. |
