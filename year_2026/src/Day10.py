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

def broadcastRegion(grid):
    """Part 2: every instruction moves all robots (blocked ones stay put).

    Robots must be in separate components here (true for the input: each component
    has exactly 1 robot and 1 shelter), so they never collide and each component is
    a small deterministic automaton. BFS over the joint state, packed into one int
    (mixed radix). Components with identical shape + robot + shelter layout behave
    identically, so duplicates are dropped."""
    autos = set()
    for cells in components(grid):
        robots = [p for p in cells if grid[p[0]][p[1]] == '@']
        if not robots:
            continue
        assert len(robots) == 1, "broadcast solver assumes one robot per component"
        oy = min(y for y, _ in cells); ox = min(x for _, x in cells)
        key = (frozenset((y - oy, x - ox, grid[y][x]) for y, x in cells))
        autos.add(key)
    tables = []  # per component: (n, move[d] list, shelter mask, start)
    for key in autos:
        cells = sorted((y, x) for y, x, _ in key)
        idx = {p: i for i, p in enumerate(cells)}
        kind = {(y, x): c for y, x, c in key}
        move = [[idx.get((y + dy, x + dx), idx[(y, x)]) for (y, x) in cells] for dy, dx in DIRS]
        shel = {idx[p] for p in cells if kind[p] == 'S'}
        start = next(idx[p] for p in cells if kind[p] == '@')
        tables.append((len(cells), move, shel, start))
    k = len(tables)
    # Per-component distance to its shelter set (each instruction moves a robot at
    # most one step), so max over components is an admissible A* heuristic.
    dists = []
    for n, move, shel, _ in tables:
        d = [None] * n
        q = deque(shel)
        for s in shel:
            d[s] = 0
        while q:
            u = q.popleft()
            for v in {move[j][u] for j in range(4)}:  # grid graph is undirected
                if d[v] is None:
                    d[v] = d[u] + 1
                    q.append(v)
        dists.append(d)
    def h(st):
        return max(dists[i][st[i]] for i in range(k))
    start = tuple(t[3] for t in tables)
    moves = [[t[1][d] for t in tables] for d in range(4)]
    best = {start: 0}
    pq = [(h(start), 0, start)]
    while pq:
        f, g, st = heapq.heappop(pq)
        if f == g:  # h == 0 <=> every robot is on a shelter
            return g
        if g > best[st]:
            continue
        for md in moves:
            ns = tuple(md[i][st[i]] for i in range(k))
            if g + 1 < best.get(ns, 1 << 60):
                best[ns] = g + 1
                heapq.heappush(pq, (g + 1 + h(ns), g + 1, ns))
    raise ValueError("no solution")

def part2(path=None):
    regions = parseInput(path)
    costs = [broadcastRegion(g) for g in regions]
    print(costs)
    print(prod(costs))

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    print("\nPART 1 RESULT")
    start = time.perf_counter()
    part1(path)
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)

    print("\nPART 2 RESULT")
    start = time.perf_counter()
    part2(path)
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)
