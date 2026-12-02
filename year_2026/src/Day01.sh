#!/usr/bin/env bash
# Day 1: Dusty Shed — multiply the three most / least common IDs.
# Run: year_2026/src/Day01.sh
set -euo pipefail
cd "$(dirname "$0")"
INPUT=../input/day01.txt
[[ -f "$INPUT" ]] || ../../scripts/aoc-fetch.sh 2026 1

# "count id" lines, most common first
counts=$(sort -n "$INPUT" | uniq -c | sort -k1,1nr)

# --- Part 1 ---
echo "Part 1: $(echo "$counts" | head -3 | awk '{p*=$2} BEGIN{p=1} END{print p}')"

# --- Part 2 ---
echo "Part 2: $(echo "$counts" | tail -3 | awk '{p*=$2} BEGIN{p=1} END{print p}')"
