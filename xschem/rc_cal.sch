v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {RC calibration replica: 12 x 13.7 um poly + cbank, compared with VDD/2 after 8 reference periods} 100 80 0 0 0.6 0.6 {}
T {replica resistor and capacitor bank, reset switch} 100 190 0 0 0.4 0.4 {layer=8}
T {threshold VDD / 2 and comparator} 100 990 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=EN}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=CK}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=T0}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=T1}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=T2}
C {devices/ipin.sym} -100 450 0 0 {name=p5 lab=T3}
C {devices/opin.sym} -100 480 0 0 {name=p6 lab=OUT}
C {devices/iopin.sym} -100 510 0 0 {name=p7 lab=VDD}
C {devices/iopin.sym} -100 540 0 0 {name=p8 lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 300 0 0 {name=RR0 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 330 200 350 {lab=r1}
C {devices/lab_pin.sym} 200 350 0 0 {name=l1 sig_type=std_logic lab=r1}
N 200 270 200 250 {lab=VDD}
C {devices/lab_pin.sym} 200 250 0 0 {name=l2 sig_type=std_logic lab=VDD}
N 180 300 160 300 {lab=VSS}
C {devices/lab_pin.sym} 160 300 0 0 {name=l3 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 300 0 0 {name=RR1 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 330 460 350 {lab=r2}
C {devices/lab_pin.sym} 460 350 0 0 {name=l4 sig_type=std_logic lab=r2}
N 460 270 460 250 {lab=r1}
C {devices/lab_pin.sym} 460 250 0 0 {name=l5 sig_type=std_logic lab=r1}
N 440 300 420 300 {lab=VSS}
C {devices/lab_pin.sym} 420 300 0 0 {name=l6 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 300 0 0 {name=RR2 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 330 720 350 {lab=r3}
C {devices/lab_pin.sym} 720 350 0 0 {name=l7 sig_type=std_logic lab=r3}
N 720 270 720 250 {lab=r2}
C {devices/lab_pin.sym} 720 250 0 0 {name=l8 sig_type=std_logic lab=r2}
N 700 300 680 300 {lab=VSS}
C {devices/lab_pin.sym} 680 300 0 0 {name=l9 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 300 0 0 {name=RR3 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 330 980 350 {lab=r4}
C {devices/lab_pin.sym} 980 350 0 0 {name=l10 sig_type=std_logic lab=r4}
N 980 270 980 250 {lab=r3}
C {devices/lab_pin.sym} 980 250 0 0 {name=l11 sig_type=std_logic lab=r3}
N 960 300 940 300 {lab=VSS}
C {devices/lab_pin.sym} 940 300 0 0 {name=l12 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 500 0 0 {name=RR4 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 530 200 550 {lab=r5}
C {devices/lab_pin.sym} 200 550 0 0 {name=l13 sig_type=std_logic lab=r5}
N 200 470 200 450 {lab=r4}
C {devices/lab_pin.sym} 200 450 0 0 {name=l14 sig_type=std_logic lab=r4}
N 180 500 160 500 {lab=VSS}
C {devices/lab_pin.sym} 160 500 0 0 {name=l15 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 500 0 0 {name=RR5 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 530 460 550 {lab=r6}
C {devices/lab_pin.sym} 460 550 0 0 {name=l16 sig_type=std_logic lab=r6}
N 460 470 460 450 {lab=r5}
C {devices/lab_pin.sym} 460 450 0 0 {name=l17 sig_type=std_logic lab=r5}
N 440 500 420 500 {lab=VSS}
C {devices/lab_pin.sym} 420 500 0 0 {name=l18 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 500 0 0 {name=RR6 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 530 720 550 {lab=r7}
C {devices/lab_pin.sym} 720 550 0 0 {name=l19 sig_type=std_logic lab=r7}
N 720 470 720 450 {lab=r6}
C {devices/lab_pin.sym} 720 450 0 0 {name=l20 sig_type=std_logic lab=r6}
N 700 500 680 500 {lab=VSS}
C {devices/lab_pin.sym} 680 500 0 0 {name=l21 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 500 0 0 {name=RR7 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 530 980 550 {lab=r8}
C {devices/lab_pin.sym} 980 550 0 0 {name=l22 sig_type=std_logic lab=r8}
N 980 470 980 450 {lab=r7}
C {devices/lab_pin.sym} 980 450 0 0 {name=l23 sig_type=std_logic lab=r7}
N 960 500 940 500 {lab=VSS}
C {devices/lab_pin.sym} 940 500 0 0 {name=l24 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 700 0 0 {name=RR8 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 730 200 750 {lab=r9}
C {devices/lab_pin.sym} 200 750 0 0 {name=l25 sig_type=std_logic lab=r9}
N 200 670 200 650 {lab=r8}
C {devices/lab_pin.sym} 200 650 0 0 {name=l26 sig_type=std_logic lab=r8}
N 180 700 160 700 {lab=VSS}
C {devices/lab_pin.sym} 160 700 0 0 {name=l27 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 700 0 0 {name=RR9 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 730 460 750 {lab=r10}
C {devices/lab_pin.sym} 460 750 0 0 {name=l28 sig_type=std_logic lab=r10}
N 460 670 460 650 {lab=r9}
C {devices/lab_pin.sym} 460 650 0 0 {name=l29 sig_type=std_logic lab=r9}
N 440 700 420 700 {lab=VSS}
C {devices/lab_pin.sym} 420 700 0 0 {name=l30 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 700 0 0 {name=RR10 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 730 720 750 {lab=r11}
C {devices/lab_pin.sym} 720 750 0 0 {name=l31 sig_type=std_logic lab=r11}
N 720 670 720 650 {lab=r10}
C {devices/lab_pin.sym} 720 650 0 0 {name=l32 sig_type=std_logic lab=r10}
N 700 700 680 700 {lab=VSS}
C {devices/lab_pin.sym} 680 700 0 0 {name=l33 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 700 0 0 {name=RR11 W=1u L=13.68u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 730 980 750 {lab=x}
C {devices/lab_pin.sym} 980 750 0 0 {name=l34 sig_type=std_logic lab=x}
N 980 670 980 650 {lab=r11}
C {devices/lab_pin.sym} 980 650 0 0 {name=l35 sig_type=std_logic lab=r11}
N 960 700 940 700 {lab=VSS}
C {devices/lab_pin.sym} 940 700 0 0 {name=l36 sig_type=std_logic lab=VSS}
C {cbank.sym} 200 900 0 0 {name=XC }
N 300 870 320 870 {lab=VSS}
C {devices/lab_pin.sym} 320 870 0 1 {name=l37 sig_type=std_logic lab=VSS}
N 300 890 320 890 {lab=x}
C {devices/lab_pin.sym} 320 890 0 1 {name=l38 sig_type=std_logic lab=x}
N 100 870 80 870 {lab=T0}
C {devices/lab_pin.sym} 80 870 0 0 {name=l39 sig_type=std_logic lab=T0}
N 100 890 80 890 {lab=T1}
C {devices/lab_pin.sym} 80 890 0 0 {name=l40 sig_type=std_logic lab=T1}
N 100 910 80 910 {lab=T2}
C {devices/lab_pin.sym} 80 910 0 0 {name=l41 sig_type=std_logic lab=T2}
N 100 930 80 930 {lab=T3}
C {devices/lab_pin.sym} 80 930 0 0 {name=l42 sig_type=std_logic lab=T3}
N 300 910 320 910 {lab=VSS}
C {devices/lab_pin.sym} 320 910 0 1 {name=l43 sig_type=std_logic lab=VSS}
C {inv_dig.sym} 460 900 0 0 {name=XEN }
N 360 880 340 880 {lab=EN}
C {devices/lab_pin.sym} 340 880 0 0 {name=l44 sig_type=std_logic lab=EN}
N 560 880 580 880 {lab=enb}
C {devices/lab_pin.sym} 580 880 0 1 {name=l45 sig_type=std_logic lab=enb}
N 560 900 580 900 {lab=VDD}
C {devices/lab_pin.sym} 580 900 0 1 {name=l46 sig_type=std_logic lab=VDD}
N 560 920 580 920 {lab=VSS}
C {devices/lab_pin.sym} 580 920 0 1 {name=l47 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 720 900 0 0 {name=MR L=0.28u W=20u nf=4 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 870 740 850 {lab=x}
C {devices/lab_pin.sym} 740 850 0 0 {name=l48 sig_type=std_logic lab=x}
N 700 900 680 900 {lab=enb}
C {devices/lab_pin.sym} 680 900 0 0 {name=l49 sig_type=std_logic lab=enb}
N 740 930 740 950 {lab=VSS}
C {devices/lab_pin.sym} 740 950 0 0 {name=l50 sig_type=std_logic lab=VSS}
N 740 900 760 900 {lab=VSS}
C {devices/lab_pin.sym} 760 900 0 1 {name=l51 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 1100 0 0 {name=RTA W=1u L=100u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 1130 200 1150 {lab=vth}
C {devices/lab_pin.sym} 200 1150 0 0 {name=l52 sig_type=std_logic lab=vth}
N 200 1070 200 1050 {lab=VDD}
C {devices/lab_pin.sym} 200 1050 0 0 {name=l53 sig_type=std_logic lab=VDD}
N 180 1100 160 1100 {lab=VSS}
C {devices/lab_pin.sym} 160 1100 0 0 {name=l54 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 1100 0 0 {name=RTB W=1u L=100u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 1130 460 1150 {lab=VSS}
C {devices/lab_pin.sym} 460 1150 0 0 {name=l55 sig_type=std_logic lab=VSS}
N 460 1070 460 1050 {lab=vth}
C {devices/lab_pin.sym} 460 1050 0 0 {name=l56 sig_type=std_logic lab=vth}
N 440 1100 420 1100 {lab=VSS}
C {devices/lab_pin.sym} 420 1100 0 0 {name=l57 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 720 1100 0 0 {name=CTH W=30e-6 L=30e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 720 1070 720 1050 {lab=vth}
C {devices/lab_pin.sym} 720 1050 0 0 {name=l58 sig_type=std_logic lab=vth}
N 720 1130 720 1150 {lab=VSS}
C {devices/lab_pin.sym} 720 1150 0 0 {name=l59 sig_type=std_logic lab=VSS}
C {sa_comp.sym} 980 1100 0 0 {name=XCMP }
N 880 1060 860 1060 {lab=x}
C {devices/lab_pin.sym} 860 1060 0 0 {name=l60 sig_type=std_logic lab=x}
N 880 1080 860 1080 {lab=vth}
C {devices/lab_pin.sym} 860 1080 0 0 {name=l61 sig_type=std_logic lab=vth}
N 880 1100 860 1100 {lab=vth}
C {devices/lab_pin.sym} 860 1100 0 0 {name=l62 sig_type=std_logic lab=vth}
N 880 1120 860 1120 {lab=vth}
C {devices/lab_pin.sym} 860 1120 0 0 {name=l63 sig_type=std_logic lab=vth}
N 880 1140 860 1140 {lab=CK}
C {devices/lab_pin.sym} 860 1140 0 0 {name=l64 sig_type=std_logic lab=CK}
N 1080 1060 1100 1060 {lab=OUT}
C {devices/lab_pin.sym} 1100 1060 0 1 {name=l65 sig_type=std_logic lab=OUT}
N 1080 1080 1100 1080 {lab=outb}
C {devices/lab_pin.sym} 1100 1080 0 1 {name=l66 sig_type=std_logic lab=outb}
N 1080 1100 1100 1100 {lab=VDD}
C {devices/lab_pin.sym} 1100 1100 0 1 {name=l67 sig_type=std_logic lab=VDD}
N 1080 1120 1100 1120 {lab=VSS}
C {devices/lab_pin.sym} 1100 1120 0 1 {name=l68 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1620 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
