import os, subprocess, time

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [line.strip() for line in file]

# shape -> (up, right, down, left) connections
SHAPES = {'|': (1, 0, 1, 0), '-': (0, 1, 0, 1), 'F': (0, 1, 1, 0),
          '7': (0, 0, 1, 1), 'L': (1, 1, 0, 0), 'J': (1, 0, 0, 1)}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left

def deduce(grid):
    """Arc-consistency propagation: neighbours must agree on whether they connect."""
    h, w = len(grid), len(grid[0])
    dom = {}
    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch == '#':
                continue
            dom[(r, c)] = set(SHAPES) if ch == '.' else {ch}

    def options(cell, d):
        """Possible connection values of `cell` in direction d (0 if wall/edge)."""
        if cell not in dom:
            return {0}
        return {SHAPES[s][d] for s in dom[cell]}

    queue = list(dom)
    inq = set(queue)
    while queue:
        cell = queue.pop()
        inq.discard(cell)
        r, c = cell
        keep = set(dom[cell])
        for d, (dr, dc) in enumerate(DIRS):
            nb = (r + dr, c + dc)
            allowed = options(nb, (d + 2) % 4)
            keep = {s for s in keep if SHAPES[s][d] in allowed}
        if keep != dom[cell]:
            assert keep, f"contradiction at {cell}"
            dom[cell] = keep
            for dr, dc in DIRS:
                nb = (r + dr, c + dc)
                if nb in dom and nb not in inq:
                    inq.add(nb)
                    queue.append(nb)
    out = [list(row) for row in grid]
    for (r, c), ds in dom.items():
        if len(ds) == 1:
            out[r][c] = next(iter(ds))
    return [''.join(row) for row in out]

def score(grid):
    return sum(COST[ch] * (1 + r + 1000 * c)
               for r, row in enumerate(grid) for c, ch in enumerate(row) if ch in COST)

EX1 = """...#..
......
F...F.
L..7..
......
...#..""".split()
EX1_OUT = """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ""".split()
EX3 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".split()
EX3_OUT = """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J""".split()

def check_examples():
    d1 = deduce(EX1)
    assert d1 == EX1_OUT, d1
    assert score(d1) == 290521, score(d1)
    assert score(["F-7", "|#|", "L-J"]) == 50104
    d3 = deduce(EX3)
    assert d3 == EX3_OUT, d3
    assert score(d3) == 1853455, score(d3)
    print("examples OK")

def part1():
    check_examples()
    lines = [l for l in parseInput() if l]
    print(score(deduce(lines)))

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
