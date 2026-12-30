proc mk {tag fet args} {
    cellname create top_$tag
    load top_$tag
    eval magic::gencell sky130::$fet inst_$tag $args
    save top_$tag
    set child [lindex [cellname list children top_$tag] 0]
    load $child
    save $child
    puts "PCELL $tag $child"
}
proc env {k d} { if {[info exists ::env($k)]} { return $::env($k) } else { return $d } }
mk warm sky130_fd_pr__nfet_01v8 w 4.0 l 2.0 nf 1 guard 1
mk mn sky130_fd_pr__nfet_01v8 w [env CW 20] l [env CL 2.0] nf [env CNF 41] conn_gates 1 guard 1
quit -noprompt
