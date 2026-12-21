"""post-processing of s9.py (whole macro transient)"""
import numpy as np, re
def report(c, band, gn, amp, out, o, sav, vdd, frf):
    g = lambda k: (lambda m: float(m.group(1)) if m else float("nan"))(re.search(r"^%s\s*=\s*([-+0-9.eE]+)" % k, o, re.M))
    d = np.loadtxt(out); t = d[:, 0]; V = {s: d[:, 2*k+1] for k, s in enumerate(sav)}; T = t[-1]
    fv = 200/(g("tv2") - g("tv1")); fif = frf - 2*fv
    at = lambda s, tt: float(np.interp(tt, t, V[s]))
    print(f"{c} band {band} gain {gn}, RF {amp*1e6:.0f} uV: I(VDD) {abs(g('idd'))*1e3:.1f} mA, I(VDDV) {abs(g('iddv'))*1e3:.1f} mA; "
          f"VBG {at('vbg_mon',T):.3f} V, VCM_BG {at('vcm_bg',T):.3f}, VCM_GM {V['vcm_gm'][t>T-1e-6].mean():.3f}, VTN {V['vtn'][t>T-1e-6].mean():.4f} V, "
          f"IBIAS {at('IBIAS',T)/10e3*1e6:.1f} uA, VC_HI/VC_LO {at('VC_HI',T):.1f}/{at('VC_LO',T):.1f} V", flush=True)
    print("   VBP at " + " ".join(f"{k}u {at('vbp',k*1e-6):.3f}" for k in range(1, int(T*1e6)+1)) + f" V; f_VCO {fv/1e6:.3f} MHz ({(fv/785.664e6-1)*100:+.3f} %), f_IF {fif/1e6:.3f} MHz", flush=True)
    def edges(s, t0):
        x = V[s] > vdd/2; k = np.flatnonzero(~x[:-1] & x[1:]); k = k[t[k] > t0]; return t[k]
    for s in ("fs", "fb", "refck"):
        e = edges(s, T-1e-6); print(f"   {s}: {(len(e)-1)/(e[-1]-e[0])/1e6:.4f} MHz" if len(e) > 2 else f"   {s}: no edges", flush=True)
    n = round(1.5e-6*abs(fif)); m = t >= T - n/abs(fif); e = np.exp(-2j*np.pi*fif*t[m])
    for nm, (a, b, cc, dd) in (("TIA output", ("tia_ip", "tia_in", "tia_qp", "tia_qn")), ("ADC input", ("aip", "ain", "aqp", "aqn"))):
        vi = V[a][m] - V[b][m]; vq = V[cc][m] - V[dd][m]; z = (vi - vi.mean()) + 1j*(vq - vq.mean())
        cp = abs(np.mean(z*e)); cn = abs(np.mean(z*np.conj(e))); ai = 2*abs(np.mean((vi-vi.mean())*e)); aq = 2*abs(np.mean((vq-vq.mean())*e))
        ph = np.degrees(np.angle(np.mean((vq-vq.mean())*e)/np.mean((vi-vi.mean())*e)))
        print(f"   {nm}: gain from the RF input {20*np.log10(cp/amp):+.2f} dB, I {ai*1e3:.2f} mV / Q {aq*1e3:.2f} mV peak (Q/I {20*np.log10(aq/ai):+.2f} dB, phase {ph:+.1f} deg), "
              f"image {20*np.log10(cp/max(cn,1e-15)):.1f} dB, offset I {vi.mean()*1e3:+.1f} / Q {vq.mean()*1e3:+.1f} mV, common mode {np.mean(V[a][m]+V[b][m])/2:.3f} V, "
              f"residual rms (after removing the tone) I {np.std(vi-vi.mean()-np.real(2*np.mean((vi-vi.mean())*e)*np.conj(e)))*1e3:.2f} mV", flush=True)
    # ADC bits sampled at the falling edges of fs (data changes on the rising edge): correlation of the 2-bit code with the IF tone
    ef = edges("fs", T - n/abs(fif))
    if len(ef) > 8:
        ts = ef + 0.4/16.368e6
        ts = ts[ts < T]
        code = lambda sg, mg: (2*(np.interp(ts, t, V[sg]) > vdd/2) - 1) * (1 + 2*(np.interp(ts, t, V[mg]) > vdd/2))
        ci = code("I_SIGN", "I_MAG"); cq = code("Q_SIGN", "Q_MAG"); z = ci + 1j*cq; e2 = np.exp(-2j*np.pi*fif*ts)
        print(f"   ADC codes ({len(ts)} samples): I mean {ci.mean():+.2f} |I|=3 {np.mean(abs(ci)==3)*100:.0f} %, Q mean {cq.mean():+.2f} |Q|=3 {np.mean(abs(cq)==3)*100:.0f} %; "
              f"tone in the codes: wanted {abs(np.mean(z*e2)):.2f}, image {abs(np.mean(z*np.conj(e2))):.2f} (code units)", flush=True)
