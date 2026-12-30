gds read res_sense_1M.gds
load res_sense_1M
select top cell
drc catchup
drc listall why
puts "DRC_COUNT: [drc count total]"
extract all
ext2spice lvs
ext2spice -o res_ext.spice
quit -noprompt
