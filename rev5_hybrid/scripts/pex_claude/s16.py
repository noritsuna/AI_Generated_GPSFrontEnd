"""IF section of the whole macro without the RF front end and the PLL (2026-12-04): does the chain TIA -> IF block -> ADC
swing by itself at maximum gain?  Top-level netlist of gnss_afe_analog_r5 with LNA, RF gm, mixer, VCO, PLL, reference buffer,
tuning master and monitors removed.  Kept: bias generator and the bias mirrors, both TIAs, IF block, both ADCs, test block
(PEX: tia_if, if_complex_r5, bgr_bias, test_r5).  VTN fixed, ADC clock 16.368 MHz ideal, TIA inputs: 1 pF to ground each
(stand-in for the mixer) and a burst of a 4.092 MHz I/Q current (positive sequence) from 6 to 7 us.
usage: s16.py corner min|max amp_nA [tend_us]    env: OMIT (comma list of: test, adc, tia = TIA outputs driven... no: see code), TAG"""
import sys
from pc import *
c = sys.argv[1]; gn = sys.argv[2]; a = float(sys.argv[3])*1e-9; T = float(sys.argv[4])*1e-6 if len(sys.argv) > 4 else 12e-6
VTN = {"tt": 0.9826, "ttc": 0.9538, "ff": 0.8110, "ss": 1.1545, "ssc": 1.0985}[c]; i, vdd = inc(c); f0 = 4.092e6; w = 2*np.pi*f0
OMIT = set(filter(None, os.environ.get("OMIT", "").split(","))); tag = f"s16_{c}_{gn}_{sys.argv[3]}" + "".join("_no" + o for o in sorted(OMIT)) + os.environ.get("TAG", ""); out = f"{HERE}/{tag}.txt"
DROPI = {"XVCO", "XRB", "XVMON", "XRMON", "XWIN", "XVH1", "XVH2", "XVL1", "XVL2", "XDECV", "XPLL", "XLNA", "XRFGM", "XPMIX", "XCKO1", "XCKO2", "XAFC", "XFB1", "XRF1", "DAFB", "DARF", "XGM"}
if "test" in OMIT: DROPI.add("XTEST")
if "adc" in OMIT: DROPI |= {"XADI", "XADQ"}
src = open(R5 + "/sim/netlist/gnss_afe_analog_r5.spice").read().replace("\n+", " ").splitlines(); top = []; ins = False
for l in src:
    ll = l.lower()
    if ll.startswith(".subckt"): ins = True
    elif ll.startswith(".ends"): ins = False
    elif not ins and l.strip() and l[0] not in "*." and l.split()[0] not in DROPI: top.append(l)
g1 = vdd if gn == "max" else 0
dig = {**{k: g1 for k in ("IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B")}, **{f"AFC{k}": 0 for k in range(8)},
       "ICP2": 0, "BWK": vdd, "BWN": 0, "TA0": 0, "TA1": 0, "TA2": 0, "AM0": 0, "AM1": 0, "AM2": 0, "AM3": 0, "B0": 0, "B1": 0}
