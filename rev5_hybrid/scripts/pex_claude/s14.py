"""Supply rejection of the RF front end by transient (2026-11-30): PEX of LNA + RF gm + mixer + 2 x TIA, ideal 8-phase LO,
a sine of 10 mV (peak) on the supply VDDA at a chosen frequency.  ngspice has no periodic small-signal analysis, so each
frequency is one transient.  Cases:
  if    supply tone in the IF band (4.092 MHz), no RF input                    -> direct path to the TIA output
  rf    supply tone at the RF frequency (LO + 4.092 MHz = 1575.42 MHz)         -> converted to 4.092 MHz by the mixer
  img   supply tone at LO - 4.092 MHz (image side)                              -> converted to -4.092 MHz
  vco   supply tone at the VCO frequency + 4.092 MHz (785.664 + 4.092 MHz)     -> conversion by the fundamental of the phases
  ref   supply tone at 16.368 MHz (clock of the digital part), no RF input      -> stays at 16.368 MHz at the TIA output
  am1 / am100k   supply tone at 1 MHz / 100 kHz with a wanted RF tone (1 mV)   -> amplitude modulation of the wanted tone
The result is given as the gain from the supply to the TIA output (differential) and as the equivalent signal at the RF
input (divide by the conversion gain measured with the same deck).  usage: s14.py corner case ..."""
import sys
from pc import *
c = sys.argv[1]; i, vdd = inc(c); T = 1/785.664e6; VCM = {"tt": 0.786, "ss": 0.793, "ff": 0.781}[c]; FLO = 2*785.664e6; FIF = 4.092e6; AS = 10e-3
lo = "\n".join(f"VP{k} p{k} 0 pulse(0 {vdd} {k*T/8:.6e} 40p 40p {T/2-40e-12:.6e} {T:.6e})" for k in range(8))
L = plib(['lna_nc_r5', 'rf_gm', 'pmix_iq', 'tia_if'], noisy=False)
CASES = {"if": (FIF, 0, 1.4e-6), "rf": (FLO + FIF, 0, 1.4e-6), "img": (FLO - FIF, 0, 1.4e-6), "vco": (785.664e6 + FIF, 0, 1.4e-6), "ref": (16.368e6, 0, 1.4e-6),
         "am1": (1e6, 1e-3, 3.4e-6), "am100k": (100e3, 1e-3, 21e-6), "gain": (0, 1e-3, 1.4e-6)}
for case in sys.argv[2:]:
    fs, arf, TS = CASES[case]; tag = f"s14_{c}_{case}"; out = os.path.join(HERE, tag + ".txt")
    deck = f"""* fe supply rejection {tag}
{i}
{L}
VDD vdd0 0 {vdd}
VSUP vdd vdd0 sin(0 {AS if fs else 0} {fs if fs else 1e6})
VCM vcm 0 {VCM}
IB1 vdd ilna 50u
IB2 vdd igm 50u
IB3 vdd itiai 50u
IB4 vdd itiaq 50u
{lo}
VRF rf_src 0 sin(0 {2*arf} {FLO + FIF})
RS rf_src rf_ac 50
CAC rf_ac rfin 100p
XLNA rfin ilna lnap lnan vdd 0 lna_nc_r5
XGM lnap lnan igm gmp gmn vdd 0 rf_gm
XPMIX gmp gmn p0 p1 p2 p3 p4 p5 p6 p7 mip min mqp mqn vdd 0 pmix_iq
XTIAI mip min itiai vcm oip oin vdd 0 tia_if
XTIAQ mqp mqn itiaq vcm oqp oqn vdd 0 tia_if
.control
set num_threads=2
tran 50p {TS}
linearize v(oip) v(oin) v(oqp) v(oqn)
wrdata {out} v(oip)-v(oin) v(oqp)-v(oqn) v(oip)+v(oin)
.endc
.end
"""
    ng(deck, tag, 200000); d = np.loadtxt(out); t = d[:, 0]
    def tone(col, f, n):                         # peak amplitude of the component at f over the last n periods of f
        m = t >= t[-1] - n/abs(f); x = d[m, col] - d[m, col].mean(); return 2*abs(np.mean(x*np.exp(-2j*np.pi*f*t[m])))
    def ctone(f, n):                              # complex (I + jQ) component at +f
        m = t >= t[-1] - n/abs(f); z = (d[m, 1] - d[m, 1].mean()) + 1j*(d[m, 3] - d[m, 3].mean()); return abs(np.mean(z*np.exp(-2j*np.pi*f*t[m])))
    db = lambda x: 20*np.log10(max(x, 1e-15))
    if case == "gain":
        print(f"{c} gain: RF input 1 mV -> TIA output {ctone(FIF,3)*1e3:.2f} mV (I + jQ), conversion gain {db(ctone(FIF,3)/1e-3):+.2f} dB", flush=True)
    elif case in ("if", "ref"):
        f = fs; n = 3 if case == "if" else 12
        print(f"{c} {case}: supply {AS*1e3:g} mV at {fs/1e6:.3f} MHz -> TIA output I {tone(1,f,n)*1e6:.1f} uV, Q {tone(3,f,n)*1e6:.1f} uV (differential), common mode {tone(5,f,n)/2*1e3:.3f} mV; "
              f"supply -> differential {db(max(tone(1,f,n),tone(3,f,n))/AS):.1f} dB, common mode {db(tone(5,f,n)/2/AS):.1f} dB", flush=True)
    elif case in ("rf", "img", "vco"):
        zp, zn = ctone(FIF, 3), ctone(-FIF, 3)
        print(f"{c} {case}: supply {AS*1e3:g} mV at {fs/1e6:.3f} MHz -> TIA output at +4.092 MHz {zp*1e6:.1f} uV, at -4.092 MHz {zn*1e6:.1f} uV (I + jQ); "
              f"supply -> IF {db(max(zp,zn)/AS):.1f} dB", flush=True)
    else:
        # least-squares fit of the tones (the window is not a whole number of periods of all of them): complex I + jQ signal
        m = t >= t[-1] - 2.0/fs; tm = t[m]; z = d[m, 1] + 1j*d[m, 3]
        fr = [0, FIF, FIF + fs, FIF - fs, fs, -fs, -FIF]; A = np.stack([np.exp(2j*np.pi*f*tm) for f in fr], axis=1); co = np.linalg.lstsq(A, z, rcond=None)[0]
        z0, up, dn, dp, dm = abs(co[1]), abs(co[2]), abs(co[3]), abs(co[4]), abs(co[5]); res = np.std(z - A @ co)
        print(f"{c} {case}: wanted tone {z0*1e3:.2f} mV at the TIA output (I + jQ), supply {AS*1e3:g} mV at {fs/1e3:g} kHz -> sidebands at IF +/- {fs/1e3:g} kHz: {db(up/z0):.1f} / {db(dn/z0):.1f} dBc "
              f"(amplitude modulation about {(up+dn)/z0*100/(AS*1e3):.3f} % per mV); direct component at +/-{fs/1e3:g} kHz {dp*1e6:.0f} / {dm*1e6:.0f} uV (supply -> output {db(max(dp,dm)/AS):.1f} dB); fit residual {res*1e6:.0f} uV rms", flush=True)
    os.remove(out)
