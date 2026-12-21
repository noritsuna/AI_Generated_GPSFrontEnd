v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {VCTRL window comparators (band selection): HI > 0.712 VDD, LO < 0.27 VDD, hysteresis 45 mV} 100 80 0 0 0.6 0.6 {}
T {threshold string (112 kohm, 30 uA) with the hysteresis switches} 100 190 0 0 0.4 0.4 {layer=8}
T {HI comparator: NMOS input, PMOS second stage} 100 590 0 0 0.4 0.4 {layer=8}
T {LO comparator: PMOS input (bias mirrored from NB), NMOS second stage} 100 990 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=IN}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=NB}
C {devices/opin.sym} -100 360 0 0 {name=p2 lab=HI}
C {devices/opin.sym} -100 390 0 0 {name=p3 lab=LO}
C {devices/iopin.sym} -100 420 0 0 {name=p4 lab=VDD}
C {devices/iopin.sym} -100 450 0 0 {name=p5 lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 300 0 0 {name=R1 W=1u L=28.8u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 330 200 350 {lab=th}
C {devices/lab_pin.sym} 200 350 0 0 {name=l1 sig_type=std_logic lab=th}
N 200 270 200 250 {lab=VDD}
C {devices/lab_pin.sym} 200 250 0 0 {name=l2 sig_type=std_logic lab=VDD}
N 180 300 160 300 {lab=VSS}
C {devices/lab_pin.sym} 160 300 0 0 {name=l3 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 300 0 0 {name=R2 W=1u L=44.2u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 330 460 350 {lab=tl}
C {devices/lab_pin.sym} 460 350 0 0 {name=l4 sig_type=std_logic lab=tl}
N 460 270 460 250 {lab=th}
C {devices/lab_pin.sym} 460 250 0 0 {name=l5 sig_type=std_logic lab=th}
N 440 300 420 300 {lab=VSS}
C {devices/lab_pin.sym} 420 300 0 0 {name=l6 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 300 0 0 {name=R3 W=1u L=22.3u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 330 720 350 {lab=ha}
C {devices/lab_pin.sym} 720 350 0 0 {name=l7 sig_type=std_logic lab=ha}
N 720 270 720 250 {lab=tl}
C {devices/lab_pin.sym} 720 250 0 0 {name=l8 sig_type=std_logic lab=tl}
N 700 300 680 300 {lab=VSS}
C {devices/lab_pin.sym} 680 300 0 0 {name=l9 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 300 0 0 {name=RHA W=1u L=4.7u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 330 980 350 {lab=hb}
C {devices/lab_pin.sym} 980 350 0 0 {name=l10 sig_type=std_logic lab=hb}
N 980 270 980 250 {lab=ha}
C {devices/lab_pin.sym} 980 250 0 0 {name=l11 sig_type=std_logic lab=ha}
N 960 300 940 300 {lab=VSS}
C {devices/lab_pin.sym} 940 300 0 0 {name=l12 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 1240 300 0 0 {name=RHB W=1u L=1.9u model=ppolyf_u_1k spiceprefix=X m=1}
N 1240 330 1240 350 {lab=VSS}
C {devices/lab_pin.sym} 1240 350 0 0 {name=l13 sig_type=std_logic lab=VSS}
N 1240 270 1240 250 {lab=hb}
C {devices/lab_pin.sym} 1240 250 0 0 {name=l14 sig_type=std_logic lab=hb}
N 1220 300 1200 300 {lab=VSS}
C {devices/lab_pin.sym} 1200 300 0 0 {name=l15 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1500 300 0 0 {name=MHA L=0.5u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 270 1520 250 {lab=ha}
C {devices/lab_pin.sym} 1520 250 0 0 {name=l16 sig_type=std_logic lab=ha}
N 1480 300 1460 300 {lab=HI}
C {devices/lab_pin.sym} 1460 300 0 0 {name=l17 sig_type=std_logic lab=HI}
N 1520 330 1520 350 {lab=hb}
C {devices/lab_pin.sym} 1520 350 0 0 {name=l18 sig_type=std_logic lab=hb}
N 1520 300 1540 300 {lab=VSS}
C {devices/lab_pin.sym} 1540 300 0 1 {name=l19 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 200 500 0 0 {name=MHB L=0.5u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 470 220 450 {lab=hb}
C {devices/lab_pin.sym} 220 450 0 0 {name=l20 sig_type=std_logic lab=hb}
N 180 500 160 500 {lab=lob}
C {devices/lab_pin.sym} 160 500 0 0 {name=l21 sig_type=std_logic lab=lob}
N 220 530 220 550 {lab=VSS}
C {devices/lab_pin.sym} 220 550 0 0 {name=l22 sig_type=std_logic lab=VSS}
N 220 500 240 500 {lab=VSS}
C {devices/lab_pin.sym} 240 500 0 1 {name=l23 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 460 500 0 0 {name=CTH W=15e-6 L=15e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 460 470 460 450 {lab=th}
C {devices/lab_pin.sym} 460 450 0 0 {name=l24 sig_type=std_logic lab=th}
N 460 530 460 550 {lab=VSS}
C {devices/lab_pin.sym} 460 550 0 0 {name=l25 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 720 500 0 0 {name=CTL W=15e-6 L=15e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 720 470 720 450 {lab=tl}
C {devices/lab_pin.sym} 720 450 0 0 {name=l26 sig_type=std_logic lab=tl}
N 720 530 720 550 {lab=VSS}
C {devices/lab_pin.sym} 720 550 0 0 {name=l27 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 200 700 0 0 {name=MT1 L=2u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 670 220 650 {lab=t1}
C {devices/lab_pin.sym} 220 650 0 0 {name=l28 sig_type=std_logic lab=t1}
N 180 700 160 700 {lab=NB}
C {devices/lab_pin.sym} 160 700 0 0 {name=l29 sig_type=std_logic lab=NB}
N 220 730 220 750 {lab=VSS}
C {devices/lab_pin.sym} 220 750 0 0 {name=l30 sig_type=std_logic lab=VSS}
N 220 700 240 700 {lab=VSS}
C {devices/lab_pin.sym} 240 700 0 1 {name=l31 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 460 700 0 0 {name=M1A L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 670 480 650 {lab=x1}
C {devices/lab_pin.sym} 480 650 0 0 {name=l32 sig_type=std_logic lab=x1}
N 440 700 420 700 {lab=th}
C {devices/lab_pin.sym} 420 700 0 0 {name=l33 sig_type=std_logic lab=th}
N 480 730 480 750 {lab=t1}
C {devices/lab_pin.sym} 480 750 0 0 {name=l34 sig_type=std_logic lab=t1}
N 480 700 500 700 {lab=VSS}
C {devices/lab_pin.sym} 500 700 0 1 {name=l35 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 720 700 0 0 {name=M1B L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 670 740 650 {lab=y1}
C {devices/lab_pin.sym} 740 650 0 0 {name=l36 sig_type=std_logic lab=y1}
N 700 700 680 700 {lab=IN}
C {devices/lab_pin.sym} 680 700 0 0 {name=l37 sig_type=std_logic lab=IN}
N 740 730 740 750 {lab=t1}
C {devices/lab_pin.sym} 740 750 0 0 {name=l38 sig_type=std_logic lab=t1}
N 740 700 760 700 {lab=VSS}
C {devices/lab_pin.sym} 760 700 0 1 {name=l39 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 980 700 0 0 {name=MP1A L=2u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1000 730 1000 750 {lab=x1}
C {devices/lab_pin.sym} 1000 750 0 0 {name=l40 sig_type=std_logic lab=x1}
N 960 700 940 700 {lab=x1}
C {devices/lab_pin.sym} 940 700 0 0 {name=l41 sig_type=std_logic lab=x1}
N 1000 670 1000 650 {lab=VDD}
C {devices/lab_pin.sym} 1000 650 0 0 {name=l42 sig_type=std_logic lab=VDD}
N 1000 700 1020 700 {lab=VDD}
C {devices/lab_pin.sym} 1020 700 0 1 {name=l43 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 1240 700 0 0 {name=MP1B L=2u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1260 730 1260 750 {lab=y1}
C {devices/lab_pin.sym} 1260 750 0 0 {name=l44 sig_type=std_logic lab=y1}
N 1220 700 1200 700 {lab=x1}
C {devices/lab_pin.sym} 1200 700 0 0 {name=l45 sig_type=std_logic lab=x1}
N 1260 670 1260 650 {lab=VDD}
C {devices/lab_pin.sym} 1260 650 0 0 {name=l46 sig_type=std_logic lab=VDD}
N 1260 700 1280 700 {lab=VDD}
C {devices/lab_pin.sym} 1280 700 0 1 {name=l47 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 1500 700 0 0 {name=MP1C L=0.5u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1520 730 1520 750 {lab=z1}
C {devices/lab_pin.sym} 1520 750 0 0 {name=l48 sig_type=std_logic lab=z1}
N 1480 700 1460 700 {lab=y1}
C {devices/lab_pin.sym} 1460 700 0 0 {name=l49 sig_type=std_logic lab=y1}
N 1520 670 1520 650 {lab=VDD}
C {devices/lab_pin.sym} 1520 650 0 0 {name=l50 sig_type=std_logic lab=VDD}
N 1520 700 1540 700 {lab=VDD}
C {devices/lab_pin.sym} 1540 700 0 1 {name=l51 sig_type=std_logic lab=VDD}
C {symbols/nfet_03v3.sym} 200 900 0 0 {name=MT1C L=2u W=4u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 870 220 850 {lab=z1}
C {devices/lab_pin.sym} 220 850 0 0 {name=l52 sig_type=std_logic lab=z1}
N 180 900 160 900 {lab=NB}
C {devices/lab_pin.sym} 160 900 0 0 {name=l53 sig_type=std_logic lab=NB}
N 220 930 220 950 {lab=VSS}
C {devices/lab_pin.sym} 220 950 0 0 {name=l54 sig_type=std_logic lab=VSS}
N 220 900 240 900 {lab=VSS}
C {devices/lab_pin.sym} 240 900 0 1 {name=l55 sig_type=std_logic lab=VSS}
C {inv_dig.sym} 460 900 0 0 {name=XH1 }
N 360 880 340 880 {lab=z1}
C {devices/lab_pin.sym} 340 880 0 0 {name=l56 sig_type=std_logic lab=z1}
N 560 880 580 880 {lab=hib}
C {devices/lab_pin.sym} 580 880 0 1 {name=l57 sig_type=std_logic lab=hib}
N 560 900 580 900 {lab=VDD}
C {devices/lab_pin.sym} 580 900 0 1 {name=l58 sig_type=std_logic lab=VDD}
N 560 920 580 920 {lab=VSS}
C {devices/lab_pin.sym} 580 920 0 1 {name=l59 sig_type=std_logic lab=VSS}
C {inv_dig.sym} 720 900 0 0 {name=XH2 }
N 620 880 600 880 {lab=hib}
C {devices/lab_pin.sym} 600 880 0 0 {name=l60 sig_type=std_logic lab=hib}
N 820 880 840 880 {lab=HI}
C {devices/lab_pin.sym} 840 880 0 1 {name=l61 sig_type=std_logic lab=HI}
N 820 900 840 900 {lab=VDD}
C {devices/lab_pin.sym} 840 900 0 1 {name=l62 sig_type=std_logic lab=VDD}
N 820 920 840 920 {lab=VSS}
C {devices/lab_pin.sym} 840 920 0 1 {name=l63 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 200 1100 0 0 {name=MTM L=2u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 1070 220 1050 {lab=pbl}
C {devices/lab_pin.sym} 220 1050 0 0 {name=l64 sig_type=std_logic lab=pbl}
N 180 1100 160 1100 {lab=NB}
C {devices/lab_pin.sym} 160 1100 0 0 {name=l65 sig_type=std_logic lab=NB}
N 220 1130 220 1150 {lab=VSS}
C {devices/lab_pin.sym} 220 1150 0 0 {name=l66 sig_type=std_logic lab=VSS}
N 220 1100 240 1100 {lab=VSS}
C {devices/lab_pin.sym} 240 1100 0 1 {name=l67 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 460 1100 0 0 {name=MPM L=2u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 480 1130 480 1150 {lab=pbl}
C {devices/lab_pin.sym} 480 1150 0 0 {name=l68 sig_type=std_logic lab=pbl}
N 440 1100 420 1100 {lab=pbl}
C {devices/lab_pin.sym} 420 1100 0 0 {name=l69 sig_type=std_logic lab=pbl}
N 480 1070 480 1050 {lab=VDD}
C {devices/lab_pin.sym} 480 1050 0 0 {name=l70 sig_type=std_logic lab=VDD}
N 480 1100 500 1100 {lab=VDD}
C {devices/lab_pin.sym} 500 1100 0 1 {name=l71 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 720 1100 0 0 {name=MT2 L=2u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 740 1130 740 1150 {lab=t2}
C {devices/lab_pin.sym} 740 1150 0 0 {name=l72 sig_type=std_logic lab=t2}
N 700 1100 680 1100 {lab=pbl}
C {devices/lab_pin.sym} 680 1100 0 0 {name=l73 sig_type=std_logic lab=pbl}
N 740 1070 740 1050 {lab=VDD}
C {devices/lab_pin.sym} 740 1050 0 0 {name=l74 sig_type=std_logic lab=VDD}
N 740 1100 760 1100 {lab=VDD}
C {devices/lab_pin.sym} 760 1100 0 1 {name=l75 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 980 1100 0 0 {name=M2A L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1000 1130 1000 1150 {lab=x2}
C {devices/lab_pin.sym} 1000 1150 0 0 {name=l76 sig_type=std_logic lab=x2}
N 960 1100 940 1100 {lab=IN}
C {devices/lab_pin.sym} 940 1100 0 0 {name=l77 sig_type=std_logic lab=IN}
N 1000 1070 1000 1050 {lab=t2}
C {devices/lab_pin.sym} 1000 1050 0 0 {name=l78 sig_type=std_logic lab=t2}
N 1000 1100 1020 1100 {lab=t2}
C {devices/lab_pin.sym} 1020 1100 0 1 {name=l79 sig_type=std_logic lab=t2}
C {symbols/pfet_03v3.sym} 1240 1100 0 0 {name=M2B L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1260 1130 1260 1150 {lab=y2}
C {devices/lab_pin.sym} 1260 1150 0 0 {name=l80 sig_type=std_logic lab=y2}
N 1220 1100 1200 1100 {lab=tl}
C {devices/lab_pin.sym} 1200 1100 0 0 {name=l81 sig_type=std_logic lab=tl}
N 1260 1070 1260 1050 {lab=t2}
C {devices/lab_pin.sym} 1260 1050 0 0 {name=l82 sig_type=std_logic lab=t2}
N 1260 1100 1280 1100 {lab=t2}
C {devices/lab_pin.sym} 1280 1100 0 1 {name=l83 sig_type=std_logic lab=t2}
C {symbols/nfet_03v3.sym} 1500 1100 0 0 {name=MN2A L=2u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 1070 1520 1050 {lab=x2}
C {devices/lab_pin.sym} 1520 1050 0 0 {name=l84 sig_type=std_logic lab=x2}
N 1480 1100 1460 1100 {lab=x2}
C {devices/lab_pin.sym} 1460 1100 0 0 {name=l85 sig_type=std_logic lab=x2}
N 1520 1130 1520 1150 {lab=VSS}
C {devices/lab_pin.sym} 1520 1150 0 0 {name=l86 sig_type=std_logic lab=VSS}
N 1520 1100 1540 1100 {lab=VSS}
C {devices/lab_pin.sym} 1540 1100 0 1 {name=l87 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 200 1300 0 0 {name=MN2B L=2u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 1270 220 1250 {lab=y2}
C {devices/lab_pin.sym} 220 1250 0 0 {name=l88 sig_type=std_logic lab=y2}
N 180 1300 160 1300 {lab=x2}
C {devices/lab_pin.sym} 160 1300 0 0 {name=l89 sig_type=std_logic lab=x2}
N 220 1330 220 1350 {lab=VSS}
C {devices/lab_pin.sym} 220 1350 0 0 {name=l90 sig_type=std_logic lab=VSS}
N 220 1300 240 1300 {lab=VSS}
C {devices/lab_pin.sym} 240 1300 0 1 {name=l91 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 460 1300 0 0 {name=MN2C L=0.5u W=8u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 1270 480 1250 {lab=z2}
C {devices/lab_pin.sym} 480 1250 0 0 {name=l92 sig_type=std_logic lab=z2}
N 440 1300 420 1300 {lab=y2}
C {devices/lab_pin.sym} 420 1300 0 0 {name=l93 sig_type=std_logic lab=y2}
N 480 1330 480 1350 {lab=VSS}
C {devices/lab_pin.sym} 480 1350 0 0 {name=l94 sig_type=std_logic lab=VSS}
N 480 1300 500 1300 {lab=VSS}
C {devices/lab_pin.sym} 500 1300 0 1 {name=l95 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 720 1300 0 0 {name=MT2C L=2u W=4u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 740 1330 740 1350 {lab=z2}
C {devices/lab_pin.sym} 740 1350 0 0 {name=l96 sig_type=std_logic lab=z2}
N 700 1300 680 1300 {lab=pbl}
C {devices/lab_pin.sym} 680 1300 0 0 {name=l97 sig_type=std_logic lab=pbl}
N 740 1270 740 1250 {lab=VDD}
C {devices/lab_pin.sym} 740 1250 0 0 {name=l98 sig_type=std_logic lab=VDD}
N 740 1300 760 1300 {lab=VDD}
C {devices/lab_pin.sym} 760 1300 0 1 {name=l99 sig_type=std_logic lab=VDD}
C {inv_dig.sym} 980 1300 0 0 {name=XL1 }
N 880 1280 860 1280 {lab=z2}
C {devices/lab_pin.sym} 860 1280 0 0 {name=l100 sig_type=std_logic lab=z2}
N 1080 1280 1100 1280 {lab=lob}
C {devices/lab_pin.sym} 1100 1280 0 1 {name=l101 sig_type=std_logic lab=lob}
N 1080 1300 1100 1300 {lab=VDD}
C {devices/lab_pin.sym} 1100 1300 0 1 {name=l102 sig_type=std_logic lab=VDD}
N 1080 1320 1100 1320 {lab=VSS}
C {devices/lab_pin.sym} 1100 1320 0 1 {name=l103 sig_type=std_logic lab=VSS}
C {inv_dig.sym} 1240 1300 0 0 {name=XL2 }
N 1140 1280 1120 1280 {lab=lob}
C {devices/lab_pin.sym} 1120 1280 0 0 {name=l104 sig_type=std_logic lab=lob}
N 1340 1280 1360 1280 {lab=LO}
C {devices/lab_pin.sym} 1360 1280 0 1 {name=l105 sig_type=std_logic lab=LO}
N 1340 1300 1360 1300 {lab=VDD}
C {devices/lab_pin.sym} 1360 1300 0 1 {name=l106 sig_type=std_logic lab=VDD}
N 1340 1320 1360 1320 {lab=VSS}
C {devices/lab_pin.sym} 1360 1320 0 1 {name=l107 sig_type=std_logic lab=VSS}
C {devices/title.sym} 160 1800 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
