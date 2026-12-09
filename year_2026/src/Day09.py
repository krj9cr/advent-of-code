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

class Contradiction(Exception):
    pass

def solve_loop(grid):
    """Fill every '.' so all non-'#' cells form one closed loop (Hamiltonian cycle).

    Edge model: each edge between adjacent open cells is unknown/-1, off/0, on/1.
    Propagation: every cell has exactly two on edges; partial paths are tracked by
    their endpoints (end[x] = other end of x's path) and an edge joining the two
    ends of one path is forbidden unless it closes the full loop. When stuck,
    branch on an edge of the most constrained path endpoint.
    """
    h, w = len(grid), len(grid[0])
    open_ = [grid[r][c] != '#' for r in range(h) for c in range(w)]
    ncells = sum(open_)
    edges = []                    # edge id -> (a, b)
    cell_edges = [[] for _ in range(h * w)]   # cell -> [(edge id, dir from cell)]
    edge_at = {}
    for r in range(h):
        for c in range(w):
            a = r * w + c
            if not open_[a]:
                continue
            for d, (dr, dc) in ((1, (0, 1)), (2, (1, 0))):
                rr, cc = r + dr, c + dc
                if rr < h and cc < w and open_[rr * w + cc]:
                    b = rr * w + cc
                    e = len(edges)
                    edges.append((a, b))
                    cell_edges[a].append((e, d))
                    cell_edges[b].append((e, (d + 2) % 4))
                    edge_at[(a, b)] = edge_at[(b, a)] = e

    def new_state():
        return {'val': [-1] * len(edges), 'deg': [0] * (h * w),
                'end': list(range(h * w)), 'on': 0}

    def set_edge(st, e, v, queue):
        val = st['val']
        if val[e] == v:
            return
        if val[e] != -1:
            raise Contradiction
        val[e] = v
        a, b = edges[e]
        queue.append(a)
        queue.append(b)
        if v == 0:
            return
        deg, end = st['deg'], st['end']
        if deg[a] >= 2 or deg[b] >= 2:
            raise Contradiction
        ea, eb = end[a], end[b]
        st['on'] += 1
        deg[a] += 1
        deg[b] += 1
        if ea == b:                       # closes a cycle
            if st['on'] != ncells:
                raise Contradiction
            return
        end[ea], end[eb] = eb, ea
        # joining the two new path ends would close a premature cycle
        if st['on'] < ncells - 1:
            f = edge_at.get((ea, eb))
            if f is not None and val[f] == -1:
                set_edge(st, f, 0, queue)

    def propagate(st, queue):
        val, deg = st['val'], st['deg']
        while queue:
            x = queue.pop()
            unk = [e for e, _ in cell_edges[x] if val[e] == -1]
            if not unk:
                if deg[x] != 2:
                    raise Contradiction
                continue
            if deg[x] == 2:
                for e in unk:
                    set_edge(st, e, 0, queue)
            elif deg[x] + len(unk) == 2:
                for e in unk:
                    set_edge(st, e, 1, queue)
            elif deg[x] + len(unk) < 2:
                raise Contradiction

    st = new_state()
    queue = []
    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch in SHAPES:
                x = r * w + c
                conn = SHAPES[ch]
                for d in range(4):
                    if conn[d] and not any(dd == d for _, dd in cell_edges[x]):
                        raise Contradiction
                for e, d in cell_edges[x]:
                    set_edge(st, e, conn[d], queue)
    queue.extend(x for x in range(h * w) if open_[x])
    propagate(st, queue)

    def copy(st):
        return {'val': st['val'][:], 'deg': st['deg'][:], 'end': st['end'][:], 'on': st['on']}

    stats = {'guesses': 0}
    def search(st):
        if st['on'] == ncells:
            return st
        val, deg = st['val'], st['deg']
        best = None
        for x in range(h * w):
            if open_[x] and deg[x] < 2:
                unk = [e for e, _ in cell_edges[x] if val[e] == -1]
                key = (len(unk), -deg[x])
                if best is None or key < best[0]:
                    best = (key, unk)
                    if key[0] <= 2 and deg[x] == 1:
                        break
        for e in best[1]:
            stats['guesses'] += 1
            s2 = copy(st)
            try:
                set_edge(s2, e, 1, q := [])
                propagate(s2, q)
            except Contradiction:
                continue
            res = search(s2)
            if res is not None:
                return res
        return None

    res = search(st)
    if res is None:
        raise Contradiction("no loop")
    out = []
    for r in range(h):
        row = []
        for c in range(w):
            x = r * w + c
            if not open_[x]:
                row.append('#')
                continue
            conn = [0] * 4
            for e, d in cell_edges[x]:
                conn[d] = res['val'][e]
            row.append(next(s for s, v in SHAPES.items() if list(v) == conn))
        out.append(''.join(row))
    return out, stats['guesses']

def check_examples2():
    full1, _ = solve_loop(EX1)
    assert full1 == """F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ""".split(), full1
    assert score(full1) == 662985, score(full1)
    full3, _ = solve_loop(EX3)
    assert score(full3) == 2663193, (score(full3), full3)
    print("examples OK")

def part2():
    import sys
    sys.setrecursionlimit(100000)
    check_examples2()
    lines = [l for l in parseInput() if l]
    full, guesses = solve_loop(lines)
    print("guesses:", guesses)
    print(score(full))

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
