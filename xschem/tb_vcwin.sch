v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {tb_vcwin: thresholds and hysteresis of the VCTRL window comparators} 100 80 0 0 0.6 0.6 {}
C {devices/vsource.sym} 200 300 0 0 {name=VDD value="3.3" savecurrent=false}
N 200 270 200 250 {lab=vdd}
C {devices/lab_pin.sym} 200 250 0 0 {name=l1 sig_type=std_logic lab=vdd}
N 200 330 200 350 {lab=0}
C {devices/lab_pin.sym} 200 350 0 0 {name=l2 sig_type=std_logic lab=0}
C {bias_gen.sym} 460 300 0 0 {name=XB }
N 560 270 580 270 {lab=nb}
C {devices/lab_pin.sym} 580 270 0 1 {name=l3 sig_type=std_logic lab=nb}
N 560 290 580 290 {lab=pb}
C {devices/lab_pin.sym} 580 290 0 1 {name=l4 sig_type=std_logic lab=pb}
N 560 310 580 310 {lab=vdd}
C {devices/lab_pin.sym} 580 310 0 1 {name=l5 sig_type=std_logic lab=vdd}
N 560 330 580 330 {lab=0}
C {devices/lab_pin.sym} 580 330 0 1 {name=l6 sig_type=std_logic lab=0}
C {devices/vsource.sym} 720 300 0 0 {name=VIN value="pwl(0 0.4 20u 0.4 220u 3.0 420u 0.4)" savecurrent=false}
N 720 270 720 250 {lab=in}
C {devices/lab_pin.sym} 720 250 0 0 {name=l7 sig_type=std_logic lab=in}
N 720 330 720 350 {lab=0}
C {devices/lab_pin.sym} 720 350 0 0 {name=l8 sig_type=std_logic lab=0}
C {vmon_buf.sym} 980 300 0 0 {name=XM }
N 880 280 860 280 {lab=in}
C {devices/lab_pin.sym} 860 280 0 0 {name=l9 sig_type=std_logic lab=in}
N 880 300 860 300 {lab=nb}
C {devices/lab_pin.sym} 860 300 0 0 {name=l10 sig_type=std_logic lab=nb}
N 1080 280 1100 280 {lab=vm}
C {devices/lab_pin.sym} 1100 280 0 1 {name=l11 sig_type=std_logic lab=vm}
N 1080 300 1100 300 {lab=vdd}
C {devices/lab_pin.sym} 1100 300 0 1 {name=l12 sig_type=std_logic lab=vdd}
N 1080 320 1100 320 {lab=0}
C {devices/lab_pin.sym} 1100 320 0 1 {name=l13 sig_type=std_logic lab=0}
C {vc_win.sym} 1240 300 0 0 {name=XW }
N 1140 270 1120 270 {lab=vm}
C {devices/lab_pin.sym} 1120 270 0 0 {name=l14 sig_type=std_logic lab=vm}
N 1140 290 1120 290 {lab=nb}
C {devices/lab_pin.sym} 1120 290 0 0 {name=l15 sig_type=std_logic lab=nb}
N 1340 270 1360 270 {lab=hi}
C {devices/lab_pin.sym} 1360 270 0 1 {name=l16 sig_type=std_logic lab=hi}
N 1340 290 1360 290 {lab=lo}
C {devices/lab_pin.sym} 1360 290 0 1 {name=l17 sig_type=std_logic lab=lo}
N 1340 310 1360 310 {lab=vdd}
C {devices/lab_pin.sym} 1360 310 0 1 {name=l18 sig_type=std_logic lab=vdd}
N 1340 330 1360 330 {lab=0}
C {devices/lab_pin.sym} 1360 330 0 1 {name=l19 sig_type=std_logic lab=0}
C {devices/capa.sym} 1500 300 0 0 {name=CH value=30f footprint=1206 device=capacitor m=1}
N 1500 270 1500 250 {lab=hi}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l20 sig_type=std_logic lab=hi}
N 1500 330 1500 350 {lab=0}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l21 sig_type=std_logic lab=0}
C {devices/capa.sym} 200 500 0 0 {name=CL value=30f footprint=1206 device=capacitor m=1}
N 200 470 200 450 {lab=lo}
C {devices/lab_pin.sym} 200 450 0 0 {name=l22 sig_type=std_logic lab=lo}
N 200 530 200 550 {lab=0}
C {devices/lab_pin.sym} 200 550 0 0 {name=l23 sig_type=std_logic lab=0}
C {devices/code_shown.sym} 1860 300 0 0 {name=MODELS format="tcleval( @value )" only_toplevel=true value=".include $::180MCU_MODELS/design.ngspice
.lib $::180MCU_MODELS/sm141064.ngspice typical
.lib $::180MCU_MODELS/sm141064.ngspice res_typical
.lib $::180MCU_MODELS/sm141064.ngspice mimcap_typical"}
C {devices/code_shown.sym} 1860 700 0 0 {name=SIM only_toplevel=true value=".control
set num_threads=1
tran 20n 420u
meas tran hi_on find v(in) when v(hi)=1.5 rise=1
meas tran hi_off find v(in) when v(hi)=1.5 fall=1
meas tran lo_off find v(in) when v(lo)=1.5 fall=1
meas tran lo_on find v(in) when v(lo)=1.5 rise=1
meas tran idd avg i(VDD) from=100u to=120u
meas tran vm find v(vm) at=120u
meas tran vi find v(in) at=120u
.endc"}
C {devices/title.sym} 160 1000 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
