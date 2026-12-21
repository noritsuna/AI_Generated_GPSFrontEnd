"""v2 study: IF filter architecture at system level (behavioural).
Compares, after 2-bit I/Q sampling at 16.368 MS/s and correlation, the C/N0 loss of
  lpf   the present chain: AC coupling (0.77 MHz) + 4th-order Butterworth low-pass in I and in Q (passes +IF and the image -IF)
  cbpf  a complex band-pass (Butterworth low-pass prototype shifted to +4.092 MHz), which passes +IF only
with the RC product off by a factor k (bandwidth and, for cbpf, centre scale with 1/k).
Method: white complex noise + one satellite at 8 x fs, filter, sample, quantise (MAG threshold = sigma, duty 1/3), correlate 1 ms.
The same noise is run with and without the signal: signal = mean of the difference of the correlator outputs, noise = their variance without signal.
usage: cbpf_study.py [ms=400]   log: doc/v2/cbpf_study.log"""
import sys
import numpy as np
sys.path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), ".."))
from gnss_sysim import ca_code, chips

FS = 16.368e6; OS = 8; FIF = 4.092e6; CN0 = 44.0


def lpf(f, k, f0=7.0e6, fh=0.77e6):
    s = 1j * f * k / f0; b = 1 / ((s * s + 0.7653669 * s + 1) * (s * s + 1.8477591 * s + 1))
    h = (1j * f * k / fh) / (1 + 1j * f * k / fh)
    return b * h ** 2


def cbpf(f, k, n=3, bw=3.0e6):
    s = 1j * (f * k - FIF) / bw
    return {2: 1 / (s * s + 1.4142136 * s + 1), 3: 1 / ((s + 1) * (s * s + s + 1)),
            4: 1 / ((s * s + 0.7653669 * s + 1) * (s * s + 1.8477591 * s + 1))}[n]


def quant(v):
    q = lambda x: np.sign(x) * np.where(np.abs(x) > x.std(), 3, 1)
    return q(v.real) + 1j * q(v.imag)


def run(ms, cases, boc, seed=1):
    rng = np.random.default_rng(seed); n = int(FS * 1e-3) * OS; t = np.arange(n) / (FS * OS); f = np.fft.fftfreq(n, 1 / (FS * OS))
    code = ca_code(1); A = np.sqrt(10 ** (CN0 / 10) / (FS * OS))        # noise: unit variance per complex sample at 8 fs -> N0 = 1 / (8 fs)
    H = {c: fn(f) for c, fn in cases.items()}; L = 48                    # lags 0 ... 47 samples (the filter delay is searched)
    sg = {c: np.zeros((3, L), complex) for c in cases}; nz = {c: np.zeros(3) for c in cases}
    ts = t[::OS]; R = np.conj(np.fft.fft(chips(code, 1.023e6, ts, 0.0, boc) * np.exp(2j * np.pi * FIF * ts)))
    cor = lambda x: np.fft.ifft(np.fft.fft(x) * R)                       # correlation with the replica at every lag
    s = A * chips(code, 1.023e6, t, 0.0, boc) * np.exp(2j * np.pi * FIF * t); S = np.fft.fft(s)
    for m in range(ms):
        W = np.fft.fft((rng.normal(size=n) + 1j * rng.normal(size=n)) / np.sqrt(2))
        for c in cases:
            a = np.fft.ifft(W * H[c])[::OS]; b = np.fft.ifft((W + S) * H[c])[::OS]; qa = quant(a); qb = quant(b)
            for i, (x, y) in enumerate(((a, b), (qa, qb), (qa.real, qb.real))):
                cx = cor(x); sg[c][i] += cor(y)[:L] - cx[:L]; nz[c][i] += (abs(cx) ** 2).mean()
    ideal = 10 ** (CN0 / 10) * 1e-3                                       # SNR of a 1 ms correlation without any loss
    return {c: [10 * np.log10((abs(sg[c][i] / ms) ** 2).max() / (nz[c][i] / ms) / ideal) for i in range(3)] for c in cases}


def main():
    a = dict(x.split("=") for x in sys.argv[1:]); ms = int(a.get("ms", 400))
    cases = {}
    for k, nm in ((1.0, "RC nominal"), (0.78, "RC -22 % (fast)"), (1.30, "RC +30 % (slow)"), (0.95, "RC -5 %"), (1.05, "RC +5 %")):
        cases["lpf 7.0 MHz 4th, " + nm] = lambda f, k=k: lpf(f, k)
        for n, bw in ((3, 3.0e6), (3, 2.5e6), (4, 3.0e6), (2, 3.0e6)):
            if k in (1.0, 0.95, 1.05) or (n, bw) == (3, 3.0e6):
                cases["cbpf %d poles +-%.1f MHz, %s" % (n, bw / 1e6, nm)] = lambda f, k=k, n=n, bw=bw: cbpf(f, k, n, bw)
    for boc, name in ((False, "GPS L1 C/A"), (True, "Galileo E1 BOC(1,1)")):
        r = run(ms, cases, boc)
        print("== %s, C/N0 %.0f dB-Hz, %d ms; C/N0 change against no loss [dB]: filter only / filter + 2-bit I,Q / filter + 2-bit I only" % (name, CN0, ms))
        for c, v in r.items():
            print("  %-44s %+6.2f  %+6.2f  %+6.2f" % (c, v[0], v[1], v[2]))


if __name__ == "__main__":
    main()
