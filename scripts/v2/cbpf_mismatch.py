"""v2 complex band-pass filter: effect of resistor mismatch (the PDK has no mismatch model for ppolyf / MIM, so this is an estimate as in
scripts/review/r_mismatch.py: sigma(dR/R) = AR / sqrt(W L), AR = 2 % um, range 1 ... 4 %).  Ideal op amps, 3 stages (A, C, B), each resistor
of the I and of the Q side varied on its own (the P and N resistor of a differential pair average: sigma / sqrt 2); capacitors: 20 units of
10 x 10 um, AC = 1 % um assumed.
  gain     response to +fIF (wanted side), dB against nominal
  image    response to -fIF that stays at -fIF (what the filter rejects; nominal -26.7 dB in the full chain)
  leak     response to -fIF that comes out at +fIF (image noise converted into the signal band), dB against the wanted gain
usage: cbpf_mismatch.py [n=2000]  -> doc/v2/cbpf_mismatch.log (stdout)"""
import sys
import numpy as np
C = 4e-12; FIF = 4.092e6
ST = {"A": (3.0e6, 4.092e6, (4.89, 13.84, 8.60)), "C": (1.5e6, 1.494e6, (12.25, 24.67, 28.55)), "B": (1.5e6, 6.690e6, (10.22, 20.61, 4.99))}   # half width, centre, lengths um (in, fb, cross)


def chain(f, xi, xq, rng, ar, ac):
    for k in "ACB":
        sg, f0, L = ST[k]; rf = 1 / (2 * np.pi * sg * C); rc = 1 / (2 * np.pi * f0 * C); rin = rf / 2
        e = lambda l: 1 + (rng.normal(0, ar / np.sqrt(l) / np.sqrt(2)) if rng is not None else 0)
        ec = lambda: 1 + (rng.normal(0, ac / np.sqrt(2000.0) / np.sqrt(2)) if rng is not None else 0)
        ri, rq = rin * e(L[0]), rin * e(L[0]); fi, fq = rf * e(L[1]), rf * e(L[1]); ci, cq = rc * e(L[2]), rc * e(L[2]); Ci, Cq = C * ec(), C * ec()
        s = 2j * np.pi * f
        M = np.array([[s * Ci + 1 / fi, 1 / ci], [-1 / cq, s * Cq + 1 / fq]]); v = np.linalg.solve(M, -np.array([xi / ri, xq / rq]))
        xi, xq = v
    return (xi + 1j * xq) / 2, np.conj(xi - 1j * xq) / 2          # components at +f and at -f of I + jQ


def run(n, ar, ac=0.01):
    rng = np.random.default_rng(1); g0 = abs(chain(FIF, 1, -1j, None, 0, 0)[0]); i0 = abs(chain(FIF, 1, 1j, None, 0, 0)[1])
    g, im, lk = [], [], []
    for _ in range(n):
        st = rng.bit_generator.state; p, _m = chain(FIF, 1, -1j, rng, ar, ac); rng.bit_generator.state = st      # the same filter for both inputs
        q, m = chain(FIF, 1, 1j, rng, ar, ac)
        g.append(20 * np.log10(abs(p) / g0)); im.append(20 * np.log10(abs(m) / abs(p))); lk.append(20 * np.log10(abs(q) / abs(p)))
    g, im, lk = map(np.array, (g, im, lk))
    print("AR %.0f %% um (sigma of one resistor %.2f ... %.2f %%): gain sigma %.3f dB (min %+.2f, max %+.2f) | image of the filter alone nominal %.1f dB, %.1f ... %.1f dB | "
          "leak into the signal band: median %.1f dB, 95 %% below %.1f dB, worst %.1f dB" % (ar * 100, ar * 100 / np.sqrt(28.55), ar * 100 / np.sqrt(4.89), g.std(), g.min(), g.max(),
          20 * np.log10(i0 / g0), im.min(), im.max(), np.median(lk), np.percentile(lk, 95), lk.max()))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    for ar in (0.01, 0.02, 0.04):
        run(n, ar)
