import os, re, subprocess, time, heapq
from collections import deque

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

N, S, W, E = 0, 1, 2, 3          # side ids; ports are (side, index along that side)
ROOT = "T"                       # the workshop is one recursive deployment of room T
EXPANSIONS = 8                   # -> the final map is a level-(EXPANSIONS+1) block


def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return parseRooms(file.read())


def parseRooms(text):
    """name -> (recursive name grid, mundane wall grid), both n x n."""
    rooms = {}
    chunks = re.split(r'Room "(.)":', text)
    for i in range(1, len(chunks), 2):
        lines = [l for l in chunks[i + 1].split("\n") if l.strip()]
        n = len(lines) // 2
        rooms[chunks[i]] = (lines[:n], lines[n:])
    return rooms


def level0(rooms):
    """Mundane rooms: the four doorways sit in the middle of each wall, so a room is a
    4-port tile. Port-to-port distances come from a BFS inside the room."""
    size = len(next(iter(rooms.values()))[0])
    c = size // 2
    doors = [(0, c), (size - 1, c), (c, 0), (c, size - 1)]
    blocks = {}
    for name, (_, maze) in rooms.items():
        mat = [[None] * 4 for _ in range(4)]
        for i, src in enumerate(doors):
            dist = {src: 0}
            q = deque([src])
            while q:
                r, cc = q.popleft()
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, cc + dc
                    if 0 <= nr < size and 0 <= nc < size and maze[nr][nc] == '.' and (nr, nc) not in dist:
                        dist[(nr, nc)] = dist[(r, cc)] + 1
                        q.append((nr, nc))
            for j, d in enumerate(doors):
                mat[i][j] = dist.get(d)
        blocks[name] = prune([(N, 0), (S, 0), (W, 0), (E, 0)], mat)
    return blocks


def prune(ports, mat):
    """Drop ports that reach no other port of this block: entering and leaving a block
    through the same doorway is never useful, so they can't appear on a shortest path."""
    keep = [i for i in range(len(ports)) if any(mat[i][j] is not None for j in range(len(ports)) if j != i)]
    return [ports[i] for i in keep], [[mat[i][j] for j in keep] for i in keep]


def compose(rooms, blocks, p, size):
    """One recursive expansion: a level-k block of type X is the size x size grid of
    level-(k-1) blocks named by X's recursive diagram. p = ports per side one level down.
    Returns the level-k blocks (boundary ports + exact in-block port distances)."""
    out = {}
    for name, (names, _) in rooms.items():
        base, lut, adj = {}, {}, []
        for r in range(size):
            for c in range(size):
                ports, mat = blocks[names[r][c]]
                b = len(adj)
                base[(r, c)] = b
                adj.extend([] for _ in ports)
                for i, pr in enumerate(ports):
                    lut[(r, c, pr)] = b + i
                for i in range(len(ports)):
                    for j in range(len(ports)):
                        if i != j and mat[i][j] is not None:
                            adj[b + i].append((b + j, mat[i][j]))
        # Doorways of neighbouring children line up (both in the middle of the shared
        # wall at every scale), so facing ports with the same index are one step apart.
        for r in range(size):
            for c in range(size):
                ports, _ = blocks[names[r][c]]
                b = base[(r, c)]
                for i, (side, k) in enumerate(ports):
                    if side == E and c + 1 < size:
                        other = lut.get((r, c + 1, (W, k)))
                    elif side == S and r + 1 < size:
                        other = lut.get((r + 1, c, (N, k)))
                    else:
                        continue
                    if other is not None:
                        adj[b + i].append((other, 1))
                        adj[other].append((b + i, 1))
        # Boundary ports of the composed block
        pports, pnodes = [], []
        for r in range(size):
            for c in range(size):
                if not (r == 0 or r == size - 1 or c == 0 or c == size - 1):
                    continue
                ports, _ = blocks[names[r][c]]
                b = base[(r, c)]
                for i, (side, k) in enumerate(ports):
                    if (side == N and r == 0) or (side == S and r == size - 1):
                        pports.append((side, c * p + k))
                    elif (side == W and c == 0) or (side == E and c == size - 1):
                        pports.append((side, r * p + k))
                    else:
                        continue
                    pnodes.append(b + i)
        mat = [[None] * len(pnodes) for _ in range(len(pnodes))]
        for si, src in enumerate(pnodes):
            dist = {src: 0}
            pq = [(0, src)]
            while pq:
                d, u = heapq.heappop(pq)
                if dist[u] < d:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist.get(v, 1 << 62):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            for ti, t in enumerate(pnodes):
                if t in dist:
                    mat[si][ti] = dist[t]
        out[name] = prune(pports, mat)
    return out


def crossing(blocks, root):
    """Fewest steps from any doorway on the block's left wall to any on its right wall."""
    ports, mat = blocks[root]
    left = [i for i, (side, _) in enumerate(ports) if side == W]
    right = [i for i, (side, _) in enumerate(ports) if side == E]
    cand = [mat[i][j] for i in left for j in right if mat[i][j] is not None]
    return min(cand) if cand else None


def solve(rooms, expansions=EXPANSIONS, root=ROOT):
    size = len(next(iter(rooms.values()))[0])
    blocks, p = level0(rooms), 1
    for _ in range(expansions + 1):
        blocks = compose(rooms, blocks, p, size)
        p *= size
    return crossing(blocks, root)


EXAMPLE = '''
Room "T":
92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":
t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":
92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":
92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
'''


def selfTest():
    rooms = parseRooms(EXAMPLE)
    for expansions, want in ((0, 40), (1, 222), (2, 1168), (8, 19472200)):
        got = solve(rooms, expansions)
        print(f"  example, {expansions} expansions: {got} (want {want})", "OK" if got == want else "FAIL")


def part1():
    print(solve(parseInput()))


if __name__ == "__main__":
    print("\nSELF TEST (worked example)")
    selfTest()

    print("\nPART 1 RESULT")
    start = time.perf_counter()
    part1()
    end = time.perf_counter()
    print("Time (ms):", (end - start) * 1000)
