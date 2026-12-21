* fT of nfet_03v3 (W=100u, L=0.28u, nf=20) vs Vgs, Vds=1.5V : fT = gm/(2*pi*(Cgg))
.include /home/noritsuna/pdk/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /home/noritsuna/pdk/gf180mcuD/libs.tech/ngspice/sm141064.ngspice typical
.param vg=0.9
Vd d 0 1.5
Vg g 0 {vg}
XM1 d g 0 0 nfet_03v3 W=100u L=0.28u nf=20 ad=0 as=0 pd=0 ps=0
.control
set noaskquit
foreach v 0.7 0.8 0.9 1.0 1.2
  alterparam vg=$v
  reset
  op
  let id=-i(Vd)
  let gm=@m.xm1.m0[gm]
  let cgg=@m.xm1.m0[cgg]
  let ft=gm/(2*3.14159*cgg)
  print $v id gm cgg ft
end
.endc
.end
