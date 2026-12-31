gds read tile_hollow.gds
load tt_um_alexandercoabad_dsm2_1v8_adc
select top cell
flatten tile_par
load tile_par
select top cell
port makeall
extract do capacitance
extract do coupling
extract all
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice format ngspice
ext2spice -o par.spice
quit -noprompt
