import os, re, subprocess, time

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [line.strip() for line in file]

LINE_RE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$")

def parseProgram(lines):
    """Each instruction -> (kind, X, cond_op, Y): kind 'add' or 'sub'."""
    prog = []
    for line in lines:
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"bad line: {line!r}")
        add, sub, op, y = m.groups()
        kind, x = ("add", int(add)) if add is not None else ("sub", int(sub))
        prog.append((kind, x, op, int(y) if y is not None else None))
    return prog

def run(prog, acc):
    for kind, x, op, y in prog:
        if op == "<" and not acc < y:
            continue
        if op == ">" and not acc > y:
            continue
        acc = acc + x if kind == "add" else x - acc
    return acc

EXAMPLE = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""".splitlines()

def part1():
    assert run(parseProgram(EXAMPLE), 2026) == 3545
    prog = parseProgram(parseInput())
    print(run(prog, 2026))

INF = float("inf")

def normalize(segs):
    """Merge possibly-overlapping (lo, hi, count) integer intervals into a disjoint step function."""
    events = {}
    for lo, hi, c in segs:
        events[lo] = events.get(lo, 0) + c
        events[hi + 1] = events.get(hi + 1, 0) - c   # inf + 1 == inf
    out, cur, prev = [], 0, None
    for p in sorted(events):
        if prev is not None and cur and prev <= p - 1:
            if out and out[-1][2] == cur and out[-1][1] + 1 == prev:
                out[-1] = (out[-1][0], p - 1, cur)
            else:
                out.append((prev, p - 1, cur))
        cur += events[p]
        prev = p
    return out

def countPreimages(prog, target):
    """Forward-propagate cov(v) = #inputs whose acc equals v at this point.
    Each instruction moves the values meeting its condition by v -> v+X or X-v (bijective),
    so cov stays a step function with only a few new breakpoints per instruction."""
    cov = [(-INF, INF, 1)]
    for kind, x, op, y in prog:
        new = []
        for lo, hi, c in cov:
            if op is None:
                parts = [(lo, hi, True)]
            elif op == "<":
                parts = [(lo, min(hi, y - 1), True), (max(lo, y), hi, False)]
            else:
                parts = [(lo, min(hi, y), False), (max(lo, y + 1), hi, True)]
            for a, b, active in parts:
                if a > b:
                    continue
                if active:
                    a, b = (a + x, b + x) if kind == "add" else (x - b, x - a)
                new.append((a, b, c))
        cov = normalize(new)
    return sum(c for lo, hi, c in cov if lo <= target <= hi)

def part2():
    assert countPreimages(parseProgram(EXAMPLE), 2026) == 40
    prog = parseProgram(parseInput())
    print(countPreimages(prog, 2026))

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
