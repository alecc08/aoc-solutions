#!/usr/bin/env bash
# Advent of Code 2026 - day 1 (Bash)
# No sort, no awk, no expr: three selection passes over an associative array.
# Reads stdin, prints part 1 then part 2.
# Constraint: builtins only - no sort, no awk, no expr, no subprocesses
set -uo pipefail
declare -A cnt=()
while IFS= read -r id || [[ -n $id ]]; do
  [[ -n $id ]] && : $(( cnt[$id] = ${cnt[$id]:-0} + 1 ))
done

pick_top() { # echoes the id with the highest count (ties: numerically smallest)
  local best='' bc=-1 id c
  for id in "${!cnt[@]}"; do
    c=${cnt[$id]}
    if (( c > bc )) || { (( c == bc )) && (( id < best )); }; then best=$id; bc=$c; fi
  done
  printf '%s' "$best"
}

pick_bottom() { # echoes the id with the lowest count (ties: numerically smallest)
  local best='' bc=999999999 id c
  for id in "${!cnt[@]}"; do
    c=${cnt[$id]}
    if (( c < bc )) || { (( c == bc )) && (( id < best )); }; then best=$id; bc=$c; fi
  done
  printf '%s' "$best"
}

p1=1
for _ in 1 2 3; do
  id=$(pick_top); p1=$(( p1 * id )); unset "cnt[$id]"
done
p2=1
for _ in 1 2 3; do
  id=$(pick_bottom); p2=$(( p2 * id )); unset "cnt[$id]"
done
echo "$p1"
echo "$p2"
