import numpy as np, sys
hdr = open(sys.argv[1].replace(".txt",".spice")).read().split("\n.save ")[1].split("\n")[0].split()
sav=[h[2:-1] if h.startswith("v(") else h for h in hdr]
d = np.loadtxt(sys.argv[1], usecols=[0]+[2*k+1 for k in range(len(sav))]); t=d[:,0]; V={s:d[:,i+1] for i,s in enumerate(sav)}
m=(t>=6.5e-6)&(t<9.5e-6); tt=t[m]; n=m.sum(); dt=tt[1]-tt[0]; w=np.hanning(n); N=1<<21; f=np.fft.fftfreq(N,dt)
def spec(z): return np.abs(np.fft.fft((z[m]-z[m].mean())*w,N))/w.sum()
def top(X,lo,hi,k=5,sep=0.7e6):
    sel=np.flatnonzero((abs(f)>lo)&(abs(f)<hi)); o=sel[np.argsort(X[sel])[::-1]]; pk=[]
    for i in o:
        if all(abs(f[i]-p[0])>sep for p in pk): pk.append((f[i],X[i]))
        if len(pk)==k: break
    return pk
print(sys.argv[1])
zt=(V["tia_ip"]-V["tia_in"])+1j*(V["tia_qp"]-V["tia_qn"]); za=(V["aip"]-V["ain"])+1j*(V["aqp"]-V["aqn"])
Xt=spec(zt); Xa=spec(za)
print("  TIA 0.3-10 MHz: "+", ".join(f"{p[0]/1e6:+.3f} MHz {p[1]*1e6:.1f} uV" for p in top(Xt,0.3e6,10e6,6)))
print("  TIA 10-30 MHz: "+", ".join(f"{p[0]/1e6:+.3f} MHz {p[1]*1e6:.1f} uV" for p in top(Xt,10e6,30e6,5)))
print("  ADC 0.3-10 MHz: "+", ".join(f"{p[0]/1e6:+.3f} MHz {p[1]*1e3:.2f} mV" for p in top(Xa,0.3e6,10e6,6)))
bnd=lambda X,lo,hi: np.sqrt(np.sum(X[(abs(f)>=lo)&(abs(f)<hi)]**2)/1.5*n/N)
print(f"  band sums (complex, amplitude): TIA 1.5-3 {bnd(Xt,1.5e6,3e6)*1e6:.1f} uV, 3-5 {bnd(Xt,3e6,5e6)*1e6:.1f} uV, 5-7 {bnd(Xt,5e6,7e6)*1e6:.1f} uV; ADC 1.5-3 {bnd(Xa,1.5e6,3e6)*1e3:.1f} mV, 3-5 {bnd(Xa,3e6,5e6)*1e3:.1f} mV, 5-7 {bnd(Xa,5e6,7e6)*1e3:.1f} mV")
if len(sav)>31:
    fa=top(Xa,0.3e6,10e6,1)[0][0]; fb=top(Xt,10e6,30e6,1)[0][0]
    print(f"  per node (real signals, amplitude) at {abs(fa)/1e6:.3f} MHz and {abs(fb)/1e6:.3f} MHz; mean")
    for s in sav:
        X=spec(V[s])*2; ia=np.argmin(abs(f-abs(fa))); ib=np.argmin(abs(f-abs(fb)))
        print(f"    {s}: {X[ia-3:ia+4].max()*1e6:.1f} uV, {X[ib-3:ib+4].max()*1e6:.1f} uV; mean {V[s][m].mean():.4f}")