sav = "tia_ip tia_in tia_qp tia_qn aip ain aqp aqn vcm_bg mix_ip mix_in".split()
P = 1/16.368e6; win = "(u(time-6e-6)-u(time-7e-6))"
deck = f"""* IF section {c} {gn} {a}
{i}
{plib(['tia_if', 'if_complex_r5', 'bgr_bias', 'test_r5'], noisy=False)}
VVDD VDD 0 pwl(0 0 1u {vdd})
VVDDV VDDV 0 pwl(0 0 1u {vdd})
VVSS VSS 0 0
""" + "\n".join(f"VD_{k} {k} 0 pwl(0 0 1u {v})" for k, v in dig.items()) + f"""
VFS fs 0 pulse(0 {vdd} 1.2u 1n 1n {P/2-1e-9} {P})
VVTN vtn 0 pwl(0 0 1u {VTN})
VVMON vmon 0 0
""" + "\n".join(f"VL_{k} {k} 0 0.8" for k in "i_lna i_gm i_cbpf i_vco i_cp".split()) + f"""
CMIP mix_ip VSS 1p
CMIN mix_in VSS 1p
CMQP mix_qp VSS 1p
CMQN mix_qn VSS 1p
BII mix_in mix_ip I = {a}*sin({w}*time)*{win}
BIQ mix_qn mix_qp I = {-a}*cos({w}*time)*{win}
RIBIAS IBIAS 0 10k
CL3 ATI 0 2p
CL4 ATQ 0 2p
CL5 AMUX 0 2p
CL6 VBGT 0 2p
CL10 I_SIGN 0 30f
CL11 I_MAG 0 30f
CL12 Q_SIGN 0 30f
CL13 Q_MAG 0 30f
""" + "\n".join(top) + f"""
.options reltol=3e-3 rshunt=1e12
.save {' '.join('v(%s)' % s for s in sav)} i(VVDD)
.control
set num_threads=2
tran 0.5n {T}
linearize
wrdata {out} {' '.join('v(%s)' % s for s in sav)} i(VVDD)
.endc
.end
"""
o = ng(deck, tag, 400000)
d = np.loadtxt(out); t = d[:, 0]; V = {s: d[:, 2*k+1] for k, s in enumerate(sav)}; dt = 2e-9; tu = np.arange(2e-6, t[-1], dt); fr = np.fft.fftfreq(len(tu), dt)
m = (t > 5e-6) & (t < 6e-6)
print(f"{c} gain {gn}, without {sorted(OMIT) if OMIT else 'nothing'}, burst {a*1e9:g} nA at the TIA inputs 6-7 us: vcm_bg {V['vcm_bg'][m].mean():.4f} V, TIA input {V['mix_ip'][m].mean():.4f} V, "
      f"TIA output {V['tia_ip'][m].mean():.4f} V, ADC input {V['aip'][m].mean():.4f} V, I(VDD) {abs(d[m, 2*len(sav)+1].mean())*1e3:.2f} mA")
res = {}
for nm, k4, sc, un in (("TIA output", sav[:4], 1e6, "uV"), ("ADC input", sav[4:8], 1e3, "mV")):
    I = np.interp(tu, t, V[k4[0]] - V[k4[1]]); Q = np.interp(tu, t, V[k4[2]] - V[k4[3]]); b = (tu > 5e-6) & (tu < 6e-6)
    hw = np.hanning(len(tu)); z = ((I - I[b].mean()) + 1j*(Q - Q[b].mean())); Z = np.fft.fft(z)
    zp = np.fft.ifft(Z*((fr >= 2e6) & (fr <= 7e6))); zm = np.fft.ifft(Z*((fr <= -2e6) & (fr >= -7e6))); res[nm] = zp
    print(f"  {nm}: window: wanted side (+2..+7 MHz) amplitude ({un}) and mean frequency (MHz) | image side amplitude ({un})")
    for w0 in np.arange(2.5e-6, t[-1] - 0.75e-6, 0.5e-6):
        k = (tu >= w0) & (tu < w0 + 0.5e-6); ap = np.sqrt(np.mean(abs(zp[k])**2)); ph = np.unwrap(np.angle(zp[k]))
        fi = np.sum(np.diff(ph)*abs(zp[k][1:])**2)/np.sum(abs(zp[k][1:])**2)/(2*np.pi*dt)
        print(f"    {w0*1e6:4.1f}-{w0*1e6+0.5:4.1f}u  {ap*sc:10.3f} {fi/1e6:+6.2f} | {np.sqrt(np.mean(abs(zm[k])**2))*sc:10.3f}")
k = (tu >= 6.5e-6) & (tu < 7e-6); r = lambda x: np.sqrt(np.mean(abs(x[k])**2))
if a > 0: print(f"  during the burst (6.5-7 us): TIA output {r(res['TIA output'])*1e6:.2f} uV ({r(res['TIA output'])/a:.0f} ohm), ADC input {r(res['ADC input'])*1e3:.3f} mV, TIA output -> ADC input {20*np.log10(r(res['ADC input'])/r(res['TIA output'])):+.2f} dB")
