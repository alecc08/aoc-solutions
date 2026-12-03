# Advent of Code 2026 - day 1 (jq)
# group_by the ids, sort by count, multiply the top three and the bottom three.
# Constraint: shortest that still works - one jq expression, no shell around it
def P(a): reduce a[] as $x (1; . * $x);
[ split("\n")[] | select(. != "") | tonumber ]
| group_by(.) | map({v: .[0], c: length}) | sort_by(.c, .v)
| P(.[-3:] | map(.v)), P(.[0:3] | map(.v))
