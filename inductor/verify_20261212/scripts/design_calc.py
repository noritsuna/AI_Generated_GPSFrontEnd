import math
k=1.380649e-23; T=300
def vco(L,Q,f0=3.143e9,alpha=3.0,vamp=1.0,F=2.0,df=1e6):
    w=2*math.pi*f0; C=1/(w*w*L); Rp=Q*w*L
    gm_each=alpha*2/Rp              # NMOS-only cross-coupled pair, diff Rp
    I_nmos=math.pi*vamp/(2*Rp)      # v = (2/pi) Rp I  (I-limited, NMOS-only)
    I_cmos=math.pi*vamp/(4*Rp)
    Psig=vamp**2/(2*Rp)
    Lpn=10*math.log10(2*F*k*T/Psig*(f0/(2*Q*df))**2)
    return dict(C_tank_pF=C*1e12,Rp=Rp,gm_each_mS=gm_each*1e3,I_nmos_mA=I_nmos*1e3,I_cmos_mA=I_cmos*1e3,PN_3G=Lpn,PN_after_div2=Lpn-6.02)
for tag,L,Q in [('30K README EM',2.04e-9,11.14),('11K TEG L1 EM',2.12e-9,5.23),('11K TEG L3 EM',2.885e-9,6.54)]:
    print(tag,{a:round(b,2) for a,b in vco(L,Q).items()})
f=1.57542e9; w=2*math.pi*f
for tag,L,Q in [('LNA 30K',2.0e-9,7.4),('LNA 11K',2.0e-9,2.9)]:
    Rs=w*L/Q; Rp=Q*w*L
    print(tag,'wL=%.1f Rs=%.2f Rp=%.0f  C_res=%.2f pF  NF_add_as_Lg=%.2f dB  gain_dB(gm=40mS)=%.1f'%(w*L,Rs,Rp,1/(w*w*L)*1e12,10*math.log10(1+Rs/50),20*math.log10(0.04*Rp)))
for fT in [12e9,18e9,23e9]:
    print('fT=%.0fG Ls=Rs/wT=%.2f nH (x1.3 cascode Miller -> %.2f nH)'%(fT/1e9,50/(2*math.pi*fT)*1e9,1.3*50/(2*math.pi*fT)*1e9))
for C in [0.5e-12,1e-12,1.5e-12]:
    print('load C=%.1fpF -> L_load=%.1f nH'%(C*1e12,1/(w*w*C)*1e9))
