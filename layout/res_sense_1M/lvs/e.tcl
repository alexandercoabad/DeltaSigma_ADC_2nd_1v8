gds read res_sense_1M.gds
load res_sense_1M
select top cell
port makeall
extract all
ext2spice lvs
ext2spice -o res_x.spice
quit -noprompt
