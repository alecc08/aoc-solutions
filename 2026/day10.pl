#!/usr/bin/perl
# Advent of Code 2026 - day 10 (Perl)
# wants you to. Part 1: BFS per robot -> min over assignments (bitmask DP).
# Part 2: lockstep joint walk over each robot's corridor component; A* with
# buckets, heuristic = max over PAIR product-graph distances (consistent:
# one joint move shifts every pair distance by at most 1).
# Constraint: Perl only, and lean on $_ / globals the way The Language Wall
use strict;
use warnings;

my @D = ([1,0],[-1,0],[0,1],[0,-1]);

sub region_p1 {
    my (@g) = @_;
    my ($h, $w) = (scalar @g, length $g[0]);
    my (@rob, @sidx);
    my $nsh = 0;
    for my $r (0..$h-1) {
        local $_ = $g[$r];
        while (/(#|\@|S|\.)/g) {           # $_ abuse: scan tiles by match
            my $c = pos($_) - 1;
            push @rob, [$r,$c] if $1 eq '@';
            $sidx[$r][$c] = $nsh++ if $1 eq 'S';
        }
    }
    my $m = $nsh;
    my $k = @rob;
    my $BIG = 1e9;
    # distance matrix: BFS from each robot
    my @cost;
    for my $i (0..$k-1) {
        my @d = map { [ (-1) x $w ] } 1..$h;
        my ($sr,$sc) = @{$rob[$i]};
        $d[$sr][$sc] = 0;
        my @q = ([$sr,$sc]);
        while (@q) {
            my ($r,$c) = @{shift @q};
            my $dd = $d[$r][$c];
            $cost[$i][$sidx[$r][$c]] = $dd if defined $sidx[$r][$c];
            for my $t (@D) {
                my ($nr,$nc) = ($r+$t->[0], $c+$t->[1]);
                next if $nr<0 || $nc<0 || $nr>=$h || $nc>=$w;
                next if substr($g[$nr],$nc,1) eq '#';
                next if $d[$nr][$nc] != -1;
                $d[$nr][$nc] = $dd+1;
                push @q, [$nr,$nc];
            }
        }
    }
    for my $i (0..$k-1) { for my $j (0..$m-1) { $cost[$i][$j] = $BIG unless defined $cost[$i][$j] } }
    # bitmask DP over shelters: best[mask] = min total cost assigning the
    # first popcount(mask) robots (robots indexed by order of appearance)
    my @best;
    $best[0] = 0;
    for my $mask (0 .. (1<<$m)-1) {
        next unless defined $best[$mask];
        my $i2 = 0; for (my $b=0;$b<$m;$b++) { $i2++ if $mask & (1<<$b) }
        next if $i2 >= $k;
        for my $j (0..$m-1) {
            next if $mask & (1<<$j);
            my $nm = $mask | (1<<$j);
            my $v = $best[$mask] + $cost[$i2][$j];
            $best[$nm] = $v if !defined $best[$nm] || $v < $best[$nm];
        }
    }
    return $best[(1<<$m)-1];
}

sub region_p2 {
    my (@g) = @_;
    my ($h, $w) = (scalar @g, length $g[0]);
    my (@nxt, @prv, @d1, @goal, @n);
    for my $r (0..$h-1) {
        for my $c (0..$w-1) {
            next unless substr($g[$r],$c,1) eq '@';
            my %idx = ("$r,$c" => 0);
            my @cells = ([$r,$c]);
            my @q = ([$r,$c]);
            my $goal = 0;
            while (@q) {
                my ($rr,$cc) = @{shift @q};
                $goal = $idx{"$rr,$cc"} if substr($g[$rr],$cc,1) eq 'S';
                for my $t (@D) {
                    my ($nr,$nc) = ($rr+$t->[0], $cc+$t->[1]);
                    next if $nr<0||$nc<0||$nr>=$h||$nc>=$w;
                    next if substr($g[$nr],$nc,1) eq '#';
                    next if exists $idx{"$nr,$nc"};
                    $idx{"$nr,$nc"} = @cells;
                    push @cells, [$nr,$nc];
                    push @q, [$nr,$nc];
                }
            }
            my $nn = @cells;
            my @nx = map { [] } 0..3;
            my @pv = map { [ map { [] } 1..$nn ] } 0..3;
            for my $u (0..$nn-1) {
                my ($rr,$cc) = @{$cells[$u]};
                for my $dd (0..3) {
                    my $nkey = ($rr+$D[$dd][0]).','.($cc+$D[$dd][1]);
                    my $v = $idx{$nkey};
                    $v = $u unless defined $v;
                    $nx[$dd][$u] = $v;
                    push @{$pv[$dd][$v]}, $u;
                }
            }
            my @h0 = (-1) x $nn; $h0[$goal] = 0;
            my @q2 = ($goal);
            while (@q2) {
                my $u = shift @q2;
                for my $dd (0..3) {
                    for my $pu (@{$pv[$dd][$u]}) {
                        if ($h0[$pu] == -1) { $h0[$pu] = $h0[$u]+1; push @q2,$pu }
                    }
                }
            }
            push @n, $nn; push @nxt, \@nx; push @prv, \@pv;
            push @d1, \@h0; push @goal, $goal;
        }
    }
    my $k = @n;
    my $start = join ',', (0) x $k;
    my $gz    = join ',', @goal;
    return 0 if $start eq $gz;
    # pair product distances (only needed once k >= 3)
    my @pair;
    if ($k >= 3) {
        for my $i (0..$k-1) {
            for my $j ($i+1..$k-1) {
                my ($ni,$nj) = ($n[$i], $n[$j]);
                my @pd = (-1) x ($ni*$nj);
                my $gidx = $goal[$i]*$nj + $goal[$j];
                $pd[$gidx] = 0;
                my @q = ($gidx);
                while (@q) {
                    my $cur = shift @q;
                    my ($u,$v) = (int($cur/$nj), $cur % $nj);
                    my $nd = $pd[$cur]+1;
                    for my $dd (0..3) {
                        for my $pu (@{$prv[$i][$dd][$u]}) {
                            my $base = $pu*$nj;
                            for my $pv (@{$prv[$j][$dd][$v]}) {
                                my $nidx = $base+$pv;
                                if ($pd[$nidx] == -1) { $pd[$nidx] = $nd; push @q,$nidx }
                            }
                        }
                    }
                }
                push @pair, [$i,$j,$nj,\@pd];
            }
        }
    }
    my $INF = 1e9;
    my $heur = sub {
        my (@st) = @_;
        my $best = 0;
        if ($k < 3) {
            for my $i (0..$k-1) {
                my $val = $d1[$i][$st[$i]];
                return $INF if $val < 0;
                $best = $val if $val > $best;
            }
        } else {
            for my $p (@pair) {
                my $val = $p->[3][$st[$p->[0]]*$p->[2] + $st[$p->[1]]];
                return $INF if $val < 0;
                $best = $val if $val > $best;
            }
        }
        return $best;
    };
    my %bg = ($start => 0);
    my $h0 = $heur->(split /,/, $start);
    my @buckets = map { [] } 1 .. ($h0+1);
    push @{$buckets[$h0]}, [0, [ (0) x $k ]];
    while (1) {
        my $f = -1;
        for my $b (0..$#buckets) { my $ar = $buckets[$b] or next; if (@$ar) { $f = $b; last } }
        last if $f < 0;
        my ($g,$st) = @{pop @{$buckets[$f]}};
        my $key = join ',', @$st;
        next unless defined $bg{$key} && $bg{$key} == $g;
        if ($key eq $gz) { return $g }
        my $ng = $g+1;
        for my $dd (0..3) {
            my @nst = map { $nxt[$_][$dd][ $st->[$_] ] } 0..$k-1;
            my $nk = join ',', @nst;
            next if $nk eq $key;
            if (!defined $bg{$nk} || $ng < $bg{$nk}) {
                my $nh = $heur->(@nst);
                next if $nh >= $INF;
                $bg{$nk} = $ng;
                my $nf = $ng + $nh;
                $buckets[$nf] ||= [];
                push @{$buckets[$nf]}, [$ng, \@nst];
            }
        }
    }
    return -1;
}

my $raw = do { local $/; <STDIN> };
$raw =~ s/\s+\z//;
my ($p1, $p2) = (1, 1);
for my $block (split /\n\n/, $raw) {
    next unless $block =~ /\S/;
    my @g = split /\n/, $block;
    $p1 *= region_p1(@g);
    $p2 *= region_p2(@g);
}
print "$p1\n$p2\n";
