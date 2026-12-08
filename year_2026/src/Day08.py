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

def parseParams(lines):
    params = dict(line.split(": ", 1) for line in lines if line)
    return params["Seed"], int(params["Password start"]), int(params["Password length"])

def password(seed, start, length):
    # Step n appends s[n-1 : 2n-1] reversed; grow until the 1-indexed range fits.
    s = list(seed)
    n = 1
    while len(s) < start - 1 + length:
        s.extend(reversed(s[n - 1:2 * n - 1]))
        n += 1
    return "".join(s[start - 1:start - 1 + length])

def part1():
    assert password("abcde", 60, 8) == "dceacbed"
    print(password(*parseParams(parseInput())))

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
