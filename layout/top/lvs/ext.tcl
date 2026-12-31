gds read tile_hollow.gds
load tt_um_alexandercoabad_dsm2_1v8_adc
select top cell
flatten tile_flat
load tile_flat
select top cell
port makeall
extract all
ext2spice lvs
ext2spice -o tile_x.spice
quit -noprompt
