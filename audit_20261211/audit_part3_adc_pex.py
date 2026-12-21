#!/usr/bin/env python3
"""Part 3 (Zero-Mean Bipolar): Fresh adc2b_r5 RC PEX (Dec 7 layout / PDK 18519922)
Alternating +/- pulses keep AC-coupling caps CC1/CC2 at 0.000V DC average so we measure
TRUE comparator thresholds (Vth-, V0, Vth+), symmetry, and 4/4 quantization codes across 6 corners."""
import os, subprocess, pathlib

MODELS_DIR = os.path.expanduser("~/pdk/gf180mcuD/libs.tech/ngspice")
ADC_PEX = "/home/noritsuna/GPS/audit_20261211/adc_pex/adc2b_r5_fresh.pex.spice"
OUT_DIR = pathlib.Path("/home/noritsuna/GPS/audit_20261211/adc_pex")

CORNERS = [
    ("tt_27",     "typical", "typical",  27, 3.300),
    ("ss_85",     "ss",      "ss",       85, 3.135),
    ("ss_85_3v0", "ss",      "ss",       85, 3.000),
    ("ff_3v63",   "ff",      "ff",      -40, 3.630),
    ("fs_27",     "fs",      "typical",  27, 3.300),
    ("sf_27",     "sf",      "typical",  27, 3.300),
]

# Alternating +/- pairs -> exact zero DC average! Brackets Vth (~110-150mV) and V0 (~0mV)!
MAGS_MV = [220, 160, 140, 120, 100, 80, 50, 15, 5]
LEVELS_MV = []
for m in MAGS_MV:
    LEVELS_MV.extend([+m, -m])

def run_adc(tag, mos, pas, temp, vdd):
    T = 61.095  # ns
    pwl = ["0 0", "110n 0"]
    sample_times = []
    for idx, mv in enumerate(LEVELS_MV):
        t_edge = 5.0 + (idx + 2) * T
        t_chg = t_edge - 12.0
        t_hold = t_edge + 45.0
        v = mv * 1e-3
        pwl.append(f"{t_chg:.1f}n {v:.4f}")
        pwl.append(f"{t_hold:.1f}n {v:.4f}")
        sample_times.append((mv, t_edge, t_edge + 25.0))
    t_end = sample_times[-1][2] + 30.0
    deck = f"""* Fresh ADC2B PEX Zero-Mean Bipolar ({tag})
.include {MODELS_DIR}/design.ngspice
.lib {MODELS_DIR}/sm141064.ngspice {mos}
.lib {MODELS_DIR}/sm141064.ngspice bjt_{pas}
.lib {MODELS_DIR}/sm141064.ngspice diode_{pas}
.lib {MODELS_DIR}/sm141064.ngspice res_{pas}
.lib {MODELS_DIR}/sm141064.ngspice mimcap_{pas}
.include {ADC_PEX}
.temp {temp}
.option gmin=1e-12 reltol=1e-3

VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 47u
VCLK clk 0 pulse(0 {vdd} 5n 0.2n 0.2n 30n 61.095n)
VCM vcm 0 2.15
VDIF vdif 0 pwl({' '.join(pwl)})
EP inp vcm vdif 0 0.5
EN inn vcm vdif 0 -0.5
CL1 sign 0 20f
CL2 mag 0 20f
XADC vss vdd inp inn clk iref sign mag adc2b_r5_flat_new

.control
set num_threads=2
tran 0.5n {t_end:.1f}n
wrdata {OUT_DIR}/adc_bp_{tag}.dat v(clk) v(sign) v(mag)
quit
.endc
.end
"""
    sp = OUT_DIR / f"adc_bp_{tag}.spice"
    log = OUT_DIR / f"adc_bp_{tag}.log"
    sp.write_text(deck)
    subprocess.run(["ngspice", "-b", "-o", str(log), str(sp)], capture_output=True, text=True, timeout=90)
    dat = OUT_DIR / f"adc_bp_{tag}.dat"
    ts, signs, mags = [], [], []
    for ln in dat.read_text().splitlines():
        p = ln.split()
        if len(p) >= 6:
            ts.append(float(p[0])*1e9); signs.append(float(p[3])); mags.append(float(p[5]))
    half = vdd / 2.0
    res = {}
    seen = set()
    for mv, te, tsamp in sample_times:
        j = min(range(len(ts)), key=lambda i: abs(ts[i]-tsamp))
        sb = 1 if signs[j] > half else 0
        mb = 1 if mags[j] > half else 0
        seen.add((sb, mb))
        res[mv] = (sb, mb)
    pos_sorted = sorted([m for m in res if m > 0])
    neg_sorted = sorted([m for m in res if m < 0], reverse=True) # -5, -15, ...
    # Find Vth+ (where MAG changes 0->1 for positive), Vth- (where MAG changes 0->1 for negative), SIGN at +-5mV
    vpos = next(((pos_sorted[i-1], pos_sorted[i]) for i in range(1, len(pos_sorted)) if res[pos_sorted[i-1]][1]==0 and res[pos_sorted[i]][1]==1), None)
    vneg = next(((neg_sorted[i], neg_sorted[i-1]) for i in range(1, len(neg_sorted)) if res[neg_sorted[i-1]][1]==0 and res[neg_sorted[i]][1]==1), None)
    sign_ok = (res[+5][0] == 1 and res[-5][0] == 0)
    print(f"  {tag:10s} (VDD={vdd:.3f}V) codes={len(seen)}/4  |V0|<5mV:{sign_ok} (+5:{res[+5][0]},-5:{res[-5][0]})  Vth+ in {vpos} mV  Vth- in {vneg} mV", flush=True)

print("==================== FRESH ADC2B_R5 RC PEX (ZERO-MEAN BIPOLAR, PDK 18519922) ====================", flush=True)
for c in CORNERS:
    run_adc(*c)
