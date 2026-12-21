v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_macro: analog macro gnss_afe_analog, controls tied (netlist for layout / LVS)} 100 80 0 0 0.6 0.6 {}
C {devices/vsource.sym} 200 300 0 0 {name=VDD value="3.3" savecurrent=false}
N 200 270 200 250 {lab=vdd}
C {devices/lab_pin.sym} 200 250 0 0 {name=l1 sig_type=std_logic lab=vdd}
N 200 330 200 350 {lab=0}
C {devices/lab_pin.sym} 200 350 0 0 {name=l2 sig_type=std_logic lab=0}
C {devices/vsource.sym} 460 300 0 0 {name=VDDV value="0" savecurrent=false}
N 460 270 460 250 {lab=vdd}
C {devices/lab_pin.sym} 460 250 0 0 {name=l3 sig_type=std_logic lab=vdd}
N 460 330 460 350 {lab=vddv}
C {devices/lab_pin.sym} 460 350 0 0 {name=l4 sig_type=std_logic lab=vddv}
C {devices/vsource.sym} 720 300 0 0 {name=VREF value="sin(1.65 0.4 16.368e6)" savecurrent=false}
N 720 270 720 250 {lab=refin}
C {devices/lab_pin.sym} 720 250 0 0 {name=l5 sig_type=std_logic lab=refin}
N 720 330 720 350 {lab=0}
C {devices/lab_pin.sym} 720 350 0 0 {name=l6 sig_type=std_logic lab=0}
C {devices/vsource.sym} 980 300 0 0 {name=VRF value="0" savecurrent=false}
N 980 270 980 250 {lab=rfin}
C {devices/lab_pin.sym} 980 250 0 0 {name=l7 sig_type=std_logic lab=rfin}
N 980 330 980 350 {lab=0}
C {devices/lab_pin.sym} 980 350 0 0 {name=l8 sig_type=std_logic lab=0}
C {gnss_afe_analog.sym} 1240 300 0 0 {name=XDUT }
N 1140 20 1120 20 {lab=rfin}
C {devices/lab_pin.sym} 1120 20 0 0 {name=l9 sig_type=std_logic lab=rfin}
N 1140 40 1120 40 {lab=refin}
C {devices/lab_pin.sym} 1120 40 0 0 {name=l10 sig_type=std_logic lab=refin}
N 1140 60 1120 60 {lab=0}
C {devices/lab_pin.sym} 1120 60 0 0 {name=l11 sig_type=std_logic lab=0}
N 1140 80 1120 80 {lab=0}
C {devices/lab_pin.sym} 1120 80 0 0 {name=l12 sig_type=std_logic lab=0}
N 1140 100 1120 100 {lab=0}
C {devices/lab_pin.sym} 1120 100 0 0 {name=l13 sig_type=std_logic lab=0}
N 1140 120 1120 120 {lab=0}
C {devices/lab_pin.sym} 1120 120 0 0 {name=l14 sig_type=std_logic lab=0}
N 1140 140 1120 140 {lab=0}
C {devices/lab_pin.sym} 1120 140 0 0 {name=l15 sig_type=std_logic lab=0}
N 1140 160 1120 160 {lab=0}
C {devices/lab_pin.sym} 1120 160 0 0 {name=l16 sig_type=std_logic lab=0}
N 1140 180 1120 180 {lab=0}
C {devices/lab_pin.sym} 1120 180 0 0 {name=l17 sig_type=std_logic lab=0}
N 1140 200 1120 200 {lab=0}
C {devices/lab_pin.sym} 1120 200 0 0 {name=l18 sig_type=std_logic lab=0}
N 1140 220 1120 220 {lab=0}
C {devices/lab_pin.sym} 1120 220 0 0 {name=l19 sig_type=std_logic lab=0}
N 1140 240 1120 240 {lab=0}
C {devices/lab_pin.sym} 1120 240 0 0 {name=l20 sig_type=std_logic lab=0}
N 1140 260 1120 260 {lab=0}
C {devices/lab_pin.sym} 1120 260 0 0 {name=l21 sig_type=std_logic lab=0}
N 1140 280 1120 280 {lab=0}
C {devices/lab_pin.sym} 1120 280 0 0 {name=l22 sig_type=std_logic lab=0}
N 1140 300 1120 300 {lab=0}
C {devices/lab_pin.sym} 1120 300 0 0 {name=l23 sig_type=std_logic lab=0}
N 1140 320 1120 320 {lab=0}
C {devices/lab_pin.sym} 1120 320 0 0 {name=l24 sig_type=std_logic lab=0}
N 1140 340 1120 340 {lab=0}
C {devices/lab_pin.sym} 1120 340 0 0 {name=l25 sig_type=std_logic lab=0}
N 1140 360 1120 360 {lab=vdd}
C {devices/lab_pin.sym} 1120 360 0 0 {name=l26 sig_type=std_logic lab=vdd}
N 1140 380 1120 380 {lab=0}
C {devices/lab_pin.sym} 1120 380 0 0 {name=l27 sig_type=std_logic lab=0}
N 1140 400 1120 400 {lab=0}
C {devices/lab_pin.sym} 1120 400 0 0 {name=l28 sig_type=std_logic lab=0}
N 1140 420 1120 420 {lab=vdd}
C {devices/lab_pin.sym} 1120 420 0 0 {name=l29 sig_type=std_logic lab=vdd}
N 1140 440 1120 440 {lab=vdd}
C {devices/lab_pin.sym} 1120 440 0 0 {name=l30 sig_type=std_logic lab=vdd}
N 1140 460 1120 460 {lab=0}
C {devices/lab_pin.sym} 1120 460 0 0 {name=l31 sig_type=std_logic lab=0}
N 1140 480 1120 480 {lab=0}
C {devices/lab_pin.sym} 1120 480 0 0 {name=l32 sig_type=std_logic lab=0}
N 1140 500 1120 500 {lab=0}
C {devices/lab_pin.sym} 1120 500 0 0 {name=l33 sig_type=std_logic lab=0}
N 1140 520 1120 520 {lab=0}
C {devices/lab_pin.sym} 1120 520 0 0 {name=l34 sig_type=std_logic lab=0}
N 1140 540 1120 540 {lab=vdd}
C {devices/lab_pin.sym} 1120 540 0 0 {name=l35 sig_type=std_logic lab=vdd}
N 1140 560 1120 560 {lab=vdd}
C {devices/lab_pin.sym} 1120 560 0 0 {name=l36 sig_type=std_logic lab=vdd}
N 1140 580 1120 580 {lab=0}
C {devices/lab_pin.sym} 1120 580 0 0 {name=l37 sig_type=std_logic lab=0}
N 1340 20 1360 20 {lab=isign}
C {devices/lab_pin.sym} 1360 20 0 1 {name=l38 sig_type=std_logic lab=isign}
N 1340 40 1360 40 {lab=imag}
C {devices/lab_pin.sym} 1360 40 0 1 {name=l39 sig_type=std_logic lab=imag}
N 1340 60 1360 60 {lab=qsign}
C {devices/lab_pin.sym} 1360 60 0 1 {name=l40 sig_type=std_logic lab=qsign}
N 1340 80 1360 80 {lab=qmag}
C {devices/lab_pin.sym} 1360 80 0 1 {name=l41 sig_type=std_logic lab=qmag}
N 1340 100 1360 100 {lab=clkout}
C {devices/lab_pin.sym} 1360 100 0 1 {name=l42 sig_type=std_logic lab=clkout}
N 1340 120 1360 120 {lab=afcout}
C {devices/lab_pin.sym} 1360 120 0 1 {name=l43 sig_type=std_logic lab=afcout}
N 1340 140 1360 140 {lab=vmon}
C {devices/lab_pin.sym} 1360 140 0 1 {name=l44 sig_type=std_logic lab=vmon}
N 1340 160 1360 160 {lab=calout}
C {devices/lab_pin.sym} 1360 160 0 1 {name=l45 sig_type=std_logic lab=calout}
N 1340 180 1360 180 {lab=vchi}
C {devices/lab_pin.sym} 1360 180 0 1 {name=l46 sig_type=std_logic lab=vchi}
N 1340 200 1360 200 {lab=vclo}
C {devices/lab_pin.sym} 1360 200 0 1 {name=l47 sig_type=std_logic lab=vclo}
N 1340 220 1360 220 {lab=vddv}
C {devices/lab_pin.sym} 1360 220 0 1 {name=l48 sig_type=std_logic lab=vddv}
N 1340 240 1360 240 {lab=vdd}
C {devices/lab_pin.sym} 1360 240 0 1 {name=l49 sig_type=std_logic lab=vdd}
N 1340 260 1360 260 {lab=0}
C {devices/lab_pin.sym} 1360 260 0 1 {name=l50 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
.endc"}
C {devices/title.sym} 160 1300 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
