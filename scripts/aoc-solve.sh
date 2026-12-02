#!/usr/bin/env bash
# Have Claude Code solve an Advent of Code day, unattended.
#
#   scripts/aoc-solve.sh            # today's puzzle (during December)
#   scripts/aoc-solve.sh 2026 3     # a specific year/day
#
# Fetches the input and the puzzle text, then runs `claude -p` in a separate
# git worktree on branch aoc/YYYY-dayDD (your main checkout is untouched). The
# solution is committed there and the branch pushed; a notification links to the
# GitHub "open pull request" page. Claude's notes go in the commit message.
# It never submits answers. Part 2 only appears on the puzzle page after you
# submit part 1, so rerun this afterwards: it adds a commit to the same branch.
# Set AOC_NO_PUSH=1 to commit without pushing (for testing).
set -euo pipefail
export PATH="$HOME/.local/bin:/usr/local/bin:/opt/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"

REPO="$(cd "$(dirname "$0")/.." && pwd)"
MAX_DAY="${AOC_MAX_DAY:-12}"

year="${1:-$(TZ=America/New_York date +%Y)}"
day="${2:-}"
if [[ -z "$day" ]]; then
  if [[ "$(TZ=America/New_York date +%m)" != "12" ]]; then echo "Not December." >&2; exit 0; fi
  day=$((10#$(TZ=America/New_York date +%d)))
  if (( day > MAX_DAY )); then echo "Day $day > $MAX_DAY; nothing to solve." >&2; exit 0; fi
fi
dd=$(printf '%02d' "$day")
dir="$REPO/year_$year"
echo "=== $(date) solving $year day $day"

"$REPO/scripts/aoc-fetch.sh" "$year" "$day"

# Puzzle text goes next to the input (gitignored; AoC asks that it not be redistributed).
# Re-fetched every run so part 2 shows up once part 1 is submitted.
puzzle="$dir/input/day$dd.puzzle.md"
curl -sS -f -A "$(head -n1 "$HOME/.config/aoc/user_agent" 2>/dev/null || echo 'personal aoc-solve.sh (curl)')" \
  -H "Cookie: session=$(tr -d '[:space:]' < "$HOME/.config/aoc/session")" \
  "https://adventofcode.com/$year/day/$day" \
| python3 -I -c '
import html, re, sys
s = sys.stdin.read()
for a in re.findall(r"<article.*?</article>", s, re.S):
    a = re.sub(r"<pre><code>(.*?)</code></pre>", lambda m: "\n```\n" + m.group(1) + "```\n", a, flags=re.S)
    print(html.unescape(re.sub(r"<[^>]+>", "", a)), "\n")
for p in re.findall(r"Your puzzle answer was <code>(.*?)</code>", s):
    print("Already-accepted answer:", p)
' > "$puzzle"

# Work in a worktree on the day's branch so the main checkout is never disturbed.
branch="aoc/$year-day$dd"
wt="$HOME/.cache/aoc-worktrees/$year-day$dd"
git -C "$REPO" fetch -q origin
if [[ ! -d "$wt" ]]; then
  mkdir -p "$(dirname "$wt")"
  if git -C "$REPO" show-ref -q --verify "refs/heads/$branch"; then
    git -C "$REPO" worktree add -q "$wt" "$branch"
  else
    git -C "$REPO" worktree add -q -b "$branch" "$wt" origin/main
  fi
fi
# Inputs are gitignored, so copy them in.
mkdir -p "$wt/year_$year/input"
cp "$dir/input/day$dd.txt" "$puzzle" "$wt/year_$year/input/"
notes="$wt/year_$year/input/day$dd.notes.md"
rm -f "$notes"

cd "$wt"
claude -p --permission-mode acceptEdits \
  --allowedTools "Read" "Write" "Edit" "Glob" "Grep" "Bash" \
  --disallowedTools "WebFetch" "WebSearch" "Bash(curl:*)" "Bash(wget:*)" "Bash(git:*)" "Bash(rm:*)" \
  <<PROMPT
Solve Advent of Code $year day $day. You are running unattended overnight; nobody will answer questions.

- Puzzle text: year_$year/input/day$dd.puzzle.md (part 2 is there only if part 1 was already solved).
- Input: year_$year/input/day$dd.txt.
- Read year_$year/docs/AGENTS.md for conventions. Pick whatever language suits the puzzle.
- Write the solution to year_$year/src/Day$dd.<ext> (for Python, start from src/DayXX.py). If that file
  already exists, extend it rather than rewriting working parts.
- Test against the worked example from the puzzle text first, then run it on the real input.
- If an "Already-accepted answer" is listed, make sure your code reproduces it.
- Add or update this day's row in the Progress table in year_$year/docs/AGENTS.md.
- Write year_$year/input/day$dd.notes.md. Its first line is a short commit subject like
  "Day $dd part 1 (python)". After a blank line: each part's answer, whether the code matched the
  example, run time, a short explanation of the approach, and anything you're unsure about.
- Do not submit answers, do not use git (the wrapper script commits), and do not touch the network.
PROMPT

if [[ ! -s "$notes" ]]; then
  osascript -e "display notification \"No notes written; see /tmp/aoc-solve.log\" with title \"AoC day $day: solve failed\"" || true
  exit 1
fi

git add "year_$year/src" "year_$year/docs"
if git diff --cached --quiet; then
  echo "Nothing to commit."
else
  { cat "$notes"; printf '\nCo-Authored-By: Claude <noreply@anthropic.com>\n'; } | git commit -q -F -
  if [[ -n "${AOC_NO_PUSH:-}" ]]; then echo "AOC_NO_PUSH set; not pushing."; else git push -q -u origin "$branch"; fi
fi
cp "$notes" "$dir/input/"
url="https://github.com/$(git remote get-url origin | sed -E 's#^(git@github.com:|https://github.com/)##; s#\.git$##')/compare/main...$branch?expand=1"
echo "Review: $url"
osascript -e "display notification \"Branch $branch pushed. Notes: year_$year/input/day$dd.notes.md\" with title \"AoC day $day solved\"" || true
