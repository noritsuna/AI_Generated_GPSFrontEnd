import numpy as np, sys
f, par, t0 = sys.argv[1], sys.argv[2] == "par", float(sys.argv[3])*1e-6
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG p0 p2 VCTRL VC_HI VC_LO IBIAS VBGT i(VVDD) i(VVDDV)".split() + (["VSS","VDD","VDDV"] if par else [])
use = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn VCTRL vbp vtn vcm_bg vcm_gm IBIAS i(VVDD) i(VVDDV) I_SIGN I_MAG".split() + (["VSS","VDD","VDDV"] if par else [])
d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[2*sav.index(s)+1 for s in use]); t = d[:,0].astype(float); m = t >= t0
dt0 = np.median(np.diff(t)); nb = int(round(2e-9/dt0)); k = m.sum()//nb*nb
V = {s: d[:,i+1][m][:k].astype(float).reshape(-1,nb).mean(1) for i,s in enumerate(use)}; n = len(V["VCTRL"]); dt = dt0*nb; tu = np.arange(n)*dt
det = lambda x: x - np.polyval(np.polyfit(tu-tu.mean(), x, 2), tu-tu.mean())
w = np.hanning(n); fr = np.fft.fftfreq(n, dt); nrm = np.sqrt(np.sum(w**2)*n); F = lambda x: np.fft.fft(det(x)*w)/nrm
X = {"TIA_I": V["tia_ip"]-V["tia_in"], "TIA_Q": V["tia_qp"]-V["tia_qn"], "TIAcmI": (V["tia_ip"]+V["tia_in"])/2, "ADC_I": V["aip"]-V["ain"], "ADC_Q": V["aqp"]-V["aqn"]}
for s in "VCTRL vbp vtn vcm_bg vcm_gm IBIAS i(VVDD) i(VVDDV) I_SIGN I_MAG".split(): X[s] = V[s]
if par: X["VSS"] = V["VSS"]; X["VDD-VSS"] = V["VDD"]-V["VSS"]; X["VDDV-VSS"] = V["VDDV"]-V["VSS"]
Sx = {s: F(x) for s,x in X.items()}
bands = [(0.3,1.5),(1.5,3),(3,5),(5,7),(7,9),(9,15)]
print(f, f"window {t0*1e6:.1f}-{t[-1]*1e6:.2f} us, bin {fr[1]/1e3:.0f} kHz; rms in band (uV, or uA for currents; real signals, both sides), [coherence with TIA_I]")
print("   node      " + "".join(f"{a:g}-{b:g} MHz".rjust(20) for a,b in bands))
for s,Sv in Sx.items():
    o = f"   {s:10s}"
    for a,b in bands:
        mp = (fr >= a*1e6) & (fr < b*1e6); r = np.sqrt(2*np.sum(abs(Sv[mp])**2))*1e6
        c = abs(np.sum(Sx["TIA_I"][mp]*np.conj(Sv[mp])))/np.sqrt(np.sum(abs(Sx["TIA_I"][mp])**2)*np.sum(abs(Sv[mp])**2)+1e-300)
        o += f"{r:12.1f} [{c:.2f}]"
    print(o)
