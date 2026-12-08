import os, subprocess, time
from math import isqrt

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

def charAt(seed, p):
    # 0-indexed p. Before step n the length is k + (n-1)n/2; step n appends
    # s[n-1:2n-1] reversed, so offset j in that block came from s[2n-2-j].
    k = len(seed)
    while p >= k:
        m = p - k
        n = (isqrt(8 * m + 1) + 1) // 2  # largest n with (n-1)n/2 <= m
        while (n - 1) * n // 2 > m:
            n -= 1
        while n * (n + 1) // 2 <= m:
            n += 1
        j = m - (n - 1) * n // 2
        p = 2 * n - 2 - j
    return seed[p]

def passwordFast(seed, start, length):
    return "".join(charAt(seed, start - 1 + i) for i in range(length))

def part1():
    assert password("abcde", 60, 8) == "dceacbed"
    print(password(*parseParams(parseInput())))

def part2():
    assert passwordFast("abcde", 60, 8) == "dceacbed"
    assert passwordFast("abcde", 100000000000060, 8) == "edebcaac"
    seed, start, length = parseParams(parseInput())
    assert passwordFast(seed, start, length) == password(seed, start, length)
    print(passwordFast(seed, start + 100000000000000, length))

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
