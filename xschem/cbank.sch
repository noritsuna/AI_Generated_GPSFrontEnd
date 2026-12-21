v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {capacitor bank: 14 + 0..15 units of 10 x 10 um MIM} 100 80 0 0 0.6 0.6 {}
C {devices/iopin.sym} -100 300 0 0 {name=p0 lab=A}
C {devices/iopin.sym} -100 330 0 0 {name=p1 lab=B}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=T0}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=T1}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=T2}
C {devices/ipin.sym} -100 450 0 0 {name=p5 lab=T3}
C {devices/iopin.sym} -100 480 0 0 {name=p6 lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 200 300 0 0 {name=CF W=10e-6 L=10e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=14}
N 200 270 200 250 {lab=A}
C {devices/lab_pin.sym} 200 250 0 0 {name=l1 sig_type=std_logic lab=A}
N 200 330 200 350 {lab=B}
C {devices/lab_pin.sym} 200 350 0 0 {name=l2 sig_type=std_logic lab=B}
C {symbols/cap_mim_2f0fF.sym} 460 300 0 0 {name=C0 W=10e-6 L=10e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 460 270 460 250 {lab=n0}
C {devices/lab_pin.sym} 460 250 0 0 {name=l3 sig_type=std_logic lab=n0}
N 460 330 460 350 {lab=B}
C {devices/lab_pin.sym} 460 350 0 0 {name=l4 sig_type=std_logic lab=B}
C {symbols/nfet_03v3.sym} 720 300 0 0 {name=MS0 L=0.28u W=4u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 270 740 250 {lab=n0}
C {devices/lab_pin.sym} 740 250 0 0 {name=l5 sig_type=std_logic lab=n0}
N 700 300 680 300 {lab=T0}
C {devices/lab_pin.sym} 680 300 0 0 {name=l6 sig_type=std_logic lab=T0}
N 740 330 740 350 {lab=A}
C {devices/lab_pin.sym} 740 350 0 0 {name=l7 sig_type=std_logic lab=A}
N 740 300 760 300 {lab=VSS}
C {devices/lab_pin.sym} 760 300 0 1 {name=l8 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 980 300 0 0 {name=C1 W=10e-6 L=10e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=2}
N 980 270 980 250 {lab=n1}
C {devices/lab_pin.sym} 980 250 0 0 {name=l9 sig_type=std_logic lab=n1}
N 980 330 980 350 {lab=B}
C {devices/lab_pin.sym} 980 350 0 0 {name=l10 sig_type=std_logic lab=B}
C {symbols/nfet_03v3.sym} 1240 300 0 0 {name=MS1 L=0.28u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1260 270 1260 250 {lab=n1}
C {devices/lab_pin.sym} 1260 250 0 0 {name=l11 sig_type=std_logic lab=n1}
N 1220 300 1200 300 {lab=T1}
C {devices/lab_pin.sym} 1200 300 0 0 {name=l12 sig_type=std_logic lab=T1}
N 1260 330 1260 350 {lab=A}
C {devices/lab_pin.sym} 1260 350 0 0 {name=l13 sig_type=std_logic lab=A}
N 1260 300 1280 300 {lab=VSS}
C {devices/lab_pin.sym} 1280 300 0 1 {name=l14 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 1500 300 0 0 {name=C2 W=10e-6 L=10e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=4}
N 1500 270 1500 250 {lab=n2}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l15 sig_type=std_logic lab=n2}
N 1500 330 1500 350 {lab=B}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l16 sig_type=std_logic lab=B}
C {symbols/nfet_03v3.sym} 200 500 0 0 {name=MS2 L=0.28u W=16u nf=4 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 470 220 450 {lab=n2}
C {devices/lab_pin.sym} 220 450 0 0 {name=l17 sig_type=std_logic lab=n2}
N 180 500 160 500 {lab=T2}
C {devices/lab_pin.sym} 160 500 0 0 {name=l18 sig_type=std_logic lab=T2}
N 220 530 220 550 {lab=A}
C {devices/lab_pin.sym} 220 550 0 0 {name=l19 sig_type=std_logic lab=A}
N 220 500 240 500 {lab=VSS}
C {devices/lab_pin.sym} 240 500 0 1 {name=l20 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 460 500 0 0 {name=C3 W=10e-6 L=10e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=8}
N 460 470 460 450 {lab=n3}
C {devices/lab_pin.sym} 460 450 0 0 {name=l21 sig_type=std_logic lab=n3}
N 460 530 460 550 {lab=B}
C {devices/lab_pin.sym} 460 550 0 0 {name=l22 sig_type=std_logic lab=B}
C {symbols/nfet_03v3.sym} 720 500 0 0 {name=MS3 L=0.28u W=32u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 470 740 450 {lab=n3}
C {devices/lab_pin.sym} 740 450 0 0 {name=l23 sig_type=std_logic lab=n3}
N 700 500 680 500 {lab=T3}
C {devices/lab_pin.sym} 680 500 0 0 {name=l24 sig_type=std_logic lab=T3}
N 740 530 740 550 {lab=A}
C {devices/lab_pin.sym} 740 550 0 0 {name=l25 sig_type=std_logic lab=A}
N 740 500 760 500 {lab=VSS}
C {devices/lab_pin.sym} 760 500 0 1 {name=l26 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1000 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
