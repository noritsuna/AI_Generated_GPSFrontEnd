v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {fully differential two-stage op amp (PMOS input, Miller), 1.6 mA} 100 80 0 0 0.6 0.6 {}
T {stage 1: PMOS pair (2 x 200 uA), self-biased NMOS load} 100 190 0 0 0.4 0.4 {layer=8}
T {stage 2: NMOS common source (mirror of ML x 2.67), Miller 1.2 pF + zero resistor} 100 590 0 0 0.4 0.4 {layer=8}
T {common mode: sense (2 x 50 kohm + 50 kohm to VDD), NMOS error pair, PMOS diode -> MP3 / MP4 (x 5)} 100 990 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=INP}
C {devices/ipin.sym} -100 330 0 0 {name=p1 lab=INN}
C {devices/ipin.sym} -100 360 0 0 {name=p2 lab=VCR}
C {devices/ipin.sym} -100 390 0 0 {name=p3 lab=PB}
C {devices/ipin.sym} -100 420 0 0 {name=p4 lab=NB}
C {devices/opin.sym} -100 450 0 0 {name=p5 lab=OUTP}
C {devices/opin.sym} -100 480 0 0 {name=p6 lab=OUTN}
C {devices/iopin.sym} -100 510 0 0 {name=p7 lab=VDD}
C {devices/iopin.sym} -100 540 0 0 {name=p8 lab=VSS}
C {symbols/pfet_03v3.sym} 200 300 0 0 {name=MT L=2u W=32u nf=4 m=8 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 220 330 220 350 {lab=t}
C {devices/lab_pin.sym} 220 350 0 0 {name=l1 sig_type=std_logic lab=t}
N 180 300 160 300 {lab=PB}
C {devices/lab_pin.sym} 160 300 0 0 {name=l2 sig_type=std_logic lab=PB}
N 220 270 220 250 {lab=VDD}
C {devices/lab_pin.sym} 220 250 0 0 {name=l3 sig_type=std_logic lab=VDD}
N 220 300 240 300 {lab=VDD}
C {devices/lab_pin.sym} 240 300 0 1 {name=l4 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 460 300 0 0 {name=M1 L=0.5u W=120u nf=12 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 480 330 480 350 {lab=x1}
C {devices/lab_pin.sym} 480 350 0 0 {name=l5 sig_type=std_logic lab=x1}
N 440 300 420 300 {lab=INP}
C {devices/lab_pin.sym} 420 300 0 0 {name=l6 sig_type=std_logic lab=INP}
N 480 270 480 250 {lab=t}
C {devices/lab_pin.sym} 480 250 0 0 {name=l7 sig_type=std_logic lab=t}
N 480 300 500 300 {lab=t}
C {devices/lab_pin.sym} 500 300 0 1 {name=l8 sig_type=std_logic lab=t}
C {symbols/pfet_03v3.sym} 720 300 0 0 {name=M2 L=0.5u W=120u nf=12 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 740 330 740 350 {lab=x2}
C {devices/lab_pin.sym} 740 350 0 0 {name=l9 sig_type=std_logic lab=x2}
N 700 300 680 300 {lab=INN}
C {devices/lab_pin.sym} 680 300 0 0 {name=l10 sig_type=std_logic lab=INN}
N 740 270 740 250 {lab=t}
C {devices/lab_pin.sym} 740 250 0 0 {name=l11 sig_type=std_logic lab=t}
N 740 300 760 300 {lab=t}
C {devices/lab_pin.sym} 760 300 0 1 {name=l12 sig_type=std_logic lab=t}
C {symbols/nfet_03v3.sym} 980 300 0 0 {name=ML1 L=0.5u W=24u nf=3 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1000 270 1000 250 {lab=x1}
C {devices/lab_pin.sym} 1000 250 0 0 {name=l13 sig_type=std_logic lab=x1}
N 960 300 940 300 {lab=ncm}
C {devices/lab_pin.sym} 940 300 0 0 {name=l14 sig_type=std_logic lab=ncm}
N 1000 330 1000 350 {lab=VSS}
C {devices/lab_pin.sym} 1000 350 0 0 {name=l15 sig_type=std_logic lab=VSS}
N 1000 300 1020 300 {lab=VSS}
C {devices/lab_pin.sym} 1020 300 0 1 {name=l16 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1240 300 0 0 {name=ML2 L=0.5u W=24u nf=3 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1260 270 1260 250 {lab=x2}
C {devices/lab_pin.sym} 1260 250 0 0 {name=l17 sig_type=std_logic lab=x2}
N 1220 300 1200 300 {lab=ncm}
C {devices/lab_pin.sym} 1200 300 0 0 {name=l18 sig_type=std_logic lab=ncm}
N 1260 330 1260 350 {lab=VSS}
C {devices/lab_pin.sym} 1260 350 0 0 {name=l19 sig_type=std_logic lab=VSS}
N 1260 300 1280 300 {lab=VSS}
C {devices/lab_pin.sym} 1280 300 0 1 {name=l20 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 1500 300 0 0 {name=RL1 W=1u L=100u model=ppolyf_u_1k spiceprefix=X m=1}
N 1500 330 1500 350 {lab=ncm}
C {devices/lab_pin.sym} 1500 350 0 0 {name=l21 sig_type=std_logic lab=ncm}
N 1500 270 1500 250 {lab=x1}
C {devices/lab_pin.sym} 1500 250 0 0 {name=l22 sig_type=std_logic lab=x1}
N 1480 300 1460 300 {lab=VSS}
C {devices/lab_pin.sym} 1460 300 0 0 {name=l23 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 500 0 0 {name=RL2 W=1u L=100u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 530 200 550 {lab=ncm}
C {devices/lab_pin.sym} 200 550 0 0 {name=l24 sig_type=std_logic lab=ncm}
N 200 470 200 450 {lab=x2}
C {devices/lab_pin.sym} 200 450 0 0 {name=l25 sig_type=std_logic lab=x2}
N 180 500 160 500 {lab=VSS}
C {devices/lab_pin.sym} 160 500 0 0 {name=l26 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 200 700 0 0 {name=M3 L=0.5u W=64u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 670 220 650 {lab=OUTP}
C {devices/lab_pin.sym} 220 650 0 0 {name=l27 sig_type=std_logic lab=OUTP}
N 180 700 160 700 {lab=x1}
C {devices/lab_pin.sym} 160 700 0 0 {name=l28 sig_type=std_logic lab=x1}
N 220 730 220 750 {lab=VSS}
C {devices/lab_pin.sym} 220 750 0 0 {name=l29 sig_type=std_logic lab=VSS}
N 220 700 240 700 {lab=VSS}
C {devices/lab_pin.sym} 240 700 0 1 {name=l30 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 460 700 0 0 {name=M4 L=0.5u W=64u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 670 480 650 {lab=OUTN}
C {devices/lab_pin.sym} 480 650 0 0 {name=l31 sig_type=std_logic lab=OUTN}
N 440 700 420 700 {lab=x2}
C {devices/lab_pin.sym} 420 700 0 0 {name=l32 sig_type=std_logic lab=x2}
N 480 730 480 750 {lab=VSS}
C {devices/lab_pin.sym} 480 750 0 0 {name=l33 sig_type=std_logic lab=VSS}
N 480 700 500 700 {lab=VSS}
C {devices/lab_pin.sym} 500 700 0 1 {name=l34 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 720 700 0 0 {name=MP3 L=1u W=80u nf=10 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 740 730 740 750 {lab=OUTP}
C {devices/lab_pin.sym} 740 750 0 0 {name=l35 sig_type=std_logic lab=OUTP}
N 700 700 680 700 {lab=pcm}
C {devices/lab_pin.sym} 680 700 0 0 {name=l36 sig_type=std_logic lab=pcm}
N 740 670 740 650 {lab=VDD}
C {devices/lab_pin.sym} 740 650 0 0 {name=l37 sig_type=std_logic lab=VDD}
N 740 700 760 700 {lab=VDD}
C {devices/lab_pin.sym} 760 700 0 1 {name=l38 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 980 700 0 0 {name=MP4 L=1u W=80u nf=10 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1000 730 1000 750 {lab=OUTN}
C {devices/lab_pin.sym} 1000 750 0 0 {name=l39 sig_type=std_logic lab=OUTN}
N 960 700 940 700 {lab=pcm}
C {devices/lab_pin.sym} 940 700 0 0 {name=l40 sig_type=std_logic lab=pcm}
N 1000 670 1000 650 {lab=VDD}
C {devices/lab_pin.sym} 1000 650 0 0 {name=l41 sig_type=std_logic lab=VDD}
N 1000 700 1020 700 {lab=VDD}
C {devices/lab_pin.sym} 1020 700 0 1 {name=l42 sig_type=std_logic lab=VDD}
C {symbols/cap_mim_2f0fF.sym} 1240 700 0 0 {name=CC1 W=24.5e-6 L=24.5e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 1240 670 1240 650 {lab=OUTP}
C {devices/lab_pin.sym} 1240 650 0 0 {name=l43 sig_type=std_logic lab=OUTP}
N 1240 730 1240 750 {lab=z1}
C {devices/lab_pin.sym} 1240 750 0 0 {name=l44 sig_type=std_logic lab=z1}
C {symbols/cap_mim_2f0fF.sym} 1500 700 0 0 {name=CC2 W=24.5e-6 L=24.5e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 1500 670 1500 650 {lab=OUTN}
C {devices/lab_pin.sym} 1500 650 0 0 {name=l45 sig_type=std_logic lab=OUTN}
N 1500 730 1500 750 {lab=z2}
C {devices/lab_pin.sym} 1500 750 0 0 {name=l46 sig_type=std_logic lab=z2}
C {symbols/ppolyf_u_1k.sym} 200 900 0 0 {name=RZ1 W=4u L=1u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 930 200 950 {lab=x1}
C {devices/lab_pin.sym} 200 950 0 0 {name=l47 sig_type=std_logic lab=x1}
N 200 870 200 850 {lab=z1}
C {devices/lab_pin.sym} 200 850 0 0 {name=l48 sig_type=std_logic lab=z1}
N 180 900 160 900 {lab=VSS}
C {devices/lab_pin.sym} 160 900 0 0 {name=l49 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 900 0 0 {name=RZ2 W=4u L=1u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 930 460 950 {lab=x2}
C {devices/lab_pin.sym} 460 950 0 0 {name=l50 sig_type=std_logic lab=x2}
N 460 870 460 850 {lab=z2}
C {devices/lab_pin.sym} 460 850 0 0 {name=l51 sig_type=std_logic lab=z2}
N 440 900 420 900 {lab=VSS}
C {devices/lab_pin.sym} 420 900 0 0 {name=l52 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 1100 0 0 {name=RS1 W=1u L=50u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 1130 200 1150 {lab=cms}
C {devices/lab_pin.sym} 200 1150 0 0 {name=l53 sig_type=std_logic lab=cms}
N 200 1070 200 1050 {lab=OUTP}
C {devices/lab_pin.sym} 200 1050 0 0 {name=l54 sig_type=std_logic lab=OUTP}
N 180 1100 160 1100 {lab=VSS}
C {devices/lab_pin.sym} 160 1100 0 0 {name=l55 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 1100 0 0 {name=RS2 W=1u L=50u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 1130 460 1150 {lab=cms}
C {devices/lab_pin.sym} 460 1150 0 0 {name=l56 sig_type=std_logic lab=cms}
N 460 1070 460 1050 {lab=OUTN}
C {devices/lab_pin.sym} 460 1050 0 0 {name=l57 sig_type=std_logic lab=OUTN}
N 440 1100 420 1100 {lab=VSS}
C {devices/lab_pin.sym} 420 1100 0 0 {name=l58 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 1100 0 0 {name=RSU W=1u L=50u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 1130 720 1150 {lab=cms}
C {devices/lab_pin.sym} 720 1150 0 0 {name=l59 sig_type=std_logic lab=cms}
N 720 1070 720 1050 {lab=VDD}
C {devices/lab_pin.sym} 720 1050 0 0 {name=l60 sig_type=std_logic lab=VDD}
N 700 1100 680 1100 {lab=VSS}
C {devices/lab_pin.sym} 680 1100 0 0 {name=l61 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 980 1100 0 0 {name=MTC L=2u W=64u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1000 1070 1000 1050 {lab=tc}
C {devices/lab_pin.sym} 1000 1050 0 0 {name=l62 sig_type=std_logic lab=tc}
N 960 1100 940 1100 {lab=NB}
C {devices/lab_pin.sym} 940 1100 0 0 {name=l63 sig_type=std_logic lab=NB}
N 1000 1130 1000 1150 {lab=VSS}
C {devices/lab_pin.sym} 1000 1150 0 0 {name=l64 sig_type=std_logic lab=VSS}
N 1000 1100 1020 1100 {lab=VSS}
C {devices/lab_pin.sym} 1020 1100 0 1 {name=l65 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1240 1100 0 0 {name=MC1 L=0.5u W=20u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1260 1070 1260 1050 {lab=pcm}
C {devices/lab_pin.sym} 1260 1050 0 0 {name=l66 sig_type=std_logic lab=pcm}
N 1220 1100 1200 1100 {lab=VCR}
C {devices/lab_pin.sym} 1200 1100 0 0 {name=l67 sig_type=std_logic lab=VCR}
N 1260 1130 1260 1150 {lab=tc}
C {devices/lab_pin.sym} 1260 1150 0 0 {name=l68 sig_type=std_logic lab=tc}
N 1260 1100 1280 1100 {lab=VSS}
C {devices/lab_pin.sym} 1280 1100 0 1 {name=l69 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1500 1100 0 0 {name=MC2 L=0.5u W=20u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 1070 1520 1050 {lab=VDD}
C {devices/lab_pin.sym} 1520 1050 0 0 {name=l70 sig_type=std_logic lab=VDD}
N 1480 1100 1460 1100 {lab=cms}
C {devices/lab_pin.sym} 1460 1100 0 0 {name=l71 sig_type=std_logic lab=cms}
N 1520 1130 1520 1150 {lab=tc}
C {devices/lab_pin.sym} 1520 1150 0 0 {name=l72 sig_type=std_logic lab=tc}
N 1520 1100 1540 1100 {lab=VSS}
C {devices/lab_pin.sym} 1540 1100 0 1 {name=l73 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 200 1300 0 0 {name=MPD L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 220 1330 220 1350 {lab=pcm}
C {devices/lab_pin.sym} 220 1350 0 0 {name=l74 sig_type=std_logic lab=pcm}
N 180 1300 160 1300 {lab=pcm}
C {devices/lab_pin.sym} 160 1300 0 0 {name=l75 sig_type=std_logic lab=pcm}
N 220 1270 220 1250 {lab=VDD}
C {devices/lab_pin.sym} 220 1250 0 0 {name=l76 sig_type=std_logic lab=VDD}
N 220 1300 240 1300 {lab=VDD}
C {devices/lab_pin.sym} 240 1300 0 1 {name=l77 sig_type=std_logic lab=VDD}
C {devices/title.sym} 160 1800 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
