"""IF passband and Doppler frequency-margin plot for the rev.5b/5c GPS L1 C/A + Galileo E1 AFE.

This script draws a MODEL of the rev.5b/5c complex low-IF passband (centered at +4.092 MHz):
fourth-order Butterworth curves fitted only to the post-layout -3 dB band edges of each
corner (TT 2.20-6.51, SS 1.82-5.49, FF 2.57-7.04 MHz; doc/rev5_verify_20261130.md section 12.2;
rev.5c uses the same IF cells as rev.5b). The curves are not simulated responses.
They are compared with the GPS L1 C/A and Galileo E1 main lobes and with an example
+/-5 kHz true Doppler offset (the true Doppler used in scripts/gnss_sysim.py; the TCXO
offset of +2 ppm, -3.1 kHz, is not included, so the apparent offsets there are
+1.86 / -8.14 kHz).
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "doc")


def bp_resp(f, fl, fh, order=4):
    fc = 0.5 * (fl + fh)
    bw = 0.5 * (fh - fl)
    x = np.abs(f - fc) / bw
    return -10.0 * np.log10(1.0 + x ** (2 * order))


def run():
    f = np.linspace(0.5, 8.5, 900)
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    ax.axvspan(3.069, 5.115, color="#dae8fc", alpha=0.85, label="GPS L1 C/A main lobe (4.092 +/- 1.023 MHz)")
    ax.axvspan(2.046, 6.138, color="#d5e8d4", alpha=0.45, label="Galileo E1 main lobe (4.092 +/- 2.046 MHz)")
    ax.plot(f, bp_resp(f, 2.20, 6.51), color="#1f5aa6", lw=2.0, label="TT model (-3 dB edges 2.20-6.51 MHz)")
    ax.plot(f, bp_resp(f, 1.82, 5.49), color="#d95f02", lw=1.4, ls="--", label="SS model (-3 dB edges 1.82-5.49 MHz)")
    ax.plot(f, bp_resp(f, 2.57, 7.04), color="#2a8a44", lw=1.4, ls=":", label="FF model (-3 dB edges 2.57-7.04 MHz)")
    ax.axhline(-3.0, color="#666", lw=0.8, ls="-.")
    ax.axvline(4.092, color="#c00", lw=1.0, ls="--")
    ax.axvspan(4.092 - 0.005, 4.092 + 0.005, color="#c00", alpha=0.6, label="Example true Doppler +/-5 kHz (TCXO offset not included)")
    ax.set_xlim(0.5, 8.5)
    ax.set_ylim(-24, 2.5)
    ax.set_title("rev.5b/5c complex IF passband model (4th-order Butterworth fitted to post-layout -3 dB edges)\nand signal main lobes", fontsize=9)
    ax.set_xlabel("IF frequency [MHz]")
    ax.set_ylabel("Normalized gain [dB]")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower center", fontsize=8, ncol=2, framealpha=0.92)
    fig.tight_layout()
    out_path = os.path.join(OUT, "if_doppler_margin.png")
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print("wrote", out_path)


if __name__ == "__main__":
    run()
