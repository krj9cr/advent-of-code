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

def parseButtons(text):
    return re.findall(r"\[([^\]]+)\]", text)

def press(v, b):
    if b == "oct":
        return int(oct(v)[2:])
    if b == "bksp":
        return v // 10
    if b.startswith("*"):
        return v * int(b[1:])
    if b.startswith("/"):
        return v // int(b[1:])
    if "->" in b:
        a, c = b.split("->")
        return int(str(v).replace(a, c))
    return int(b) if v == 0 else int(str(v) + b)

def reachable(buttons, presses=3):
    seen = {0}
    frontier = {0}
    for _ in range(presses):
        frontier = {press(v, b) for v in frontier for b in buttons}
        seen |= frontier
    return seen

def reachableAll(buttons, limit=9999):
    # Any number of presses; a press that would exceed four digits does nothing
    seen = {0}
    frontier = [0]
    while frontier:
        nxt = []
        for v in frontier:
            for b in buttons:
                w = press(v, b)
                if w <= limit and w not in seen:
                    seen.add(w)
                    nxt.append(w)
        frontier = nxt
    return seen

def part1():
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert sum(reachable(parseButtons(example))) == 4268
    buttons = parseButtons(" ".join(parseInput()))
    print(sum(reachable(buttons)))

def part2():
    example = "[9] [*9] [/2] [1->9] [oct] [bksp]"
    assert sum(reachableAll(parseButtons(example))) == 35332647
    buttons = parseButtons(" ".join(parseInput()))
    print(sum(reachableAll(buttons)))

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
