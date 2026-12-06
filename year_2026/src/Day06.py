import os, subprocess, time
from collections import defaultdict, deque

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [line.strip() for line in file]

def buildGraph(lines):
    adj = defaultdict(set)
    for line in lines:
        if not line:
            continue
        a, _, rest = line.partition("-")
        a = int(a)
        adj[a]
        for b in rest.split(","):
            if b:
                b = int(b)
                adj[a].add(b)
                adj[b].add(a)
    return adj

def bfs(adj, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist

def center(lines):
    adj = buildGraph(lines)
    # In an n x n grid graph (n odd), the middle light is the unique node with
    # minimum eccentricity (n - 1); every other node has a larger one.
    ecc = {u: max(bfs(adj, u).values()) for u in adj}
    best = min(ecc.values())
    mids = [u for u, e in ecc.items() if e == best]
    n = round(len(adj) ** 0.5)
    assert n * n == len(adj) and len(mids) == 1, (len(adj), mids)
    return mids[0]

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""".splitlines()

def part1():
    assert center(EXAMPLE) == 6
    print(center(parseInput()))

def embed(adj):
    # Lay the grid graph out on integer coordinates. In an n x n grid, a corner c
    # at (0,0) and an adjacent corner c2 at (n-1,0) give, for any node (x,y):
    #   d(c) = x + y,  d(c2) = (n-1-x) + y
    n = round(len(adj) ** 0.5)
    assert n * n == len(adj)
    corners = [u for u in adj if len(adj[u]) == 2]
    assert len(corners) == 4, corners
    c = corners[0]
    d1 = bfs(adj, c)
    c2 = next(u for u in corners if d1[u] == n - 1)
    d2 = bfs(adj, c2)
    pos = {}
    for u in adj:
        x2, y2 = d1[u] - d2[u] + n - 1, d1[u] + d2[u] - (n - 1)
        assert x2 % 2 == 0 and y2 % 2 == 0
        pos[u] = (x2 // 2, y2 // 2)
    # sanity: every edge has unit length
    for u in adj:
        for v in adj[u]:
            assert abs(pos[u][0] - pos[v][0]) + abs(pos[u][1] - pos[v][1]) == 1
    return pos

# The 8 symmetries of the square as (a, b, c, d): (x, y) -> (a x + b y, c x + d y)
SYMS = [(1,0,0,1), (0,-1,1,0), (-1,0,0,-1), (0,1,-1,0),
        (1,0,0,-1), (-1,0,0,1), (0,1,1,0), (0,-1,-1,0)]

def locate(lines, anchors, target):
    pos = embed(buildGraph(lines))
    found = []
    for a, b, c, d in SYMS:
        f = lambda p: (a * p[0] + b * p[1], c * p[0] + d * p[1])
        (k0, (X0, Y0)) = next(iter(anchors.items()))
        fx, fy = f(pos[k0])
        tx, ty = X0 - fx, Y0 - fy
        if all((f(pos[k])[0] + tx, f(pos[k])[1] + ty) == xy for k, xy in anchors.items()):
            found.append((f(pos[target])[0] + tx, f(pos[target])[1] + ty))
    assert len(found) == 1, found
    return found[0]

def part2():
    assert locate(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == (12, 22)
    x, y = locate(parseInput(), {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"{x},{y}")

if __name__ == "__main__":
    print("\nPART 1 RESULT")
    start = time.perf_counter()
    part1()
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)

    print("\nPART 2 RESULT")
    start = time.perf_counter()
    part2()
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)
