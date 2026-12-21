import numpy as np, sys
sav = "vbp vtn vcm_bg vbg_mon vcm_gm fs fb refck tia_ip tia_in tia_qp tia_qn aip ain aqp aqn I_SIGN I_MAG Q_SIGN Q_MAG".split()
ix = {s:2*k+1 for k,s in enumerate(sav)}
for f in sys.argv[1:]:
    use = ["fs","aip","ain","aqp","aqn","I_SIGN","I_MAG","Q_SIGN","Q_MAG"]
    d = np.loadtxt(f, dtype=np.float32, usecols=[0]+[ix[s] for s in use]); t=d[:,0].astype(float); V={s:d[:,k+1].astype(float) for k,s in enumerate(use)}; T=t[-1]
    print(f)
    for w0 in (T-4e-6, T-2e-6):
        m=(t>w0)&(t<w0+2e-6)
        print(f"  {w0*1e6:.0f}-{w0*1e6+2:.0f}u: I_MAG high {np.mean(V['I_MAG'][m]>1.65)*100:.0f} % Q_MAG high {np.mean(V['Q_MAG'][m]>1.65)*100:.0f} %, I_SIGN high {np.mean(V['I_SIGN'][m]>1.65)*100:.0f} %; I_MAG levels {V['I_MAG'][m].min():.2f}..{V['I_MAG'][m].max():.2f}")
    # at falling fs edges: |vid| just before and MAG value 0.4 period later
    b=V['fs']>1.65; k=np.flatnonzero(b[:-1]&~b[1:]); k=k[t[k]>T-2e-6]; kr=np.flatnonzero(~b[:-1]&b[1:]); kr=kr[t[kr]>T-2e-6]
    vi=V['aip']-V['ain']
    for kk in kr[:14]:
        tr=t[kk]; print(f"    rise {tr*1e6:.4f}u vid {np.interp(tr,t,vi)*1e3:+7.1f} mV -> MAG after 30ns {np.interp(tr+30e-9,t,V['I_MAG']):.2f} SIGN {np.interp(tr+30e-9,t,V['I_SIGN']):.2f}")
