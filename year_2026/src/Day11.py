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
