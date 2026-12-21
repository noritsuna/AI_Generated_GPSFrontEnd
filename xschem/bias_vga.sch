v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}

T {VGA tail bias: gm x R = constant, and the common-mode sources for it} 100 80 0 0 0.6 0.6 {}
T {constant-gm x R core (VGA pair device), start-up} 100 190 0 0 0.4 0.4 {layer=8}
T {NBV: half the core current into a 20u / 2u diode} 100 590 0 0 0.4 0.4 {layer=8}
T {replica of a stage half (1/8) and the level reference 0.36 VDD} 100 790 0 0 0.4 0.4 {layer=8}
T {OTA (NMOS input, 50 uA from NB): PCM so that the replica output = 0.36 VDD} 100 1190 0 0 0.4 0.4 {layer=8}
C {devices/ipin.sym} -100 300 0 0 {name=p0 lab=NB}
C {devices/opin.sym} -100 330 0 0 {name=p1 lab=NBV}
C {devices/opin.sym} -100 360 0 0 {name=p2 lab=PCM}
C {devices/iopin.sym} -100 390 0 0 {name=p3 lab=VDD}
C {devices/iopin.sym} -100 420 0 0 {name=p4 lab=VSS}
C {symbols/pfet_03v3.sym} 200 300 0 0 {name=MPA L=2u W=32u nf=4 m=2 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 220 330 220 350 {lab=a2}
C {devices/lab_pin.sym} 220 350 0 0 {name=l1 sig_type=std_logic lab=a2}
N 180 300 160 300 {lab=pg}
C {devices/lab_pin.sym} 160 300 0 0 {name=l2 sig_type=std_logic lab=pg}
N 220 270 220 250 {lab=VDD}
C {devices/lab_pin.sym} 220 250 0 0 {name=l3 sig_type=std_logic lab=VDD}
N 220 300 240 300 {lab=VDD}
C {devices/lab_pin.sym} 240 300 0 1 {name=l4 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 460 300 0 0 {name=MPB L=2u W=32u nf=4 m=2 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 480 330 480 350 {lab=pg}
C {devices/lab_pin.sym} 480 350 0 0 {name=l5 sig_type=std_logic lab=pg}
N 440 300 420 300 {lab=pg}
C {devices/lab_pin.sym} 420 300 0 0 {name=l6 sig_type=std_logic lab=pg}
N 480 270 480 250 {lab=VDD}
C {devices/lab_pin.sym} 480 250 0 0 {name=l7 sig_type=std_logic lab=VDD}
N 480 300 500 300 {lab=VDD}
C {devices/lab_pin.sym} 500 300 0 1 {name=l8 sig_type=std_logic lab=VDD}
C {symbols/nfet_03v3.sym} 720 300 0 0 {name=MA2 L=0.28u W=40u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 270 740 250 {lab=a2}
C {devices/lab_pin.sym} 740 250 0 0 {name=l9 sig_type=std_logic lab=a2}
N 700 300 680 300 {lab=a2}
C {devices/lab_pin.sym} 680 300 0 0 {name=l10 sig_type=std_logic lab=a2}
N 740 330 740 350 {lab=a}
C {devices/lab_pin.sym} 740 350 0 0 {name=l11 sig_type=std_logic lab=a}
N 740 300 760 300 {lab=VSS}
C {devices/lab_pin.sym} 760 300 0 1 {name=l12 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 980 300 0 0 {name=MA L=0.28u W=40u nf=8 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1000 270 1000 250 {lab=a}
C {devices/lab_pin.sym} 1000 250 0 0 {name=l13 sig_type=std_logic lab=a}
N 960 300 940 300 {lab=a}
C {devices/lab_pin.sym} 940 300 0 0 {name=l14 sig_type=std_logic lab=a}
N 1000 330 1000 350 {lab=VSS}
C {devices/lab_pin.sym} 1000 350 0 0 {name=l15 sig_type=std_logic lab=VSS}
N 1000 300 1020 300 {lab=VSS}
C {devices/lab_pin.sym} 1020 300 0 1 {name=l16 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1240 300 0 0 {name=MCB L=0.28u W=40u nf=8 m=4 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1260 270 1260 250 {lab=pg}
C {devices/lab_pin.sym} 1260 250 0 0 {name=l17 sig_type=std_logic lab=pg}
N 1220 300 1200 300 {lab=a2}
C {devices/lab_pin.sym} 1200 300 0 0 {name=l18 sig_type=std_logic lab=a2}
N 1260 330 1260 350 {lab=b}
C {devices/lab_pin.sym} 1260 350 0 0 {name=l19 sig_type=std_logic lab=b}
N 1260 300 1280 300 {lab=VSS}
C {devices/lab_pin.sym} 1280 300 0 1 {name=l20 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1500 300 0 0 {name=MB L=0.28u W=40u nf=8 m=4 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 270 1520 250 {lab=b}
C {devices/lab_pin.sym} 1520 250 0 0 {name=l21 sig_type=std_logic lab=b}
N 1480 300 1460 300 {lab=a}
C {devices/lab_pin.sym} 1460 300 0 0 {name=l22 sig_type=std_logic lab=a}
N 1520 330 1520 350 {lab=r}
C {devices/lab_pin.sym} 1520 350 0 0 {name=l23 sig_type=std_logic lab=r}
N 1520 300 1540 300 {lab=VSS}
C {devices/lab_pin.sym} 1540 300 0 1 {name=l24 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 500 0 0 {name=RB W=1u L=2u model=ppolyf_u_1k spiceprefix=X m=3}
N 200 530 200 550 {lab=VSS}
C {devices/lab_pin.sym} 200 550 0 0 {name=l25 sig_type=std_logic lab=VSS}
N 200 470 200 450 {lab=r}
C {devices/lab_pin.sym} 200 450 0 0 {name=l26 sig_type=std_logic lab=r}
N 180 500 160 500 {lab=VSS}
C {devices/lab_pin.sym} 160 500 0 0 {name=l27 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 460 500 0 0 {name=MSP L=20u W=1u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 480 530 480 550 {lab=st}
C {devices/lab_pin.sym} 480 550 0 0 {name=l28 sig_type=std_logic lab=st}
N 440 500 420 500 {lab=VSS}
C {devices/lab_pin.sym} 420 500 0 0 {name=l29 sig_type=std_logic lab=VSS}
N 480 470 480 450 {lab=VDD}
C {devices/lab_pin.sym} 480 450 0 0 {name=l30 sig_type=std_logic lab=VDD}
N 480 500 500 500 {lab=VDD}
C {devices/lab_pin.sym} 500 500 0 1 {name=l31 sig_type=std_logic lab=VDD}
C {symbols/nfet_03v3.sym} 720 500 0 0 {name=MSN L=2u W=8u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 470 740 450 {lab=st}
C {devices/lab_pin.sym} 740 450 0 0 {name=l32 sig_type=std_logic lab=st}
N 700 500 680 500 {lab=NBV}
C {devices/lab_pin.sym} 680 500 0 0 {name=l33 sig_type=std_logic lab=NBV}
N 740 530 740 550 {lab=VSS}
C {devices/lab_pin.sym} 740 550 0 0 {name=l34 sig_type=std_logic lab=VSS}
N 740 500 760 500 {lab=VSS}
C {devices/lab_pin.sym} 760 500 0 1 {name=l35 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 980 500 0 0 {name=MSU L=1u W=1u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1000 470 1000 450 {lab=pg}
C {devices/lab_pin.sym} 1000 450 0 0 {name=l36 sig_type=std_logic lab=pg}
N 960 500 940 500 {lab=st}
C {devices/lab_pin.sym} 940 500 0 0 {name=l37 sig_type=std_logic lab=st}
N 1000 530 1000 550 {lab=VSS}
C {devices/lab_pin.sym} 1000 550 0 0 {name=l38 sig_type=std_logic lab=VSS}
N 1000 500 1020 500 {lab=VSS}
C {devices/lab_pin.sym} 1020 500 0 1 {name=l39 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 1240 500 0 0 {name=CPG W=20e-6 L=20e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 1240 470 1240 450 {lab=VDD}
C {devices/lab_pin.sym} 1240 450 0 0 {name=l40 sig_type=std_logic lab=VDD}
N 1240 530 1240 550 {lab=pg}
C {devices/lab_pin.sym} 1240 550 0 0 {name=l41 sig_type=std_logic lab=pg}
C {symbols/pfet_03v3.sym} 200 700 0 0 {name=MPN L=2u W=32u nf=4 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 220 730 220 750 {lab=NBV}
C {devices/lab_pin.sym} 220 750 0 0 {name=l42 sig_type=std_logic lab=NBV}
N 180 700 160 700 {lab=pg}
C {devices/lab_pin.sym} 160 700 0 0 {name=l43 sig_type=std_logic lab=pg}
N 220 670 220 650 {lab=VDD}
C {devices/lab_pin.sym} 220 650 0 0 {name=l44 sig_type=std_logic lab=VDD}
N 220 700 240 700 {lab=VDD}
C {devices/lab_pin.sym} 240 700 0 1 {name=l45 sig_type=std_logic lab=VDD}
C {symbols/nfet_03v3.sym} 460 700 0 0 {name=MND L=2u W=20u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 670 480 650 {lab=NBV}
C {devices/lab_pin.sym} 480 650 0 0 {name=l46 sig_type=std_logic lab=NBV}
N 440 700 420 700 {lab=NBV}
C {devices/lab_pin.sym} 420 700 0 0 {name=l47 sig_type=std_logic lab=NBV}
N 480 730 480 750 {lab=VSS}
C {devices/lab_pin.sym} 480 750 0 0 {name=l48 sig_type=std_logic lab=VSS}
N 480 700 500 700 {lab=VSS}
C {devices/lab_pin.sym} 500 700 0 1 {name=l49 sig_type=std_logic lab=VSS}
C {symbols/cap_mim_2f0fF.sym} 720 700 0 0 {name=CNB W=20e-6 L=20e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 720 670 720 650 {lab=NBV}
C {devices/lab_pin.sym} 720 650 0 0 {name=l50 sig_type=std_logic lab=NBV}
N 720 730 720 750 {lab=VSS}
C {devices/lab_pin.sym} 720 750 0 0 {name=l51 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 900 0 0 {name=RCA W=1u L=34u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 930 200 950 {lab=vcm}
C {devices/lab_pin.sym} 200 950 0 0 {name=l52 sig_type=std_logic lab=vcm}
N 200 870 200 850 {lab=VDD}
C {devices/lab_pin.sym} 200 850 0 0 {name=l53 sig_type=std_logic lab=VDD}
N 180 900 160 900 {lab=VSS}
C {devices/lab_pin.sym} 160 900 0 0 {name=l54 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 900 0 0 {name=RCB W=1u L=25u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 930 460 950 {lab=VSS}
C {devices/lab_pin.sym} 460 950 0 0 {name=l55 sig_type=std_logic lab=VSS}
N 460 870 460 850 {lab=vcm}
C {devices/lab_pin.sym} 460 850 0 0 {name=l56 sig_type=std_logic lab=vcm}
N 440 900 420 900 {lab=VSS}
C {devices/lab_pin.sym} 420 900 0 0 {name=l57 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 720 900 0 0 {name=RVA W=1u L=64u model=ppolyf_u_1k spiceprefix=X m=1}
N 720 930 720 950 {lab=vref}
C {devices/lab_pin.sym} 720 950 0 0 {name=l58 sig_type=std_logic lab=vref}
N 720 870 720 850 {lab=VDD}
C {devices/lab_pin.sym} 720 850 0 0 {name=l59 sig_type=std_logic lab=VDD}
N 700 900 680 900 {lab=VSS}
C {devices/lab_pin.sym} 680 900 0 0 {name=l60 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 980 900 0 0 {name=RVB W=1u L=36u model=ppolyf_u_1k spiceprefix=X m=1}
N 980 930 980 950 {lab=VSS}
C {devices/lab_pin.sym} 980 950 0 0 {name=l61 sig_type=std_logic lab=VSS}
N 980 870 980 850 {lab=vref}
C {devices/lab_pin.sym} 980 850 0 0 {name=l62 sig_type=std_logic lab=vref}
N 960 900 940 900 {lab=VSS}
C {devices/lab_pin.sym} 940 900 0 0 {name=l63 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1240 900 0 0 {name=MRT L=2u W=40u nf=4 m=7 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1260 870 1260 850 {lab=rs}
C {devices/lab_pin.sym} 1260 850 0 0 {name=l64 sig_type=std_logic lab=rs}
N 1220 900 1200 900 {lab=NBV}
C {devices/lab_pin.sym} 1200 900 0 0 {name=l65 sig_type=std_logic lab=NBV}
N 1260 930 1260 950 {lab=VSS}
C {devices/lab_pin.sym} 1260 950 0 0 {name=l66 sig_type=std_logic lab=VSS}
N 1260 900 1280 900 {lab=VSS}
C {devices/lab_pin.sym} 1280 900 0 1 {name=l67 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 1500 900 0 0 {name=MRP L=0.28u W=40u nf=8 m=7 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 1520 870 1520 850 {lab=ro}
C {devices/lab_pin.sym} 1520 850 0 0 {name=l68 sig_type=std_logic lab=ro}
N 1480 900 1460 900 {lab=vcm}
C {devices/lab_pin.sym} 1460 900 0 0 {name=l69 sig_type=std_logic lab=vcm}
N 1520 930 1520 950 {lab=rs}
C {devices/lab_pin.sym} 1520 950 0 0 {name=l70 sig_type=std_logic lab=rs}
N 1520 900 1540 900 {lab=VSS}
C {devices/lab_pin.sym} 1540 900 0 1 {name=l71 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 200 1100 0 0 {name=RRL0 W=1u L=2u model=ppolyf_u_1k spiceprefix=X m=1}
N 200 1130 200 1150 {lab=rl1}
C {devices/lab_pin.sym} 200 1150 0 0 {name=l72 sig_type=std_logic lab=rl1}
N 200 1070 200 1050 {lab=VDD}
C {devices/lab_pin.sym} 200 1050 0 0 {name=l73 sig_type=std_logic lab=VDD}
N 180 1100 160 1100 {lab=VSS}
C {devices/lab_pin.sym} 160 1100 0 0 {name=l74 sig_type=std_logic lab=VSS}
C {symbols/ppolyf_u_1k.sym} 460 1100 0 0 {name=RRL1 W=1u L=2u model=ppolyf_u_1k spiceprefix=X m=1}
N 460 1130 460 1150 {lab=ro}
C {devices/lab_pin.sym} 460 1150 0 0 {name=l75 sig_type=std_logic lab=ro}
N 460 1070 460 1050 {lab=rl1}
C {devices/lab_pin.sym} 460 1050 0 0 {name=l76 sig_type=std_logic lab=rl1}
N 440 1100 420 1100 {lab=VSS}
C {devices/lab_pin.sym} 420 1100 0 0 {name=l77 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 720 1100 0 0 {name=MRC L=1.5u W=5u nf=1 m=8 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 740 1130 740 1150 {lab=ro}
C {devices/lab_pin.sym} 740 1150 0 0 {name=l78 sig_type=std_logic lab=ro}
N 700 1100 680 1100 {lab=PCM}
C {devices/lab_pin.sym} 680 1100 0 0 {name=l79 sig_type=std_logic lab=PCM}
N 740 1070 740 1050 {lab=VDD}
C {devices/lab_pin.sym} 740 1050 0 0 {name=l80 sig_type=std_logic lab=VDD}
N 740 1100 760 1100 {lab=VDD}
C {devices/lab_pin.sym} 760 1100 0 1 {name=l81 sig_type=std_logic lab=VDD}
C {symbols/nfet_03v3.sym} 200 1300 0 0 {name=MOT L=2u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 220 1270 220 1250 {lab=ot}
C {devices/lab_pin.sym} 220 1250 0 0 {name=l82 sig_type=std_logic lab=ot}
N 180 1300 160 1300 {lab=NB}
C {devices/lab_pin.sym} 160 1300 0 0 {name=l83 sig_type=std_logic lab=NB}
N 220 1330 220 1350 {lab=VSS}
C {devices/lab_pin.sym} 220 1350 0 0 {name=l84 sig_type=std_logic lab=VSS}
N 220 1300 240 1300 {lab=VSS}
C {devices/lab_pin.sym} 240 1300 0 1 {name=l85 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 460 1300 0 0 {name=MI1 L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 480 1270 480 1250 {lab=o1}
C {devices/lab_pin.sym} 480 1250 0 0 {name=l86 sig_type=std_logic lab=o1}
N 440 1300 420 1300 {lab=ro}
C {devices/lab_pin.sym} 420 1300 0 0 {name=l87 sig_type=std_logic lab=ro}
N 480 1330 480 1350 {lab=ot}
C {devices/lab_pin.sym} 480 1350 0 0 {name=l88 sig_type=std_logic lab=ot}
N 480 1300 500 1300 {lab=VSS}
C {devices/lab_pin.sym} 500 1300 0 1 {name=l89 sig_type=std_logic lab=VSS}
C {symbols/nfet_03v3.sym} 720 1300 0 0 {name=MI2 L=1u W=16u nf=2 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=nfet_03v3 spiceprefix=X}
N 740 1270 740 1250 {lab=PCM}
C {devices/lab_pin.sym} 740 1250 0 0 {name=l90 sig_type=std_logic lab=PCM}
N 700 1300 680 1300 {lab=vref}
C {devices/lab_pin.sym} 680 1300 0 0 {name=l91 sig_type=std_logic lab=vref}
N 740 1330 740 1350 {lab=ot}
C {devices/lab_pin.sym} 740 1350 0 0 {name=l92 sig_type=std_logic lab=ot}
N 740 1300 760 1300 {lab=VSS}
C {devices/lab_pin.sym} 760 1300 0 1 {name=l93 sig_type=std_logic lab=VSS}
C {symbols/pfet_03v3.sym} 980 1300 0 0 {name=ML1 L=2u W=8u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1000 1330 1000 1350 {lab=o1}
C {devices/lab_pin.sym} 1000 1350 0 0 {name=l94 sig_type=std_logic lab=o1}
N 960 1300 940 1300 {lab=o1}
C {devices/lab_pin.sym} 940 1300 0 0 {name=l95 sig_type=std_logic lab=o1}
N 1000 1270 1000 1250 {lab=VDD}
C {devices/lab_pin.sym} 1000 1250 0 0 {name=l96 sig_type=std_logic lab=VDD}
N 1000 1300 1020 1300 {lab=VDD}
C {devices/lab_pin.sym} 1020 1300 0 1 {name=l97 sig_type=std_logic lab=VDD}
C {symbols/pfet_03v3.sym} 1240 1300 0 0 {name=ML2 L=2u W=8u nf=1 m=1 ad="'(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) * W/nf'" pd="'2*(int(nf/2)*0.53u + (nf-2*int(nf/2))*0.445u) + 2*int((nf+1)/2)*W/nf'" as="'((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) * W/nf'" ps="'2*((int((nf+1)/2)-1)*0.53u + (2-(nf-2*int(nf/2)))*0.445u) + 2*(int(nf/2)+1)*W/nf'" nrd="'0.26u / W'" nrs="'0.26u / W'" sa=0 sb=0 sd=0 model=pfet_03v3 spiceprefix=X}
N 1260 1330 1260 1350 {lab=PCM}
C {devices/lab_pin.sym} 1260 1350 0 0 {name=l98 sig_type=std_logic lab=PCM}
N 1220 1300 1200 1300 {lab=o1}
C {devices/lab_pin.sym} 1200 1300 0 0 {name=l99 sig_type=std_logic lab=o1}
N 1260 1270 1260 1250 {lab=VDD}
C {devices/lab_pin.sym} 1260 1250 0 0 {name=l100 sig_type=std_logic lab=VDD}
N 1260 1300 1280 1300 {lab=VDD}
C {devices/lab_pin.sym} 1280 1300 0 1 {name=l101 sig_type=std_logic lab=VDD}
C {symbols/cap_mim_2f0fF.sym} 1500 1300 0 0 {name=CPC W=30e-6 L=30e-6 model=cap_mim_2f0_m4m5_noshield spiceprefix=X m=1}
N 1500 1270 1500 1250 {lab=VDD}
C {devices/lab_pin.sym} 1500 1250 0 0 {name=l102 sig_type=std_logic lab=VDD}
N 1500 1330 1500 1350 {lab=PCM}
C {devices/lab_pin.sym} 1500 1350 0 0 {name=l103 sig_type=std_logic lab=PCM}
C {devices/title.sym} 160 1800 0 0 {name=l_title author="GNSS AFE / GF180MCU"}
