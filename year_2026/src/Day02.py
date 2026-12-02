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

COLORS = "roygbv"

def distance(program):
    pos, total = 0, 0
    for c in program:
        target = COLORS.index(c)
        total += (target - pos - 1) % 6 + 1
        pos = target
    return total

def greedy_distance(program):
    counts = [program.count(c) for c in COLORS]
    pos, total = 0, 0
    for _ in range(len(program)):
        # Farthest first: same color (6), then pos-1 (5), pos-2 (4), ...
        target = max((t for t in range(6) if counts[t]), key=lambda t: (t - pos - 1) % 6)
        counts[target] -= 1
        total += (target - pos - 1) % 6 + 1
        pos = target
    return total

def part1():
    for prog, want in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
        assert distance(prog) == want, (prog, distance(prog), want)
    print(distance("".join(parseInput())))

def part2():
    for prog, want in [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)]:
        assert greedy_distance(prog) == want, (prog, greedy_distance(prog), want)
    print(greedy_distance("".join(parseInput())))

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
