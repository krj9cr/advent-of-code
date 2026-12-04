#!/usr/bin/env bash
# Download an Advent of Code puzzle input into year_YYYY/input/dayDD.txt.
#
#   scripts/aoc-fetch.sh            # today's puzzle (during December)
#   scripts/aoc-fetch.sh 2026 3     # a specific year/day
#
# Session token: $AOC_SESSION, or the contents of ~/.config/aoc/session
# (grab the "session" cookie from adventofcode.com in your browser devtools).
# Optional: contact info for the User-Agent (as the AoC author requests), from
# $AOC_USER_AGENT or the first line of ~/.config/aoc/user_agent.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
# Timestamp runs that aren't interactive (i.e. launchd), so the log shows when it ran.
[[ -t 1 ]] || echo "=== $(date) aoc-fetch $*"
MAX_DAY="${AOC_MAX_DAY:-12}"

# Puzzles unlock at midnight US Eastern, so reckon "today" in that timezone.
year="${1:-$(TZ=America/New_York date +%Y)}"
day="${2:-}"
if [[ -z "$day" ]]; then
  if [[ "$(TZ=America/New_York date +%m)" != "12" ]]; then
    echo "Not December; pass a year and day explicitly." >&2; exit 0
  fi
  day=$((10#$(TZ=America/New_York date +%d)))
  if (( day > MAX_DAY )); then echo "Day $day > $MAX_DAY; nothing to fetch." >&2; exit 0; fi
fi

dd=$(printf '%02d' "$day")
out="$REPO/year_$year/input/day$dd.txt"
if [[ -s "$out" ]]; then echo "Already have $out"; exit 0; fi

session="${AOC_SESSION:-}"
if [[ -z "$session" && -f "$HOME/.config/aoc/session" ]]; then
  session="$(tr -d '[:space:]' < "$HOME/.config/aoc/session")"
fi
if [[ -z "$session" ]]; then
  echo "No session token. Put it in ~/.config/aoc/session or set AOC_SESSION." >&2; exit 1
fi

ua="${AOC_USER_AGENT:-}"
if [[ -z "$ua" && -f "$HOME/.config/aoc/user_agent" ]]; then
  ua="$(head -n1 "$HOME/.config/aoc/user_agent")"
fi

# After a wake from sleep launchd runs missed jobs within seconds, before Wi-Fi is back.
# Wait up to 5 minutes for adventofcode.com to be reachable.
for ((i = 0; i < 60; i++)); do
  curl -sS -o /dev/null --max-time 5 https://adventofcode.com/ 2>/dev/null && break
  (( i == 0 )) && echo "Waiting for network..."
  sleep 5
done

mkdir -p "$(dirname "$out")"
tmp="$(mktemp)"
status=$(curl -sS -o "$tmp" -w '%{http_code}' \
  -A "${ua:-personal aoc-fetch.sh (curl)}" \
  -H "Cookie: session=$session" \
  "https://adventofcode.com/$year/day/$day/input")
if [[ "$status" != "200" ]]; then
  echo "Fetch failed for $year day $day (HTTP $status): $(head -c 200 "$tmp")" >&2
  rm -f "$tmp"; exit 1
fi
mv "$tmp" "$out"
echo "Saved $out ($(wc -l < "$out" | tr -d ' ') lines)"
