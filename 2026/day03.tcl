# Advent of Code 2026 - day 3 (Tcl)
# The point set is one big associative array keyed "x,y"; every square is
# found by taking two points as one side and rotating the side +/-90 degrees.
# p1 counts squares whose chosen side is horizontal and opens downward.
# Constraint: wrong tool, right answer - pure Tcl 8.6, no packages, one array keyed x,y
set y -1
set n 0
while {[gets stdin line] >= 0} {
    if {$line eq ""} continue
    incr y
    set x -1
    for {set i 0} {$i < [string length $line]} {incr i} {
        incr x
        if {[string index $line $i] eq "#"} {
            set px($n) $x
            set py($n) $y
            set S($x,$y) 1
            incr n
        }
    }
}
set p1 0
set c 0
for {set i 0} {$i < $n} {incr i} {
    set ax $px($i)
    set ay $py($i)
    for {set j [expr {$i + 1}]} {$j < $n} {incr j} {
        set bx $px($j)
        set by $py($j)
        set dx [expr {$bx - $ax}]
        set dy [expr {$by - $ay}]
        if {$dy == 0 && [info exists S($ax,[expr {$ay + $dx}])]
            && [info exists S($bx,[expr {$ay + $dx}])]} {incr p1}
        if {[info exists S([expr {$ax - $dy}],[expr {$ay + $dx}])]
            && [info exists S([expr {$bx - $dy}],[expr {$by + $dx}])]} {incr c}
        if {[info exists S([expr {$ax + $dy}],[expr {$ay - $dx}])]
            && [info exists S([expr {$bx + $dy}],[expr {$by - $dx}])]} {incr c}
    }
}
puts $p1
puts [expr {$c / 4}]
