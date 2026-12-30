gds read bad.gds
load tt_um_alexandercoabad_dsm2_1v8_adc
select top cell
drc style drc(full)
drc check
drc catchup
puts "TOPDRC [drc listall count]"
set f [open bad.txt w]
puts $f [drc listall why]
close $f
quit -noprompt
