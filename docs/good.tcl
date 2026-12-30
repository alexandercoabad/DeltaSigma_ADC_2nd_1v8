gds read /home/claude/t18/tile18/gds/tt_um_alexandercoabad_dsm2_1v8_adc.gds
load tt_um_alexandercoabad_dsm2_1v8_adc
select top cell
drc style drc(full)
drc check
drc catchup
puts "TOPDRC [drc listall count]"
set f [open good.txt w]
puts $f [drc listall why]
close $f
quit -noprompt
