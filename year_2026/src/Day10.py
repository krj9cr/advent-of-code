import os, subprocess, sys, time, heapq
from collections import deque
from functools import lru_cache
from math import prod

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))

def parseInput(path=None):
    if path is None:
        path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
        # Download the input on first run if the daily job hasn't already
        if not os.path.exists(path):
            subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [block.split() for block in file.read().strip().split("\n\n")]

def components(grid):
    """Yield sets of open cells, one per connected component (robots in different
    components never interact, so each can be solved on its own)."""
    seen = set()
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c != '#' and (y, x) not in seen:
                comp, q = set(), [(y, x)]
                seen.add((y, x))
                while q:
                    a, b = q.pop()
                    comp.add((a, b))
                    for dy, dx in DIRS:
                        p = (a + dy, b + dx)
                        if grid[p[0]][p[1]] != '#' and p not in seen:
                            seen.add(p)
                            q.append(p)
                yield comp

def bfs(cells, start):
    dist, q = {start: 0}, deque([start])
    while q:
        a, b = q.popleft()
        for dy, dx in DIRS:
            p = (a + dy, b + dx)
            if p in cells and p not in dist:
                dist[p] = dist[(a, b)] + 1
                q.append(p)
    return dist

def solveComponent(grid, cells):
    robots = frozenset(p for p in cells if grid[p[0]][p[1]] == '@')
    shelters = [p for p in cells if grid[p[0]][p[1]] == 'S']
    if not robots:
        return 0
    assert len(shelters) >= len(robots), "not enough shelters"
    sdist = [bfs(cells, s) for s in shelters]
    if len(robots) == 1:
        (r,) = robots
        return min(d[r] for d in sdist)

    # General case: A* over unlabeled joint robot positions (one robot moves one
    # step per instruction, no two on the same cell). Heuristic = min-cost
    # assignment of robots to distinct shelters ignoring collisions (admissible).
    S = len(shelters)

    def h(state):
        rs = sorted(state)
        @lru_cache(None)
        def dp(i, used):
            if i == len(rs):
                return 0
            return min(sdist[j][rs[i]] + dp(i + 1, used | 1 << j)
                       for j in range(S) if not used >> j & 1)
        return dp(0, 0)

    goal_set = set(shelters)
    best = {robots: 0}
    pq = [(h(robots), 0, sorted(robots), robots)]
    while pq:
        f, g, _, state = heapq.heappop(pq)
        if g > best[state]:
            continue
        if all(p in goal_set for p in state):
            return g
        for r in state:
            for dy, dx in DIRS:
                p = (r[0] + dy, r[1] + dx)
                if p in cells and p not in state:
                    ns = (state - {r}) | {p}
                    if g + 1 < best.get(ns, 1 << 60):
                        best[ns] = g + 1
                        heapq.heappush(pq, (g + 1 + h(ns), g + 1, sorted(ns), ns))
    raise ValueError("no solution")

def solveRegion(grid):
    return sum(solveComponent(grid, comp) for comp in components(grid))

def part1(path=None):
    regions = parseInput(path)
    costs = [solveRegion(g) for g in regions]
    print(costs)
    print(prod(costs))

def part2():
    pass

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    print("\nPART 1 RESULT")
    start = time.perf_counter()
    part1(path)
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)
