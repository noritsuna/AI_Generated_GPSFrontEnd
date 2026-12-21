import sys, numpy as np, skrf as rf
def an(f, ftargets):
    n=rf.Network(f); fr=n.f; Y=n.y
    Ydiff=(Y[:,0,0]+Y[:,1,1]-Y[:,0,1]-Y[:,1,0])/4   # differential (textbook 11.87 footnote)
    Zd=1/Ydiff; w=2*np.pi*fr
    Ld=Zd.imag/w; Qd=Zd.imag/Zd.real
    # single-ended: port1 driven, port2 grounded -> 1/Y11 ; port2 driven, port1 grounded -> 1/Y22
    Z1=1/Y[:,0,0]; Z2=1/Y[:,1,1]
    L1=Z1.imag/w; Q1=Z1.imag/Z1.real; L2=Z2.imag/w; Q2=Z2.imag/Z2.real
    # Q via -Im(Y)/Re(Y) definition (textbook 11.94)
    Qy=-Ydiff.imag/Ydiff.real
    def srf(L):
        i=np.where(L<0)[0]; return fr[i[0]]/1e9 if len(i) else float('nan')
    print('==',f.split('/')[-1], 'f range %.2f-%.2f GHz'%(fr[0]/1e9,fr[-1]/1e9))
    print('   passivity max sigma(S)=%.4f  reciprocity max|S12-S21|=%.2e  |S11-S22|max=%.3e'%(max(np.linalg.svd(s,compute_uv=False).max() for s in n.s), np.abs(n.s[:,0,1]-n.s[:,1,0]).max(), np.abs(n.s[:,0,0]-n.s[:,1,1]).max()))
    for ft in ftargets:
        i=np.argmin(abs(fr-ft*1e9))
        print('   @%.3fGHz Ldiff=%.3fnH Rdiff=%.2f Qdiff=%.2f (Qy %.2f) Rp=QwL=%.0f | SE p1(p2 gnd): L=%.3f Q=%.2f | SE p2(p1 gnd): L=%.3f Q=%.2f'%(fr[i]/1e9,Ld[i]*1e9,Zd.real[i],Qd[i],Qy[i],Qd[i]*w[i]*Ld[i],L1[i]*1e9,Q1[i],L2[i]*1e9,Q2[i]))
    print('   Qdiff peak %.2f @ %.2f GHz ; SE1 peak %.2f @ %.2f ; SE2 peak %.2f @ %.2f'%(Qd.max(),fr[Qd.argmax()]/1e9,Q1.max(),fr[Q1.argmax()]/1e9,Q2.max(),fr[Q2.argmax()]/1e9))
    print('   SRF diff %.2f  SE1 %.2f  SE2 %.2f GHz'%(srf(Ld),srf(L1),srf(L2)))
    i=np.argmin(abs(fr-0.5e9)); print('   L@0.5GHz diff %.3f nH'%(Ld[i]*1e9))
for f in sys.argv[1:]:
    an(f,[1.57542,3.143])

def asym(f, ft=3.143e9):
    n=rf.Network(f); fr=n.f; i=np.argmin(abs(fr-ft)); s=n.s; Y=n.y; w=2*np.pi*fr
    scd=(s[:,0,0]-s[:,1,1]+s[:,1,0]-s[:,0,1])/2
    Z1=1/Y[:,0,0]; Z2=1/Y[:,1,1]
    print('   asym @%.3f: |S11-S22|=%.4f  Scd11=%.1f dB  SE Q p1=%.2f p2=%.2f  SE L p1=%.3f p2=%.3f nH  Re(Z) p1=%.2f p2=%.2f'%(fr[i]/1e9,abs(s[i,0,0]-s[i,1,1]),20*np.log10(abs(scd[i])+1e-12),Z1.imag[i]/Z1.real[i],Z2.imag[i]/Z2.real[i],Z1.imag[i]/w[i]*1e9,Z2.imag[i]/w[i]*1e9,Z1.real[i],Z2.real[i]))
