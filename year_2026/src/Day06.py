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

def part2():
    lines = parseInput()
    print(lines)

if __name__ == "__main__":
    print("\nPART 1 RESULT")
    start = time.perf_counter()
    part1()
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)

    # print("\nPART 2 RESULT")
    # start = time.perf_counter()
    # part2()
    # end = time.perf_counter()
    # print("Time (ms):", (end - start) * 1000)
