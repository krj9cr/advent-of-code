import os, subprocess, time
from fractions import Fraction

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DAY = os.path.basename(__file__).removeprefix("Day").removesuffix(".py")

def parseInput():
    path = os.path.join(SRC_DIR, "..", "input", f"day{DAY}.txt")
    # Download the input on first run if the daily job hasn't already
    if not os.path.exists(path):
        subprocess.run([os.path.join(SRC_DIR, "..", "..", "scripts", "aoc-fetch.sh"), "2026", str(int(DAY))], check=True)
    with open(path, 'r') as file:
        return [line.strip() for line in file]

def parseRules(lines):
    rules = {}
    for line in lines:
        if not line:
            continue
        name, rest = line.split(" is ", 1)
        if rest.startswith("at "):
            x, y = rest[3:].split(",")
            rules[name] = ("at", Fraction(int(x)), Fraction(int(y)))
        elif rest.startswith("between "):
            a, b = rest[8:].split(" and ")
            rules[name] = ("between", a, b)
        else:
            delta, ref = rest.split(" from ")
            dx, dy = delta.split(",")
            rules[name] = ("offset", int(dx), int(dy), ref)
    return rules

def locate(rules, target):
    # Iterative DFS with memoization (chains can be long)
    pos = {}
    stack = [target]
    while stack:
        n = stack[-1]
        if n in pos:
            stack.pop()
            continue
        r = rules[n]
        if r[0] == "at":
            pos[n] = (r[1], r[2])
        elif r[0] == "offset":
            ref = r[3]
            if ref not in pos:
                stack.append(ref)
                continue
            pos[n] = (pos[ref][0] + r[1], pos[ref][1] + r[2])
        else:
            missing = [m for m in r[1:] if m not in pos]
            if missing:
                stack.extend(missing)
                continue
            (ax, ay), (bx, by) = pos[r[1]], pos[r[2]]
            pos[n] = ((ax + bx) / 2, (ay + by) / 2)
        stack.pop()
    return pos[target]

def fmt(v):
    return str(v.numerator) if v.denominator == 1 else str(float(v))

EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()

def part1():
    ex = locate(parseRules(EXAMPLE), "SHOVEL")
    print("example:", f"{fmt(ex[0])},{fmt(ex[1])}", "(expected 10185,13797)")
    x, y = locate(parseRules(parseInput()), "SHOVEL")
    print(f"{fmt(x)},{fmt(y)}")

def solveLinear(lines):
    # Every definition (including duplicate definitions of the same name) is a
    # linear equation over the unknown positions; x and y share the same matrix.
    #   at:      N = (x, y)
    #   offset:  N - R = (dx, dy)
    #   between: 2N - A - B = 0
    # Sparse Gauss-Jordan elimination over Fractions; a name is determined when
    # its reduced pivot row contains only itself.
    eqs = []
    for line in lines:
        if not line:
            continue
        name, rest = line.split(" is ", 1)
        if rest.startswith("at "):
            x, y = rest[3:].split(",")
            eqs.append(({name: Fraction(1)}, Fraction(int(x)), Fraction(int(y))))
        elif rest.startswith("between "):
            a, b = rest[8:].split(" and ")
            row = {}
            for v, c in ((name, 2), (a, -1), (b, -1)):
                row[v] = row.get(v, 0) + c
            eqs.append(({v: Fraction(c) for v, c in row.items() if c}, Fraction(0), Fraction(0)))
        else:
            delta, ref = rest.split(" from ")
            dx, dy = delta.split(",")
            row = {name: Fraction(1)}
            row[ref] = row.get(ref, 0) - 1
            eqs.append(({v: c for v, c in row.items() if c}, Fraction(int(dx)), Fraction(int(dy))))

    def sub(row, rx, ry, c, prow, px, py):
        for v, cv in prow.items():
            nv = row.get(v, 0) - c * cv
            if nv:
                row[v] = nv
            else:
                row.pop(v, None)
        return rx - c * px, ry - c * py

    pivots = {}  # var -> (row, rx, ry), reduced
    for row, rx, ry in eqs:
        row = dict(row)
        while True:
            k = next((v for v in row if v in pivots), None)
            if k is None:
                break
            rx, ry = sub(row, rx, ry, row[k], *pivots[k])
        if not row:
            assert rx == 0 and ry == 0, "inconsistent instructions"
            continue
        p = next(iter(row))
        c = row[p]
        row = {v: cv / c for v, cv in row.items()}
        rx, ry = rx / c, ry / c
        for q, (qr, qx, qy) in list(pivots.items()):
            if p in qr:
                qr = dict(qr)
                qx, qy = sub(qr, qx, qy, qr[p], row, rx, ry)
                pivots[q] = (qr, qx, qy)
        pivots[p] = (row, rx, ry)
    return {p: (rx, ry) for p, (r, rx, ry) in pivots.items() if len(r) == 1}

def part2():
    ex = solveLinear(EXAMPLE)["SHOVEL"]
    print("example SHOVEL via linear solve:", f"{fmt(ex[0])},{fmt(ex[1])}", "(expected 10185,13797)")
    lines = parseInput()
    det = solveLinear(lines)
    print("SHOVEL via linear solve:", ",".join(map(fmt, det["SHOVEL"])), "(expected 15589,12211)")
    x, y = det["X"]
    print(f"{fmt(x)},{fmt(y)}")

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
