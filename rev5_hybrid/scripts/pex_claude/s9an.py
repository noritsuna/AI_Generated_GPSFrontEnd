import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split()
f, par = sys.argv[1], int(sys.argv[2])
if par: sav += ["VSS", "VDD", "VDDV"]
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*k+1 for k in range(len(sav))])
t = d[:,0].astype(float); V = {s: d[:,k+1].astype(float) for k,s in enumerate(sav)}; T = t[-1]; vdd=3.3
print(f, "T", T, "rows", len(t))
def edges(x, t0, t1, th):
    b = x > th; k = np.flatnonzero(~b[:-1] & b[1:]); tt = t[k] + (th-x[k])/(x[k+1]-x[k])*(t[k+1]-t[k]); return tt[(tt>t0)&(tt<t1)]
for w in ((T-3e-6,T-1.5e-6),(T-1.5e-6,T)):
    for s,th in (("fs",vdd/2),("fb",vdd/2),("refck",vdd/2)):
        e = edges(V[s],*w,th); print(f"  {s} {w[0]*1e6:.1f}-{w[1]*1e6:.1f}u: {(len(e)-1)/(e[-1]-e[0])/1e6:.5f} MHz, period std {np.std(np.diff(e))*1e12:.2f} ps")
    x = V["p0"]-V["p2"]; e = edges(x,*w,0.0); print(f"  p0-p2: {(len(e)-1)/(e[-1]-e[0])/1e6:.4f} MHz  swing {x[(t>w[0])].min():.2f}..{x[(t>w[0])].max():.2f}")
    e = edges(V["p0"],*w,np.mean(V["p0"][t>w[0]])); print(f"  p0 single: {(len(e)-1)/(e[-1]-e[0])/1e6:.4f} MHz mean {np.mean(V['p0'][t>w[0]]):.3f}")
m1 = t > T-2e-6
for s in ["vbp","vtn","vcm_gm","VC_HI","VC_LO","VCTRL"] + (["VSS","VDD","VDDV"] if par else []):
    x = V[s][m1]; print(f"  {s}: mean {x.mean():.4f} min {x.min():.4f} max {x.max():.4f} std {x.std()*1e3:.2f} mV")
for s in ("VC_HI","VC_LO"):
    print("  ", s, "max after 4u", V[s][t>4e-6].max(), " at 1..T:", [round(float(np.interp(k*1e-6,t,V[s])),2) for k in range(1,int(T*1e6)+1)])
amp=50e-6; frf = 2*785.664e6+4.092e6
fsm = edges(V["fs"],T-1.5e-6,T,vdd/2); fv = 48*(len(fsm)-1)/(fsm[-1]-fsm[0])
for lab,fif in (("fif=4.092M",4.092e6),("fif from fs*48",frf-2*fv)):
    n = round(1.5e-6*abs(fif)); m = t >= T - n/abs(fif); tm=t[m]; dt=np.gradient(tm); wgt=dt/dt.sum(); e = np.exp(-2j*np.pi*fif*tm)
    mean=lambda y: np.sum(y*wgt)
    print(lab, fif/1e6)
    for nm,(a,b,c,dd) in (("TIA",("tia_ip","tia_in","tia_qp","tia_qn")),("ADC",("aip","ain","aqp","aqn"))):
        vi=V[a][m]-V[b][m]; vq=V[c][m]-V[dd][m]; vi0=vi-mean(vi); vq0=vq-mean(vq); z=vi0+1j*vq0
        cp=abs(mean(z*e)); cn=abs(mean(z*np.conj(e))); ci=mean(vi0*e); cq=mean(vq0*e)
        res=vi0-np.real(2*ci*np.conj(e))
        print(f"  {nm}: gain {20*np.log10(cp/amp):+.2f} dB I {2*abs(ci)*1e3:.2f} Q {2*abs(cq)*1e3:.2f} mV, Q/I {20*np.log10(abs(cq)/abs(ci)):+.2f} dB ph {np.degrees(np.angle(cq/ci)):+.1f}, image {20*np.log10(cp/cn):.1f} dB, off {mean(vi)*1e3:+.1f}/{mean(vq)*1e3:+.1f} mV, resid rms {np.sqrt(mean(res**2))*1e3:.2f} mV, pk-pk I {vi.min()*1e3:.0f}..{vi.max()*1e3:.0f} mV")
        # spectrum of residual: strongest components
        tu=np.arange(tm[0],tm[-1],25e-12); ru=np.interp(tu,tm,res); S=np.abs(np.fft.rfft(ru*np.hanning(len(ru))))*4/len(ru); fr=np.fft.rfftfreq(len(ru),25e-12)
        k=np.argsort(S)[::-1][:6]; print("     residual peaks:", ", ".join(f"{fr[i]/1e6:.1f}MHz {S[i]*1e3:.1f}mV" for i in sorted(k)))
