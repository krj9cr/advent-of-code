import os, subprocess, time

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [line.strip() for line in file if line.strip()]

def countSquares(lines):
    # Each row as a bitmask; bit c set if column c has a tree.
    rows = [sum(1 << c for c, ch in enumerate(line) if ch == '#') for line in lines]
    total = 0
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            d = j - i
            common = rows[i] & rows[j]  # columns with trees in both rows
            # square of side d: corners at columns c and c+d in both rows
            total += (common & (common >> d)).bit_count()
    return total

EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

def test():
    for grid, want in EXAMPLES:
        got = countSquares(grid.split("\n"))
        assert got == want, (grid, got, want)
    print("examples ok")

def countRotatedSquares(lines):
    # Corners p, p+(a,b), p+(a-b,a+b), p+(-b,a) with (x=col, y=row).
    # Every square has exactly one side vector with a >= 1, b >= 0 when walked
    # counterclockwise-in-these-coords, so each square is counted once.
    rows = [sum(1 << c for c, ch in enumerate(line) if ch == '#') for line in lines]
    h = len(rows)
    total = 0
    for a in range(1, h):
        for b in range(0, h - a):
            span = a + b  # rows y .. y+a+b must exist
            for y in range(h - span):
                m = rows[y]                      # bit x
                m &= rows[y + b] >> a            # bit x+a
                if not m:
                    continue
                r = rows[y + span]               # bit x+a-b
                m &= (r >> (a - b)) if a >= b else (r << (b - a))
                m &= rows[y + a] << b            # bit x-b
                total += m.bit_count()
    return total

EXAMPLES2 = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("\n".join(["#######"] * 7), 196),
]

def test2():
    for grid, want in EXAMPLES2:
        got = countRotatedSquares(grid.split("\n"))
        assert got == want, (grid, got, want)
    print("examples 2 ok")

def part1():
    print(countSquares(parseInput()))

def part2():
    print(countRotatedSquares(parseInput()))

if __name__ == "__main__":
    test()
    test2()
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
