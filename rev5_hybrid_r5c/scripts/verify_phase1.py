"""Phase 1 verification of rev5_hybrid with real-geometry ad/as/pd/ps (0.53/0.445 um):
  - vc_win_r5 5-corner thresholds & hysteresis
  - vco_maneatis4 5-corner tuning, 8-phase error, supply pushing (checking real junction C impact!)
  - div48_r5 SS 850 MHz speed + FF 3.63 V stress
  - RF Front-End 5-corner DC/AC + 25% passive mixer downconversion
  - adc2b_r5 (unit-resistor ladder!) + afc_dac_r5
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_r5
import verify_stage1a as va
import verify_stage1b as vb


def test_vc_win():
    print("\n=== 0. vc_win_r5 (5 corners: HI/LO thresholds & hysteresis) ===")
    lib = va.get_lib()
    for c in ("tt", "ss", "ff", "sf", "fs"):
        inc, vdd = run_r5.model_inc(c)
        deck = f"""* vc_win_r5 {c}
{inc}
{lib}
VDD vdd 0 {vdd}
VSS vss 0 0
IB vdd iref 50u
VIN vin 0 pwl(0 0.5 2u 2.5 4u 0.5)
XWIN vin iref hi lo vdd vss vc_win_r5
.control
set num_threads=2
tran 2n 4u
meas tran t_hi_clr when v(hi)={vdd/2:.3f} fall=1 from=0.1u to=2u
meas tran t_hi_set when v(hi)={vdd/2:.3f} rise=1 from=2u to=4u
meas tran t_lo_set when v(lo)={vdd/2:.3f} rise=1 from=0.1u to=2u
meas tran t_lo_clr when v(lo)={vdd/2:.3f} fall=1 from=2u to=4u
meas tran v_hi_clr find v(vin) at=t_hi_clr
meas tran v_hi_set find v(vin) at=t_hi_set
meas tran v_lo_set find v(vin) at=t_lo_set
meas tran v_lo_clr find v(vin) at=t_lo_clr
quit
.endc
.end
"""
        log = run_r5.ngspice(deck, f"p1_vcwin_{c}")
        g = lambda k: va._g(log, k)
        vh_s, vh_c = g("v_hi_set"), g("v_hi_clr")
        vl_s, vl_c = g("v_lo_set"), g("v_lo_clr")
        print(f"  {c.upper():2s} (VDD={vdd:.2f}V) | HI set/clr={vh_s:.3f}/{vh_c:.3f}V (hyst={(vh_c-vh_s)*1e3:.0f}mV) | "
              f"LO set/clr={vl_s:.3f}/{vl_c:.3f}V (hyst={(vl_s-vl_c)*1e3:.0f}mV)")


if __name__ == "__main__":
    test_vc_win()
    va.test_vco()
    va.test_div48_stress()
    vb.test_rf_frontend()
    vb.test_adc_and_dac()
