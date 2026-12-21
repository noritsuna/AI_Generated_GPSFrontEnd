"""Macro-only runs (macro_spice.py): positive / negative sequence (|I + jQ| / 2, |I - jQ| / 2) of the tone at 4.092 MHz at the mixer
and IF outputs, I / Q amplitudes and DC, fitted with a cubic background over 2.2-3.2 us and 3.2-4.2 us.   usage: macro_seq.py <case> ..."""
import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import macro_spice as m
F = 4.092e6
def fit(t, v, a, b):
    k = (t >= a) & (t <= b); x = t[k] - a; s = x / (b - a)
    A = np.c_[np.cos(2*np.pi*F*t[k]), np.sin(2*np.pi*F*t[k]), np.ones_like(s), s, s**2, s**3]
    c = np.linalg.lstsq(A, v[k], rcond=None)[0]
    return c[0] - 1j * c[1], c[2]
for c in sys.argv[1:]:
    t, d = m.load(c)
    for a, b in ((2.2e-6, 3.2e-6), (3.2e-6, 4.2e-6)):
        if t[-1] < b - 1e-9: continue
        o = []
        for i, q in (("mixI", "mixQ"), ("ifI", "ifQ")):
            (I, di), (Q, dq) = fit(t, d[:, m.COL[i]], a, b), fit(t, d[:, m.COL[q]], a, b)
            o.append("%s pos %.1f neg %.1f |I| %.1f |Q| %.1f dc %.2f/%.2f m" % (i[:-1], abs(I+1j*Q)/2*1e6, abs(I-1j*Q)/2*1e6, abs(I)*1e6, abs(Q)*1e6, di*1e3, dq*1e3))
        print(c, "%.1f-%.1f" % (a*1e6, b*1e6), " | ".join(o), "(uV)")
