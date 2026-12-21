"""Sampled-data (impulse-invariant) model of the charge-pump PLL: the PFD delivers one charge packet per reference period,
so the open loop is G(z) = Z{ h(kT) }, h = impulse response of  Icp T/(2 pi) * Z_F(s) * 2 pi K_VCO / (N s).
Gives the true phase margin and the K_VCO at which the loop becomes unstable (continuous-time estimates with a
half-period delay are pessimistic, without it optimistic).  usage: pll_z.py kvco_MHz_per_V ..."""
import sys, numpy as np
from scipy import signal
FREF = 16.368e6; T = 1/FREF; N = 48
RZ, C1, C2, R3, C3 = 10e3, 5*77*77*2e-15, 49.5*49.5*2e-15, 2e3, 22*22*2e-15
def zf():
    """V(VT)/I(VC) as polynomials in s: node VC: C2 || (RZ + C1) || (R3 + C3); VT across C3"""
    P = np.poly1d
    z1n, z1d = P([RZ*C1, 1]), P([C1, 0]); z3n, z3d = P([R3*C3, 1]), P([C3, 0])
    yn = z1d*z3n + P([C2, 0])*z1n*z3n + z3d*z1n; yd = z1n*z3n          # Y = 1/z1 + sC2 + 1/z3
    return yd*P([1]), yn*P([R3*C3, 1])                                # Z = 1/Y, times 1/(1 + s R3 C3)
def margins(kv, icp):
    n, d = zf(); num = n*float(icp*T/(2*np.pi)*2*np.pi*kv/N); den = d*np.poly1d([1, 0])
    r, p, k = signal.residue(num.coeffs, den.coeffs)
    w = np.logspace(4, np.log10(np.pi*FREF*0.999), 6000)*1.0; z = np.exp(1j*w*T); G = np.zeros_like(z)
    # sampled impulse response of sum r_i/(s-p_i)^m: handle the repeated pole at 0 (double: t term)
    used = np.zeros(len(p), bool)
    for i in range(len(p)):
        if used[i]: continue
        same = [j for j in range(len(p)) if abs(p[j]-p[i]) < 1e-3*max(1, abs(p[i]))]
        for m, j in enumerate(same):
            used[j] = True
            a = np.exp(p[i]*T)
            if m == 0: G += r[j]*a/z/(1 - a/z) + r[j]*0.5       # sum_{k>=1} a^k z^-k (+ half of the t = 0 sample)
            else:      G += r[j]*T*(a/z)/(1 - a/z)**2            # t e^{pt} term
    mag = abs(G); ph = np.degrees(np.unwrap(np.angle(G)))
    k = np.argmin(abs(mag - 1)); cl = G/(1 + G)
    return w[k]/2/np.pi, 180 + ph[k], 20*np.log10(abs(cl).max()/abs(cl[0]))
if __name__ == "__main__":
    for kv in [float(x) for x in sys.argv[1:]]:
        for icp in (100e-6, 200e-6):
            fu, pm, pk = margins(kv*1e6, icp)
            print(f"K_VCO {kv:.0f} MHz/V, ICP {icp*1e6:.0f} uA: unity gain {fu/1e6:.2f} MHz (fref/{FREF/fu:.1f}), phase margin {pm:.0f} deg, closed-loop peaking {pk:.1f} dB")
