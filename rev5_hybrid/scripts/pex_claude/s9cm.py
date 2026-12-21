"""whole-macro runs: IF-frequency (fs/4) components on the TIA outputs (common mode / differential) and on shared reference nets"""
import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn".split()
for f in ("s9_tt_min.txt","s9_tt_min_par.txt"):
    d=np.loadtxt(f,dtype=np.float32,usecols=[0]+[2*k+1 for k in range(len(sav))]); t=d[:,0].astype(float); T=t[-1]; V={s:d[:,k+1].astype(float) for k,s in enumerate(sav)}
    m=t>=T-3e-6; tt=t[m]; x=(tt-tt.mean())/(tt[-1]-tt[0]); fq=16.368e6/4
    A=np.array([np.ones(len(tt)),x,x*x,x**3,np.cos(2*np.pi*fq*tt),np.sin(2*np.pi*fq*tt)]).T
    ph=lambda y: (lambda c: c[4]-1j*c[5])(np.linalg.lstsq(A,y[m],rcond=None)[0])
    ref=ph(V["aip"]-V["ain"]); sh=lambda z: f"{abs(z)*1e3:7.3f} mV {np.degrees(np.angle(z/ref)):+7.1f}"
    print(f, "(phase relative to the I ADC input)")
    for s in ("vcm_bg","vtn","vcm_gm","vbp","vbg_mon"): print(f"   {s:8s} {sh(ph(V[s]))}")
    for nm,(a,b) in (("TIA I",("tia_ip","tia_in")),("TIA Q",("tia_qp","tia_qn")),("ADC I",("aip","ain")),("ADC Q",("aqp","aqn"))):
        print(f"   {nm}: differential {sh(ph(V[a]-V[b]))} | common mode {sh(ph((V[a]+V[b])/2))} | minus vcm_bg {sh(ph((V[a]+V[b])/2-V['vcm_bg']))}")
