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

def minPeriod(code):
    # Smallest p such that all known colors in each residue class mod p agree
    for p in range(1, len(code) + 1):
        if all(len({c for c in code[i::p] if c != "?"}) <= 1 for i in range(p)):
            return p
    return max(1, len(code))

def part1():
    lines = parseInput()
    print(sum(minPeriod(line) for line in lines if line))

def minPeriodFast(code):
    # Same as minPeriod, but scans only known positions and bails on the first
    # conflict, so wrong periods are usually rejected after a few characters.
    known = [(i, c) for i, c in enumerate(code) if c != "?"]
    for p in range(1, len(code) + 1):
        slots = [None] * p
        for i, c in known:
            s = slots[i % p]
            if s is None:
                slots[i % p] = c
            elif s != c:
                break
        else:
            return p
    return max(1, len(code))

def part2():
    lines = parseInput()
    print(minPeriodFast("".join(lines)))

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
