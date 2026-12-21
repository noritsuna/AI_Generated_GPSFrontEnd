v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {IF bias: ratiometric (filter amplifiers) and constant gm x R (gain stages)} 100 80 0 0 0.6 0.6 {}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=PB}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=NB}
C {devices/opin.sym} -100 360 0 0 {name=p2 lab=NBIF}
C {devices/opin.sym} -100 390 0 0 {name=p3 lab=PBIF}
C {devices/opin.sym} -100 420 0 0 {name=p4 lab=NBV}
C {devices/opin.sym} -100 450 0 0 {name=p5 lab=PCM}
C {devices/iopin.sym} -100 480 0 0 {name=p6 lab=VDD}
C {devices/iopin.sym} -100 510 0 0 {name=p7 lab=VSS}
C {bias_if.sym} 200 300 0 0 {name=XBIF }
N 100 270 80 270 {lab=PB}
C {devices/lab_pin.sym} 80 270 0 0 {name=l1 sig_type=std_logic lab=PB}
N 300 270 320 270 {lab=NBIF}
C {devices/lab_pin.sym} 320 270 0 1 {name=l2 sig_type=std_logic lab=NBIF}
N 300 290 320 290 {lab=PBIF}
C {devices/lab_pin.sym} 320 290 0 1 {name=l3 sig_type=std_logic lab=PBIF}
N 300 310 320 310 {lab=VDD}
C {devices/lab_pin.sym} 320 310 0 1 {name=l4 sig_type=std_logic lab=VDD}
N 300 330 320 330 {lab=VSS}
C {devices/lab_pin.sym} 320 330 0 1 {name=l5 sig_type=std_logic lab=VSS}
C {bias_vga.sym} 460 300 0 0 {name=XBV }
N 360 270 340 270 {lab=NB}
C {devices/lab_pin.sym} 340 270 0 0 {name=l6 sig_type=std_logic lab=NB}
N 560 270 580 270 {lab=NBV}
C {devices/lab_pin.sym} 580 270 0 1 {name=l7 sig_type=std_logic lab=NBV}
N 560 290 580 290 {lab=PCM}
C {devices/lab_pin.sym} 580 290 0 1 {name=l8 sig_type=std_logic lab=PCM}
N 560 310 580 310 {lab=VDD}
C {devices/lab_pin.sym} 580 310 0 1 {name=l9 sig_type=std_logic lab=VDD}
N 560 330 580 330 {lab=VSS}
C {devices/lab_pin.sym} 580 330 0 1 {name=l10 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 800 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
