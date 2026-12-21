"""Survey of the top-level wiring table (layout/mag/top_wires.json) for couplings of the kind found on 2026-12-03 (vcm_bg - ain):
A) one-sided couplings onto differential pairs, B) couplings from large-swing nets onto shared bias / reference nets, C) LO / clock onto signal nets."""
import json, os
W = json.load(open(os.path.expanduser("~/GPS/rev5_hybrid/layout/mag/top_wires.json")))
K = {k.lower(): k for k in W}
def cc(a, b):
    a, b = K.get(a.lower()), K.get(b.lower())
    if not a or not b: return 0.0
    return max(W[a]["cc"].get(b, 0.0), W[b]["cc"].get(a, 0.0))*1e15
pairs = [("lna_p","lna_n"),("gm_p","gm_n"),("mix_ip","mix_in"),("mix_qp","mix_qn"),("tia_ip","tia_in"),("tia_qp","tia_qn"),("aip","ain"),("aqp","aqn"),("pp_ip","pp_in"),("pp_qp","pp_qn")]
dig = "I_SIGN I_MAG Q_SIGN Q_MAG fs fsb CLKOUT fb FBT refck refck_a REFT REFIN ck_div VC_HI VC_LO vchi_b vchi_c vclo_b vclo_c".split()
lo = [f"p{k}" for k in range(8)]
sig = [n for p in pairs for n in p] + ["RFIN"]
quiet = "vcm_bg vcm_gm vtn vbp VCTRL vmon vbg_mon VBGT IBIAS pb_aux pb_tia i_lna i_gm i_tia i_tiai i_tiaq i_cbpf i_vga i_vco i_cp i_aux i_rb i_vm i_win i_ai i_aq i_ts i_am".split()
print("A) differential pairs: ground capacitance and one-sided couplings (|difference| >= 0.3 fF)")
for p, n in pairs:
    if p.lower() not in K: print(f"  {p}/{n}: not in the table"); continue
    print(f"  {p}/{n}: to ground {W[K[p.lower()]]['c']*1e15:.1f} / {W[K[n.lower()]]['c']*1e15:.1f} fF, wire R {W[K[p.lower()]]['r']:.0f} / {W[K[n.lower()]]['r']:.0f} ohm, between the two {cc(p,n):.1f} fF")
    L = sorted(((abs(cc(p,x)-cc(n,x)), x, cc(p,x), cc(n,x)) for x in W if x.lower() not in (p.lower(), n.lower())), reverse=True)
    for d, x, a, b in L:
        if d >= 0.3: print(f"       {x:10s} {a:7.2f} / {b:7.2f} fF")
print("B) shared bias / reference nets: couplings >= 0.2 fF to digital, LO or signal nets")
for q in quiet:
    if q.lower() not in K: continue
    L = [(cc(q,x), x) for x in dig+lo+sig if cc(q,x) >= 0.2]
    print(f"  {q:8s} to ground {W[K[q.lower()]]['c']*1e15:6.1f} fF, R {W[K[q.lower()]]['r']:5.0f} ohm: " + (", ".join(f"{x} {v:.2f}" for v,x in sorted(L, reverse=True)) or "none"))
print("C) digital / LO nets onto signal nets and RFIN (>= 0.1 fF)")
for a in dig+lo:
    L = [(cc(a,x), x) for x in sig if cc(a,x) >= 0.1]
    if L: print(f"  {a:8s}: " + ", ".join(f"{x} {v:.2f}" for v,x in sorted(L, reverse=True)))
print("D) I to Q and stage to stage (>= 0.1 fF)")
ch = {"I": ["mix_ip","mix_in","tia_ip","tia_in","aip","ain","pp_ip","pp_in"], "Q": ["mix_qp","mix_qn","tia_qp","tia_qn","aqp","aqn","pp_qp","pp_qn"]}
print("  I-Q: " + ", ".join(f"{a}-{b} {cc(a,b):.2f}" for a in ch["I"] for b in ch["Q"] if cc(a,b) >= 0.1))
out = ["aip","ain","aqp","aqn"]; inp = ["RFIN","lna_p","lna_n","gm_p","gm_n","mix_ip","mix_in","mix_qp","mix_qn","tia_ip","tia_in","tia_qp","tia_qn"]
print("  ADC input to earlier stages: " + (", ".join(f"{a}-{b} {cc(a,b):.3f}" for a in out for b in inp if cc(a,b) >= 0.03) or "none"))
print("  TIA output to RF nets: " + (", ".join(f"{a}-{b} {cc(a,b):.3f}" for a in inp[9:] for b in inp[:9] if cc(a,b) >= 0.03) or "none"))
