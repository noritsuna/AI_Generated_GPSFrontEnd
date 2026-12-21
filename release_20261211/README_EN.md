# GNSS AFE rev.5 for GF180MCU (wafer.space, slot 0p5x1): release summary

Analog front end for a GPS L1 C/A + Galileo E1 receiver, with an on-chip inductorless noise-cancelling LNA. It is a general-purpose civilian, educational, and fundamental-research RF/IF analog front-end IC functionally equivalent to the commercial MAX2769 (2-bit I/Q digital IF output only; no baseband correlator, PVT solver, decryption, anti-jamming, or radiation-hardening circuits). See [EXPORT_CONTROL_NOTICE.md](../EXPORT_CONTROL_NOTICE.md) for the open-source publication scope and export-control notice.

This document gathers what is spread over the individual documents into one place (written 2026-12-02). The history and the basis of each number are in the source documents listed in section 14, which are in Japanese. Japanese version of this document: [README.md](README.md).

![Whole chip](doc/rev5_hybrid_chip_0p5x1.png)

## 1. Current status

| Item | Content |
|---|---|
| Current chip | Hybrid rev.5, `slot 0p5x1`. The fixed version of 2026-12-08, in which the oscillation of the common-mode loop of the RF Gm (`rf_gm`) was cured (located in `rev5_hybrid_gmfix`, LibreLane `RUN_2026-12-08_01-06-00`). Apart from the Gm, the circuit and the pad placement are those of the Dec 6 version (`RUN_2026-12-06_01-00-47`, pad-ring supply cells split into one for VDD and one for DVDD) |
| Die | 1936 × 5122 µm, 72 pads (COB). The design sits at the north end (y ≥ 2475 µm); the south part is left for another design on the same die |
| Analog macro | `gnss_afe_analog_r5`, 1014.6 × 2006.3 µm (1014.6 × 2010.5 µm before the fix) |
| Physical verification | DRC (Magic / KLayout), antenna, density and XOR all 0, LVS matches, official precheck 1.8.2 (PDK `90e033ba`) passed (`RUN_2026-12-08_02-24-44`); 1.8.3 (PDK `18519922`) also passed (`RUN_2026-12-10_22-42-10`) |
| Electrical verification | Per-block checks after parasitic extraction (PEX), and one transient run from power-up to the ADC output, at TT, SS and FF |
| Defects fixed during the extra verification | Band-gap start-up failure and charge-pump bias start-up failure (section 8) |
| Runs still in progress | None (finished on 2026-12-11; section 12) |
| **Problem found and fixed (found 2026-12-06, fixed Dec 8)** | Before the fix, the output common-mode loop of the RF Gm (`rf_gm`) had a phase margin of −23 to −34° at every corner and oscillated near 20 MHz (16 to 25 MHz; about 50 mV in the common mode, 2.6 to 3.8 mV differential at the TIA output). It was cured by removing the compensation capacitor `XCC_CM` and adding 10 kΩ + a 35 µm square MIM capacitor from each of the two internal outputs to `vbp_gm`. With the fix there is no oscillation in any condition. The whole-macro runs up to Dec 6 include the oscillation (section 7.2) |
| **Remaining problem (2026-12-11)** | In the whole-macro runs with the top-level wiring parasitics, **an in-band disturbance (around 4 MHz) of 100 to 200 µV appears at the TIA output with no input** (TT −40 °C and FF −20 °C; 1 to 2 µV referred to the RF input, about the size of the in-band thermal noise). Its size does not change when the IF gain is changed by 23 dB, so **it is not an oscillation through the IF gain** (the view up to Dec 10, "oscillation at maximum gain", was wrong). At maximum gain it is amplified to 2.0 to 2.7 V p-p at the ADC input. Note that the 96th harmonic of the 16.368 MHz reference clock (1571.328 MHz = 2 × f_VCO) mixes down to DC (0 Hz), not to 4.092 MHz (96.25×); the disturbance seen during the first 9.5 µs is therefore not a steady-state 96th-harmonic CW spur, but a transient / broadband clock-coupling component (e.g., `CWC215 i_rb↔tia_qp = 47.4 fF`, `CWC193 ain↔i_gm = 2.98 fF`) shaped by the 4.092 MHz CBPF while the PLL is still settling. Whether it remains in the steady state is not yet verified; if it remains, sensitivity may degrade by a few dB. It does not appear at SS 85 °C or without the parasitics (section 7.2, [doc/rev5_final_audit_20261211.md](doc/rev5_final_audit_20261211.md)) |
| **Independent final audit findings (2026-12-11, PDK `18519922` / Precheck `1.8.3`)** | Full 770-FET × 8-corner (incl. `FS`/`SF`, `3.0 V`, `125 °C`) DC/stress audit, 11-loop STB (incl. fixed `rf_gm` PEX), and fresh `adc2b_r5` RC-PEX extraction/sim from the Dec 7 layout completed. Key findings: **(1) an external DC-blocking capacitor on `RFIN` is mandatory** (section 5.4), **(2) `sa_comp_r5` comparators exhibit ±60 mV SR-latch-induced hysteresis** (sections 9–10), **(3) fixed `rf_gm` PEX CMFB phase margin reaches a minimum of 38.2° at TT −40 °C**, and **(4) a `VDDV` EM hotspot (M3 2.90 / M4 2.16 mA/µm) remains at the VCO east edge** (sections 6, 10; details in [doc/rev5_final_audit_20261211.md](doc/rev5_final_audit_20261211.md)) |

The `slot 0p5x0p5` version (quarter size, `rev5_hybrid/chip/final_r5`) is the earlier deliverable and has not been changed. The two defects of section 8 are still present in it (decided on 2026-11-30 not to fix it).

The version before the fix (Dec 6) is kept untouched in `rev5_hybrid/chip/final_r5_0p5x1` (chip GDS `df2371cd71cc…`, OASIS `d0cacdcc6e6f…`, macro GDS `dd5d9a132d63…`).

## 2. Deliverables

| Deliverable | Path | SHA-256 |
|---|---|---|
| OASIS that passed the precheck (for submission, 1.8 MB) | `rev5_hybrid_gmfix/chip/precheck_r5_0p5x1/chip_top.oas` | `4df0c3206a1ca5b5dba463d76b5a6c4b5b6d7ec2595e15eaddf018fa6818053b` |
| Full-chip GDS (134 MB) | `rev5_hybrid_gmfix/chip/final_r5_0p5x1/gds/chip_top.gds` | `abb3b62b661696e0489ae983bd941b375e7930c00c1037d14eca3ecbf8c698ad` |
| Analog macro GDS (55 MB) | `rev5_hybrid_gmfix/layout/gds/gnss_afe_analog_r5.gds` | `011b7c1a58cf61cb84b1cf30c8a177255daa859a8948d273568081a2747da3a7` |
| Bonding table and drawing | [doc/bonding_0p5x1.csv](doc/bonding_0p5x1.csv), [doc/bonding_0p5x1.png](doc/bonding_0p5x1.png) | — |
| Schematics drawn with wires (57 sheets) | [doc/rev5_schematics.md](doc/rev5_schematics.md), `doc/sch_wired_r5/` | — |
| Breakout board (KiCad) | `pcb/breakout_0p5x1/` | — |
| Submission package (2026-12-11: copies of the OASIS and GDS above, the documents, the precheck logs and the hashes) | `release_20261211/` (described in `release_20261211/RELEASE.md`, in Japanese) | — |

Deliverables of the `slot 0p5x0p5` version (unchanged, under `rev5_hybrid/`): chip GDS `97fe5da8ec5e…`, OASIS `735c0b8008fa…`, macro GDS `5408d8012f34…`.

Tools used: PDK `gf180mcuD` (commit `90e033ba`, 3.3 V devices, 5 metal layers), Magic 8.3.709, the equivalent of `gf180mcu-project-template` 1.6.2 (LibreLane), `gf180mcu-precheck` 1.8.2, xschem, ngspice.

The update to PDK `90e033ba`, precheck 1.8.2 and the equivalent of template 1.6.2 was made on 2026-12-04 (before that: PDK `2fdf40d5`, template 1.6.1, precheck 1.8.1). The pad and fill cells (`gf180mcu_fd_io`) and the standard cells (`gf180mcu_fd_sc_mcu7t5v0`) used here have the same shapes in both versions, and the ngspice models are identical.

On 2026-12-10 `~/pdk` was updated to PDK `18519922`, the precheck in `~/tools` to 1.8.3 and the template to 1.6.3. The submission was not rebuilt (it is still the one built with PDK `90e033ba` and the equivalent of template 1.6.2). Between the two PDK versions the ngspice models are identical, and the pad cells (`gf180mcu_ocd_io`, `gf180mcu_fd_io`) and the standard cells (`gf180mcu_fd_sc_mcu7t5v0`) have the same shapes in every cell. What changed: the way DF.13 is computed in the KLayout DRC, rules added to the Magic DRC (DNWELL-to-diffusion spacing, slots for metal wider than 30 µm) and defaults of the KLayout LVS. The `(* keep *)` added to `clk_pad` and `rst_n_pad` in template 1.6.3 has no effect here, because both pads are in the final netlist.

The parasitic extraction of 12 blocks was repeated with the new PDK and compared (2026-12-04, in a scratch copy). Of the 10 blocks whose PEX netlists are used in the analyses, 9 (LNA, RF transconductor, mixer, TIA, VCO, PLL, reference buffer, IF block, bias generator), and also the tuning master, give netlists identical to the character. Only the test block (`test_r5`) changes: the wiring resistance of two n-well nets is split differently (10 resistors; devices and capacitances identical). These are not signal paths, so the analysis results so far are taken to remain valid. Note that the stored PEX of `adc2b_r5` (11/27) is older than the current layout (12/1); the whole-macro runs use the schematic for the ADC, so no result depends on it.

## 3. Circuit

| Item | Value |
|---|---|
| Receive frequency | 1575.42 MHz |
| Reference clock (`REFIN`) | 16.368 MHz |
| VCO | 785.664 MHz (48 × the reference). The mixer is sub-harmonic and works at twice the VCO frequency (1571.328 MHz) |
| IF | 4.092 MHz (exactly one quarter of the sampling frequency) |
| Output | 2 bits each for I and Q (sign and magnitude), sample clock 16.368 MHz |
| Supplies | Three 3.3 V supplies (`VDDA` analog, `VDDV` VCO / PLL, `DVDD` digital) |

The signal path is: LNA → RF transconductor → passive mixer (I/Q) → TIA → two fixed-gain stages → 4th-order complex band-pass filter (Gm-C) → variable-gain amplifier → 2-bit ADC.

| Block | Content |
|---|---|
| LNA (`lna_nc_r5`) | Inductorless noise-cancelling type. NF 2.2 dB (TT, PEX) |
| Mixer and TIA (`rf_gm`, `pmix_iq`, `tia_if`) | 25 % duty passive mixer and a virtual-ground TIA (feedback 8 kΩ // 1.5 pF) |
| IF section (`if_pre_r5`, `cbpf_biquad1/2`, `vga_chain_r5`) | Fixed gain +27 dB, complex filter (pass band about 2 to 6.5 MHz), variable gain (10 steps), offset cancellation |
| Filter tuning (`gm_master_r5`) | Switched-capacitor, runs continuously. Three bandwidth settings through SPI |
| PLL (`vco_maneatis4`, `pll_core_r5`, `refbuf_r5`) | 4-stage differential ring VCO (4 bands), divide by 48, charge pump 100 µA, on-chip loop filter |
| Bias (`bgr_bias`) | Band gap 1.22 V and current distribution |
| ADC and DAC (`adc2b_r5`, `afc_dac_r5`) | Two 2-bit ADCs, 8-bit R-2R DAC (`AFCOUT`, for tuning the reference oscillator) |
| Test (`test_r5`) | Access to the IF signal and DC voltages (section 5.3) |
| Digital (`chip_core.sv`) | SPI (24 bits), automatic gain control, automatic VCO band selection |

## 4. Pads and supplies

Of the 72 pads, this design uses the 8 on the north side and the 14 northernmost on each of the east and west sides. The full pad table is in [doc/rev5_pinout_regmap.md](doc/rev5_pinout_regmap.md). Numbers in parentheses are the pins of the 70-pin connector of the standard wafer.space COB board (`0p5x1-cob`).

| Side | Pads (function) |
|---|---|
| North (east → west) | `VSS` (43), `RFIN` (42), `VDDA` (41), unused (44), `VSS` (GND), `VDDV` (40), `AFCOUT` (39), `REFIN` (38) |
| West (north → south) | `VCTRL` (37), `DVDD` (36), unused (24), `DVSS` (GND), `SCLK` (35), `CS_N` (34), `SDI` (33), `SDO` (32), `RST_N` (31), `DVDD` (30), `ATI` (29), `ATQ` (28), `REFCK_T` (27), unused (19) |
| East (north → south) | `I_SIGN` (47), `DVDD` (48), unused (46), `DVSS` (GND), `I_MAG` (49), `Q_SIGN` (50), `Q_MAG` (51), `CLKOUT` (52), `DVDD` (55), `AMUX` (56), `VBGT` (57), `IBIAS` (58), `FB_T` (59), unused (54) |

- **The supply positions of the COB board are not used.** The five that fall inside this design's area (pins 44, 24, 46, 19, 54) hold a standard power pad cell, cut off on both sides with isolation cells (`fill10_noVDD`) and connected to nothing in the chip. Every pad stays at its template position.
- The supplies of this design enter through pads that the COB board routes as general-purpose lines. On the motherboard, feed 3.3 V to pin 41 (`VDDA`), pin 40 (`VDDV`) and pins 36, 30, 48, 55 (`DVDD`), and connect pin 43 and the common ground (10 / 18 / 25 / 45 / 53 / 61) to ground.
- Feed the three supplies from separate regulators. **All supplies are 3.3 V** (maximum 3.63 V). Digital outputs drive the gates of 3.3 V transistors in the analog macro directly, so `DVDD` must not be 5 V.
- The pad-ring sections separated by the COB supply positions are fed from the core power ring through eight supply cells (four `fill10_supplyVDD` for the VDD rail and four `fill10_supplyDVDD` for the DVDD rail; split into two kinds on 2026-12-06). The fill positions are in section 3 of [doc/rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md).
- Supply current (whole-macro transient, minimum gain): `VDDA` 44 mA and `VDDV` 26 mA at TT; 41 / 21 mA at SS and 49 / 27 mA at FF.

## 5. How to use

### 5.1 SPI register (24 bits, mode 0, MSB first)

Bits are taken on the rising edge of `SCLK` while `CS_N` is 0 and applied on the rising edge of `CS_N`. The value after reset is `0x008000` (everything automatic).

| Bits | Name | Content |
|---|---|---|
| 23 | `MAN_VCO` | 0: automatic VCO band selection. 1: manual (`ctl[7:6]`, `ctl[16]`) |
| 22 | `MAN_AGC` | 0: automatic gain control. 1: manual (`ctl[5:0]`) |
| 21:19 | `TEST_SEL` | Test selection (section 5.3). `000` is normal operation |
| 18:17 | `SC_BW_TRIM` | Filter bandwidth. `00` nominal, `01` wide, `10` narrow |
| 16 | `ICP2` | Doubles the charge-pump current (manual mode). **Do not set it to 1 by hand** (the phase margin drops to 12 to 35°) |
| 15:8 | `AFC` | DAC code for `AFCOUT` (`0x80` after reset) |
| 7:6 | `VCO_BAND` | VCO band (manual mode). `00` is the slowest |
| 5:0 | `IF_GAIN` | Variable-gain code (manual mode) |

The read-back word (`SDO`) gives the gain and band in use, plus `rd[23]` (control voltage inside the window), `rd[22]` (gain control settled) and `rd[20:19]` (window comparator outputs).

### 5.2 Constraints

- Release `RST_N` and lower `CS_N` **at least 29 ns** before the first falling edge of `SCLK` (from the worst case, 3.0 V and 125 °C).
- Keep `SCLK` at 12 MHz or below when reading `SDO`. Write-only access can run up to 25 MHz.
- Apply `VDDA` and `VDDV` together (the protection diode of the `AFCOUT` pad goes to `VDDV`).
- Keep the ripple on `VDDA` in the IF band (2 to 6 MHz) at about 1 mV rms or below (from the supply-rejection results in section 9).
- Set `TEST_SEL` to `111` to stop the test clock outputs when measuring sensitivity.

### 5.3 Test pins

There are 7 bonding pads and one row of probe pads inside the macro (7 pads, 80 µm square, pitch 100.1 µm). The up-to-date summary and the bring-up procedure are in [TESTPORT_EN.md](TESTPORT_EN.md); the history of the implementation is in [doc/rev5_testport.md](doc/rev5_testport.md).

| Pin | Content |
|---|---|
| `ATI`, `ATQ` | IF signal (TIA output or ADC input, selected with `TEST_SEL`) |
| `AMUX` | DC voltage (TIA common mode 0.80 V, filter tuning voltage, Gm-cell common mode, or VCO control voltage) |
| `VBGT` | Band-gap voltage (about 1.22 V) |
| `IBIAS` | Copy of the bias current (about 47 to 50 µA; about 0.5 V across 10 kΩ to ground) |
| `REFCK_T`, `FB_T` | Reference clock and PLL divider output (both 16.368 MHz; equal frequencies mean lock) |
| `VCTRL` | VCO control voltage (buffered) |

For bring-up, look at `VBGT` and `IBIAS` (is the bias alive), then `REFCK_T` and `FB_T` (PLL lock), then `AMUX` (DC voltages), then `ATI` / `ATQ` (IF signal).

### 5.4 RF input matching

- **An external series DC-blocking capacitor (e.g., 47 to 100 pF) is mandatory.** Inside `lna_nc_r5`, `RFIN` is self-biased to **about 0.92 to 1.04 V DC** through `XRS` (300 Ω). Connecting `RFIN` to a DC-grounded antenna, balun or VNA through a series inductor without DC blocking pulls `V(RFIN)` to 0 V, jumping LNA supply current from 16.5 mA to **27.3 mA (29.5 mA at FF, +65 to 77 %)** and collapsing S11 from −15.4 dB to **−3.9 dB** (gain −2.2 dB, NF +0.7 dB). Always place a series DC-blocking capacitor between `RFIN` and any DC-grounded network.
- The chip with a 1.5 nH bond wire alone gives `Z_in = 25.1 − j11.3 Ω` (S11 about −9 dB), so external matching is needed. Alongside the DC-blocking capacitor, a 1.8 pF shunt capacitor on the 50 Ω side and a 3.3 to 3.6 nH series inductor on the chip side give S11 of −21 dB or better at TT, SS and FF.

On the standard COB board the RF signal runs through a general-purpose trace and a 0.4 mm pitch connector. The values above do not include those parasitics, so the matching has to be adjusted by measurement.

## 6. Physical verification results (fixed version, `RUN_2026-12-08_01-06-00`)

| Item | Result |
|---|---|
| Macro: Magic DRC / LVS / wide-metal slots / antenna | 0 / match / 0 / 0 |
| Chip: KLayout DRC / Magic DRC / routing DRC | 0 / 0 / 0 |
| Chip: antenna / density / XOR | 0 / 0 / 0 |
| Chip: LVS (Netgen) | match |
| Timing (9 corners, 4.5 to 5.5 V libraries) | Worst setup +0.59 ns, worst hold +0.49 ns, no violations |
| Timing (3.3 V libraries) | Only the `RST_N` release paths fail at SS 125 °C 3.0 V (−5.39 ns; −5.22 ns before the fix); avoided by the constraint in section 5.2. TT +3.05 ns, FF +6.64 ns |
| Gate-level simulation (SPI, bandwidth setting, gain control, VCO band selection) | Passed |
| Official precheck 1.8.2 + PDK `90e033ba` (`--slot 0p5x1 --cob`, 2026-12-08) | Passed (`RUN_2026-12-08_02-24-44`; the 72 pad positions also match) |
| Official precheck 1.8.3 + PDK `18519922` (same submission GDS re-checked, 2026-12-10 to 11) | Passed (`RUN_2026-12-10_22-42-10`). Density, zero-area polygons, antenna and KLayout DRC all 0; the output OAS is identical to the one from 1.8.2 (`4df0c3206a1c…`). Magic DRC reports 32,071 errors (not used for pass/fail): slot rule MSLOTMT.1 30,110 (PDK pad cells and macro probe pads), MSLOT4.1 1,724 (MIM capacitors > 30 µm inside the analog macro, covered by `CAP_MK` and exempt in KLayout DRC), metal 1 to 3 spacing 237 (verified geometrically in the OASIS: every one is between `Metal*_fill_cell` and the fill-block marker layers `L34/5, L36/5, L42/5`; 0 violations between real metal shapes). In the 1.8.2 precheck runs of Dec 6 and Dec 8 Magic exited part-way, so the Magic DRC was not actually performed there |
| Record of an earlier version: the Dec 1 version (`x1_run21`) re-checked with the official precheck 1.8.2 + PDK `90e033ba` (2026-12-04) | Passed. Density, zero-area polygons, antenna, Magic DRC and KLayout DRC all 0. The output OAS is identical to the one from 1.8.1 (`b19755c32c04…`) |
| Record of an earlier version: rebuild with the new versions (LibreLane equivalent to template 1.6.2 + PDK `90e033ba`, 2026-12-04, separate output directory) | Completed. DRC (Magic / KLayout), antenna, density and XOR all 0, LVS matches. Setup slack 0.7336 ns (Dec 1 version 0.7335), hold slack 0.4590 ns (Dec 1 version 0.4582). All 4316 fixed instances (pads, analog macro, own cells, etc.) are at the same positions. The differences are the positions of 8 of 1258 logic cells, the number of filler cells (+5) and the wire length (72106 → 71027 µm). Warning counts (max capacitance 26, fanout 11, power-grid check 25) are the same. Log in `chip/librelane/runs/RUN_2026-12-04_19-14-20` |
| Record of an earlier version: supply cells split into VDD and DVDD cells (2026-12-06, the version before the fix) | DRC (Magic / KLayout), antenna, density and XOR all 0, LVS matches. Setup slack 0.7336 ns, hold slack 0.4590 ns. Passed the official precheck 1.8.2 + PDK `90e033ba` (density, zero-area polygons, antenna, Magic DRC and KLayout DRC all 0). The pads and the 3577 existing fixed instances did not move; only the four DVDD cells were added. The eight taps were confirmed in the final GDS to reach the VDD core ring. The analog supply sections and the analog macro are unchanged. |
| **Version with the RF Gm fixed (2026-12-08, the current submission)** | Macro: Magic DRC 0, LVS match, no metal wider than 30 µm. Chip: DRC (Magic / KLayout / routing), antenna, density and XOR all 0, LVS matches. Warnings: max capacitance 25, fanout 10. The macro is 4.2 µm lower and was moved 4.2 µm north with the north end fixed. The placement of the 72 pads is identical to the version before the fix, and so is the wiring from the RF input and supply pads to the macro. Inside the macro the only block whose shapes changed is the RF Gm (the other 58 block types are identical) |
| Comparison with the COB board net table | No conflict |
| Supply drop in the macro | `VDDA` 19.8 mV, `VDDV` 30.3 mV, `VSS` 18.6 mV (calculated for the fixed version on 2026-12-09; 19.2 / 29.4 / 18.2 mV before the fix; M4/M5-only `top_build_gmfix.log` gives `VDDV` 35.86 mV) |
| Current density in the macro (maximum) | At the supply entry: 1.68 mA/µm on M4 and 2.56 mA/µm on M5 (2026-12-09). At the east edge of the VCO (`x=602, y=1482 µm`), even including M3 in the grid, **M3 reaches 2.90 mA/µm and M4 reaches 2.16 mA/µm**, exceeding the 85 °C DRM 14.2 limit of 2.09 mA/µm ([doc/rev5_review2_claude.md](doc/rev5_review2_claude.md) section 7.7). Safe for 27 °C prototype bring-up; reinforce in the next revision for high-temperature longevity |

## 7. Electrical performance (after parasitic extraction)

Corners are TT (3.3 V, 27 °C), SS (3.135 V, 85 °C) and FF (3.465 V, −20 °C). **The analog part has been verified over a supply range of 3.135 to 3.465 V (±5 %).**

The table in section 7.1 and the items of section 7.2 dated up to 2026-12-06 are values of the layout before the fix. The only block changed by the fix is the RF Gm: the front-end gain changes by +0.4 dB and the input-referred noise of the Gm by −3.7 to +1.3 % ("Implementation of the fix" in section 7.2).

### 7.1 Per-block results

| Item | TT | SS | FF |
|---|---|---|---|
| IF gain (minimum to maximum) | 35.0 to 66.6 dB | 34.3 to 66.5 dB | 35.6 to 66.5 dB |
| IF −3 dB band (maximum gain) | 2.07 to 6.46 MHz | 1.85 to 5.96 MHz | 2.35 to 7.06 MHz |
| IF image rejection (no mismatch) | 42.1 dB | 46.4 dB | 39.4 dB |
| RF conversion gain (driven by the real VCO) | +36.9 dB | +32.9 dB | +38.7 dB |
| RF image rejection (no mismatch) | 54.0 dB | 40.5 dB | 48.4 dB |
| Total gain (RF input → ADC input, minimum to maximum) | 72.0 to 103.5 dB | 67.2 to 99.5 dB | 74.3 to 105.2 dB |
| Expected chip NF | 3.1 to 4.5 dB | 4.6 to 7.5 dB | 2.7 to 3.4 dB |

- The total gain needed is about 84 dB with an active antenna and about 100 dB with a passive antenna.
- The NF is an estimate from the LNA NF, the TIA noise and the IF noise. It does not include the noise of the RF transconductor and the mixer themselves. A whole-chain run with noise has not been possible (section 11).
- **The two RF rows and the whole-chain gain in the table are values of the layout before the fix. The change caused by the fix was checked and is small (2026-12-09).** Comparing the versions before and after the fix under the same conditions with the real VCO, the conversion gain changes by +0.43 dB at TT, +0.50 dB at SS and +0.33 dB at FF, and the image rejection goes from 52.2 to 51.2 dB at TT, 37.8 to 35.9 dB at SS and 46.8 to 46.7 dB at FF. In this comparison the VCO runs free at a fixed control voltage and the IF is off at 5.6 to 8.3 MHz, so the absolute values cannot be compared with the table (taken with the IF tuned to 4.09 MHz). With the PLL locked, the whole-macro runs of the fixed version give a gain to the TIA output of 41.2 dB at TT −40 °C, 33.5 dB at SS 85 °C and 39.5 dB at FF −20 °C, and from the RF input to the ADC input 77.6 to 111.7 dB (minimum to maximum) at TT −40 °C, 99.2 dB maximum at SS 85 °C and 109.0 dB maximum at FF −20 °C (section 7.2, without the top-level wiring parasitics).

### 7.2 Whole-macro transient (power-up to ADC output, minimum gain, RF input 50 µV)

| Item | TT | SS | FF |
|---|---|---|---|
| PLL lock (time for the control voltage to come near its final value) | within 3 µs | within 3 µs | within 3 µs |
| Time for the VCO frequency to come within ±100 kHz of the target (with parasitics) | 6.0 µs | 7.5 µs | 4.5 µs |
| Control voltage (at 10 µs) | 1.305 V | 1.122 V | 1.917 V |
| Gain, RF input → ADC input | +72.1 dB | +66.3 dB | +74.9 dB |
| I/Q amplitude and phase error (ADC input) | 0.06 dB, 0.4° from 90° | 0.02 dB, 0.2° | 0.06 dB, 0.2° |
| Image suppression (ADC input) | 47.4 dB | 50.3 dB | 46.3 dB |
| Supply current `VDDA` / `VDDV` | 44.2 / 26.1 mA | 41.1 / 21.0 mA | 49.1 / 27.0 mA |

- At all three corners the window comparator reports "inside the window", and the wanted signal reaches the ADC output codes.
- With the top-level wiring parasitics and bond wires added (supplies 1.5 nH, VSS 0.5 nH) at TT, the PLL still locks and the gain (+72.0 dB) and image suppression (47.1 dB) at the ADC input are almost the same. At the TIA output the I/Q amplitude difference grows to 0.56 dB, but the complex filter that follows restores it, so the layout was left as it is.
- Changing the VSS bond wire to 0.25 nH and 1.5 nH (reference 0.5 nH) does not change PLL lock or the figures at the ADC input (gain +72.0 to +72.1 dB, image suppression 47 to 48 dB). The DC shift at the TIA output (I side +5 → +17 mV) and its 16.4 MHz component (1.2 → 3.8 mV) grow with the inductance, but both are removed in the IF part.
- With the same parasitics at SS and FF, the PLL still locks, image suppression at the ADC input is 48 to 50 dB and the I/Q amplitude difference is 0.05 dB. The FF gain is about 0.5 dB higher with parasitics (measured over a 3 µs window; the +74.9 dB in the table read 0.2 dB low because of the window used). The main cause is the supply and ground bond wires, reproduced in a run of the RF part alone (+0.34 dB). TT and SS do not change. Treat this difference as an uncertainty of about ±0.5 dB in the gain.
- With device mismatch added to the whole-macro run with parasitics (TT, 3 samples), the PLL still locks and the frequency settling time (6.0 µs) is unchanged. Gain to the ADC input is +71.9 to +72.4 dB, the I/Q amplitude difference is 0.10 dB or less and the phase difference is within 0.5° of 90°. This checks the I/Q match of the wanted signal; the estimate of rejection of a signal in the image band (typically about 30 dB with mismatch) is unchanged.
- In the whole-macro runs with parasitics at −40 °C (TT 3.3 V, SS 3.135 V) the PLL still locks, the I/Q amplitude difference at the ADC input is 0.06 dB or less and the phase difference is within 0.3° of 90°. The VCO comes within ±100 kHz in 6.0 µs at TT and 8.0 µs at SS. Gain rises at low temperature (+77.8 / +76.7 dB); with a 50 µV RF input the ADC input reaches 342 to 387 mV and the component at three times the IF grows to −24 to −27 dB relative to the wanted signal (in practice the AGC lowers the gain in this range).
- At maximum gain (RF input 1 µV, gain about 100 to 105 dB) there is no oscillation in the IF band at TT, SS or FF (the oscillation of the RF Gm common-mode loop near 20 MHz is a separate matter; see the 2026-12-06 item below).
- In the whole-macro run with parasitics at maximum gain (TT) the PLL still locks and there is no oscillation (gain about +100 to +102 dB). However, an in-band component about as large as the wanted signal (45 to 88 mV rms) remains at the ADC input. It is the same component seen at minimum gain and without parasitics (about 0.3 to 0.5 µV rms referred to the RF input), raised by the gain, and it does not grow with time. Its origin is under investigation (2026-12-03). It is not the simulator tolerance: a run of the RF part and the VCO alone with no RF input gives the same result at three tolerance settings and with a five times smaller time step, and almost nothing at 3 to 7 MHz. At maximum gain the component is already larger at the TIA output (6 to 17 µV at minimum gain, 29 to 67 µV at maximum gain), and with parasitics the signal at the ADC input leaks onto the shared reference voltage vcm_bg at −49 dB (about 90 times more than without parasitics). The top-level wiring has one-sided couplings of 19.4 fF between vcm_bg and the ADC input ain and 4.3 fF between vcm_bg and the TIA output tia_in. **The likely explanation is that a component returning from the output side to the front end through the top-level wiring parasitics is amplified again by the IF gain, but this has not been confirmed.** The statement above that the same component is seen at minimum gain and without parasitics is withdrawn: those figures may have been the skirt of the wanted signal itself. Confirmation runs with these two couplings removed, and with the couplings of the ADC output bits removed, are in progress (section 12).
- **Results of the confirmation runs (2026-12-04, 4 of 7).** Removing the vcm_bg couplings, or removing the couplings of the ADC output bits, does not change the component left at the ADC input (46 to 88 mV, 40 to 115 mV). **These two paths are not the cause, and the likely explanation given above is withdrawn.** At maximum gain without parasitics 23 to 44 mV still remains; with parasitics it is about twice that. The origin is not the top-level wiring parasitics and is still unknown.
- **At maximum gain at TT −40 °C (with parasitics) the ADC input swings up to 0.4 to 1.4 V.** This is far more than a 1 µV RF input can produce (about 0.2 V) and cannot be explained by the input signal. The PLL is locked. **In this condition the chain appears to keep swinging by itself in the IF band (close to oscillation).** Whether the parasitics are the cause is not known; four more runs at −40 °C are in progress (section 12).
- **The same happens at maximum gain at FF (3.465 V, −20 °C) with parasitics** (ADC input 0.48 to 0.94 V). Also, at TT 27 °C the component left is unchanged (35 to 119 mV) when the RF input is removed, so it does not come from the input. It is larger where the gain is higher, so the loop gain at maximum gain may be close to or above 1 (not confirmed). Runs at FF without parasitics and at SS 85 °C have been added.
- **It remains at the same size without parasitics (2026-12-05, maximum gain at TT −40 °C and FF).** The wanted-side amplitude at the ADC input is 0.31 to 0.79 V at TT −40 °C (0.60 to 1.36 V with parasitics) and 0.27 to 1.10 V at FF (0.54 to 0.97 V with parasitics). Parasitic coupling in the layout is not the main cause. The PLL locked in both runs. These amplitudes include the response to the 1 µV input (about 0.3 to 0.4 V), so the run without input (still running) will separate the two.
- **At −40 °C it does not change when the RF input is removed or when the vcm_bg couplings are removed (2026-12-05).** The wanted-side amplitude at the ADC input is 0.34 to 1.06 V without input 0.77 to 1.40 V without the vcm_bg couplings and 0.57 to 1.52 V without the couplings of the ADC input wires (reference 0.60 to 1.36 V). It is not a response to the input but a component generated inside the circuit. At SS 85 °C (with parasitics, gain +98.2 dB) it is smaller, 0.14 to 0.29 V, and lower in frequency, 1.2 to 1.9 MHz. There the ripple on the VCO control voltage correlates strongly with the TIA output (0.96), which fits the view that the return path goes through the VCO / LO side (not settled).
- **Most of it remains without the ADC (2026-12-05, three loop-breaking runs).** The 3 to 5 MHz content at the ADC input at −40 °C is 643 mV in the reference, 393 mV without the ADCs, 364 mV with the ADC clock from an ideal source and 924 mV with the ADC bias current from an ideal source. The main return path does not go through the ADC. What is left is an in-band component of about 70 to 250 µV at the TIA output (noise-like) that appears while the RF / LO / PLL are running, amplified by 67 to 70 dB in the IF block. Three runs with different solver tolerances are in progress to check whether it is an artefact of the numerical error.
- **Result of the three gain-code runs (2026-12-06, no input, without parasitics).** The component at the TIA output is the same for every gain code (53 to 54 µV in 1.5 to 3 MHz), and the component at the ADC input follows the IF gain exactly (+9.1 / +19.3 / +32.1 dB relative to minimum gain; the gain steps are +9.2 / +19.4 / +31.8 dB). The residual at the ADC input (rms) is 3 mV at code 000000, 9 mV at 110000, 30 mV at 111100 and 130 mV at maximum. There is no feedback that depends on the IF gain; the IF section only amplifies a fixed component that arises up to the TIA output.
- **Result with the PLL loop opened (2026-12-06).** With the VCO control voltage held fixed, the spread-out component collapses into a single line at +3.715 MHz with a constant size (154 mV at the ADC input, 53 to 69 µV at the TIA output). The other bands at the TIA output fall to 1 to 4 µV. In the closed-loop runs this line appears as a moving pair on either side of 3.7 MHz (for example 2.0 and 5.3 MHz). The PLL loop is not the origin of the component; it only spreads and moves it. 3.715 MHz cannot be formed from the clocks in the circuit. Whether a circuit up to the TIA really oscillates or the line is a numerical artefact is not yet known.
- **Result with the solver tolerance reduced to one third (2026-12-06).** The component stays in the same order of magnitude; the residual at the ADC input went from 130 mV to 57 mV (a factor of 2.3; at the TIA output from 70 µV to 49 µV). If tolerance error alone were the cause it should fall to one third or less, yet it is not unchanged either, so these two runs do not decide the question. The run with one tenth of the tolerance is still in progress.
- **Three more runs (started Dec 6, 11:57; finished Dec 7).** In the open-loop condition, where the component is a single line: tolerance reduced to one third, ADCs removed, and VCO frequency shifted. Whether the frequency and size of the line change shows whether it is a numerical artefact and which circuit it belongs to.
- **Five runs to find where the line enters (started Dec 6, 12:20; finished Dec 7).** In the open-loop condition: mixer removed, LNA and RF Gm removed, reference clock stopped, and one run that also records internal nodes (mixer output, LNA output, bias lines and others, 20 nodes). The fifth run drives the RF front end alone (LNA, Gm, mixer, TIA) from an ideal LO, to see whether the line appears without the VCO, PLL, bias generator and IF section.
- **The common-mode loop of the RF Gm oscillates (found on 2026-12-06).** With the RF front end alone driven by an ideal LO, there is no line at 3.7 MHz (0.3 µV); instead there is a constant line at 24.8 MHz (61 mV in the common mode of the TIA output, 2.6 to 3.8 mV differential). Taking the blocks apart, the TIA alone and the LNA alone are quiet, and the RF Gm (`rf_gm`) alone shows the line (19.2 MHz, 46 mV in the output common mode). The phase margin of the loop that sets the output common-mode voltage of `rf_gm` is −23 to −34° at every corner (gain +9 to +14 dB at the frequency of 180° phase lag, 16 to 25 MHz). It keeps swinging at the same amplitude with solver tolerance 1e-5, with the schematic and with the PEX netlist, and the whole front end at tolerance 1e-4 gives the same line, so it is not a numerical artefact. This is the 23.7 MHz line (2.8 mV) seen at the TIA output in every whole-macro run. **All whole-macro values so far were obtained with this oscillation present.** Its frequency is outside the IF band. Whether the in-band 3.715 MHz line comes from it is being checked by the whole-macro run without the LNA and RF Gm (in progress). A larger compensation capacitor alone does not cure it (+11° with a 120 µm square instead of 25 µm). Output: ([s19.py](rev5_hybrid/scripts/pex_claude/s19.py), [s20.py](rev5_hybrid/scripts/pex_claude/s20.py), [s20_ac.out](rev5_hybrid/scripts/pex_claude/s20_ac.out)).
- **Proposed fix (2026-12-06, schematic level).** Changing resistor or capacitor values alone does not cure it (best phase margin +1°). With the compensation capacitor `XCC_CM` removed and 10 kΩ in series with a MIM capacitor (35 µm square) from each internal Gm output to the error-amplifier output `vbp_gm`, the phase margin is 79° or more and the gain margin 26 dB or more at all eight conditions (60° and 18 dB or more with 25 µm squares). In the transient of the Gm alone the swing is zero and a disturbance dies out. The Gm at 1575 MHz changes by −0.12 dB and the output noise does not change. It was also found that in the circuit before the fix the common-mode voltage of the internal Gm outputs swings 2.1 V p-p. Three whole-macro runs with the fixed Gm and five front-end checks are in progress ([s21.py](rev5_hybrid/scripts/pex_claude/s21.py), [s21_ac_fix.out](rev5_hybrid/scripts/pex_claude/s21_ac_fix.out)).
- **Checks of the proposed fix (evening of 2026-12-06).** With the fixed Gm, the transient of the whole RF front end shows no oscillation (TIA output common mode 61 mV → 0.018 mV). The front-end gain changes by only +0.22 dB and the I/Q relation does not change (43.94 → 44.16 dB with the schematic Gm; the PEX Gm before the fix gives 40.95 dB, the 3 dB difference being due to parasitics). Over 72 mismatch cases the phase margin is 77° or more and the gain margin 25.9 dB or more. The sensitivity from supply ripple to the differential output is the same or slightly better; the common-mode one is 3 to 6 dB worse at 4 to 10 MHz. With slow 50 µs and 500 µs supply ramps the circuit before the fix also starts oscillating part-way up the ramp, and the fixed one does not (2026-12-07). The whole front end with the fix does not oscillate at SS −40 °C 3.0 V or FF −40 °C either (lines between 5 and 60 MHz are 0.3 µV or less at the TIA output). With an RF input of 7 mV (2.25 V p-p at the TIA output) it does not oscillate either, and the gain is −0.03 dB from the 50 µV value.
- **Result with solver tolerance 3e-4 (2026-12-06).** In the closed-loop whole-macro run without input, the component left at the ADC input is 36 to 123 mV with 3e-3, 28 to 59 mV with 1e-3 and 73 to 296 mV with 3e-4. It does not shrink with a tighter tolerance, so it is not something that disappears with better numerical accuracy.
- **Result of the separation runs (2026-12-07, loop opened, 7 runs).** Both the in-band line (3.7 MHz) and the 23.7 MHz line disappear when the LNA and the RF Gm are removed (69 µV → 1.3 µV or less and 2.84 mV → 0.6 µV or less at the TIA output). Removing the ADCs or stopping the reference clock changes nothing. With the mixer removed the TIA output stays below 0.1 µV although the Gm still oscillates, so the path is Gm → mixer → TIA. The 23.7 MHz line does not move with the VCO frequency or the solver tolerance, but the in-band line does (with the VCO 15.4 MHz lower it moves to 4.65 MHz and reaches 1.43 V at the ADC input; with tolerance 1e-3 lines of 13 to 25 mV appear at combinations of 23.727 MHz and 16.367 MHz). The reading that fits best is that the in-band component is the RF Gm oscillation mixed with the clocks; this will be settled by the whole-macro runs with the fixed Gm (running).
- **Implementation of the fix (2026-12-07 to 08, `rev5_hybrid_gmfix`; made the submission on Dec 9).** The compensation capacitor `XCC_CM` of the RF Gm was removed and 10 kΩ + a 35 µm square MIM capacitor was added from each of the two internal outputs to `vbp_gm`. The Gm cell is 187.9 × 165.3 µm (188.6 × 181.2 µm before), DRC 0, LVS match. With the extracted netlist of the new layout the whole front end does not oscillate at the four conditions (TT −40 °C, SS −40 °C 3.0 V, FF −40 °C, SS 125 °C 3.0 V): it settles within 0.3 µs after a 20 µA kick, and the lines at the TIA output are 0.4 µV or less. The gain is 41.35 / 41.25 dB, +0.4 dB against the layout before the fix. In the whole-macro runs with the fixed Gm (schematic) at TT −40 °C and maximum gain, the 3 to 5 MHz content at the ADC input falls from 157.5 mV to 1.4 mV with the loop opened, and the residual with the loop closed and no input falls from 130 mV to 9.9 mV rms, so **the cause of the in-band component seen in the runs without parasitics is confirmed to be the oscillation of the RF Gm**. With the loop closed a 10 mV line remains at 3.68 MHz (from the PLL, 1/15 of the level before the fix). The macro is 1014.6 × 2006.3 µm (4.2 µm lower), DRC 0, LVS match. In the chip top the macro was moved 4.2 µm north with its north edge kept; LibreLane (`RUN_2026-12-08_01-06-00`) gives DRC 0, LVS match, antenna passed, setup slack 0.59 ns and hold slack 0.49 ns. The pad placement is identical to the chip before the fix. The gate-level simulation and the official precheck also passed. The whole-macro runs with the schematic Gm plus the fix show no oscillation line at FF −20 °C and SS 85 °C either (14.0 / 1.4 µV or less from 10 to 30 MHz at the TIA output), and the PLL locks and the receiver works (Dec 8). The schematic Gm without the fix oscillates in the same run (2.01 mV at 24.17 MHz at the TIA output), so the oscillation is a property of the circuit, not of the parasitics. Additional checks before the replacement (Dec 8): the input-referred noise of the Gm changes by −3.7 to +1.3 % against the one before the fix (4 conditions, extracted), so it is not degraded. A slow 500 µs supply ramp shows no oscillation in 4 conditions with the extracted netlist of the new layout (the one before the fix keeps oscillating at 98.6 mV p-p). STA with the 3.3 V libraries gives −5.39 ns at SS 125 °C 3.0 V (before the fix −5.22 ns, the same `RST_N` release paths only), +3.05 ns at TT and +6.64 ns at FF; the usage constraint is unchanged. The wiring from the pads to the macro for the RF input and the supplies is identical to the chip before the fix. A block-by-block layout comparison of the macro shows that only the RF Gm differs; the other 58 kinds of blocks are identical. With the recommended matching components unchanged, S11 is −26 to −30 dB at TT, −18 to −19 dB at SS and −23 to −26 dB at FF (Gm outputs terminated as on the chip). Four whole-macro runs with the extracted netlist of the new layout and one with the parasitics of the new top-level wiring are in progress; the submission files will be replaced after their results have been checked.
- **With the top-level wiring parasitics, the extra in-band component at maximum gain remains after the fix (2026-12-09).** In the fixed version (extracted netlist of the new layout plus the parasitics of the new top-level wiring, TT −40 °C, maximum gain, RF input 1 µV) the Gm oscillation line (23.69 MHz, 4.03 mV in the chip before the fix) is gone, but the ADC input at 4.08 MHz is 972 mV (873 mV in the chip before the fix), the TIA output has 149 µV on the image side (138 µV) and `vcm_bg` carries 3.54 mV at 4.08 MHz (3.12 mV), all unchanged from the chip before the fix. Without the parasitics the fixed version is normal (381 mV at the ADC input, 1.9 mV or less with no input), so **there is an in-band return path through the top-level wiring parasitics that is separate from the Gm oscillation**. It does not appear at minimum gain (run of the chip before the fix with parasitics).
- **Result of the nine isolation runs (2026-12-10): at maximum gain at TT −40 °C the chain oscillates in the IF band.** With parasitics and no input the ADC input carries 634 mV at 4.03 MHz, and the differential swing stays at 2.0 to 2.7 V p-p without decaying. With the PLL loop opened it settles at 3.8 MHz and a constant 1.87 V. It persists without the ADCs (798 mV) and without the couplings of `vcm_bg` (1175 mV), of the ADC output bits (438 mV) or of the ADC input lines (739 mV). The 4 MHz content on `vcm_bg` (2 to 7 mV) comes from the coupling of the ADC input lines and is a result of the oscillation. **Minimum gain is normal** (ADC input 385.8 / 387.4 mV, gain +77.77 dB, image 51.4 dB, nearly the same as without parasitics). **Maximum gain at SS 85 °C does not oscillate** (ADC input 144.6 / 145.8 mV, image 44.6 dB; the gain is 1.9 dB lower than without parasitics). Maximum gain at FF −20 °C gives 925 mV at the ADC input for a 2 µV RF input (537 mV without parasitics), the same tendency as TT, but whether it persists with no input has not been checked.
- **The IF part alone with the top-level wiring parasitics does not oscillate (2026-12-10).** With the LNA, Gm, mixer, VCO, PLL and ADCs removed, the ADC input with no input is below 0.01 mV, and the gain for a test signal changes by only 2 % with and without the parasitics. The disturbance enters from the RF part or the VCO.
- **Result of the seven runs with no input (2026-12-11): it is not an oscillation through the IF gain.** At TT −40 °C with parasitics and no input, the disturbance at the TIA output (2.5 to 6 MHz) is 35 to 159 µV at gain code 110000, 96 to 149 µV at 111100, 157 to 199 µV at 111110 and 98 to 217 µV at maximum gain: the same although the IF gain differs by 23 dB. The ADC input is 0.04 to 0.11 V, 0.28 to 0.30 V, 0.43 to 0.65 V and 2.0 to 2.7 V p-p, which agrees with the TIA output times the IF gain. The word "oscillation" in the two items above was wrong; it was a disturbance from the RF side being amplified. It drops to 0.08 V without the LNA and Gm and to 0.03 V without the mixer. At maximum gain at FF −20 °C it is 1.7 to 2.1 V. In the record of internal nodes, the IF-band content on the supply and ground is 1 µV or less. The line of the run with the PLL loop opened (3.82 MHz) matches the difference of 3.81 MHz between the LO and the 96th harmonic of the reference clock (1571.328 MHz), so it is thought to be leakage of that harmonic (it becomes DC when the PLL is locked). The runs cover only the first 9.5 µs, during which the PLL phase is still moving, so whether it remains in the steady state is not known. Referred to the RF input it is 1 to 2 µV (about the in-band thermal noise), so the sensitivity may be a few dB worse if it remains. There is no gain setting below which it is "safe", and no limit on the manual gain is needed.
- **Intermediate gain with an RF input is normal (2026-12-11, TT −40 °C, without parasitics).** At gain code 111110 (RF input 2 µV) the ADC input is 227.5 / 229.1 mV, gain +101.15 dB, image rejection 47.8 dB. At 111100 (4 µV) it is 316.0 / 318.7 mV, +97.99 dB, 46.6 dB. The remainder after removing the wanted tone is 8.6 to 9.0 mV rms. The two runs with parasitics were stopped part-way because their purpose was gone once the effect was found not to be an oscillation.
- **Handling at submission (2026-12-11).** The layout is not changed; whether this disturbance appears on the real chip is checked at bring-up (`TESTPORT_EN.md` section 7).
- **Comparison with thermal noise (calculation).** The component corresponds to about 0.5 to 1 µV rms at the RF input, equal to or slightly smaller than the real thermal noise (about 1.3 µV rms input-referred, about 0.4 to 0.5 V rms at the ADC input at maximum gain). On the real chip the ADC input at maximum gain swings about this much from thermal noise alone. If the component also exists on the real chip, its effect is equivalent to a noise increase of up to about 2 dB; if it is a numerical artefact there is no effect.
- With the wire-to-wire capacitances of all four ADC input lines removed (TT 27 °C) the component left is again unchanged (51 to 99 mV). None of the three groups of couplings tried (vcm_bg, output bits, ADC inputs) is the cause.
- **Analyses of the IF section taken out of the macro (2026-12-04) found nothing that keeps swinging by itself.** The small-signal response of the IF block alone has a maximum gain of +65.7 to +70.0 dB at the five conditions (TT, TT −40 °C, FF, SS 85 °C, SS −40 °C), with the same band shape and no gain peak. In transient runs with a signal applied for 1 µs and then removed, the output returns to its idle level even after swinging 1.0 to 1.9 V. The same holds with the TIAs, IF block, ADCs and test block connected (TT, TT −40 °C); the in-band content at the TIA output without a signal is below 0.1 µV.
- A second look at the whole-macro waveforms shows that the level at the ADC input roughly equals the in-band content at the TIA output (58 to 257 µV) times the gain of the IF block. That content is not a start-up remnant but persists (TT: moving between 87 and 245 mV; −40 °C and FF: staying at 0.5 to 1.4 V), and the 3 to 5 MHz content of the supply is below 1 µV. **The large signal on the IF side is therefore thought to return to the TIA output through the VCO, the PLL or the RF section; the path has not been identified.**
- **A survey for other couplings of the same kind was made (2026-12-03).** Going through the top-level wiring table for every net, the one-sided couplings onto differential lines are **concentrated in two places, the TIA outputs and the ADC inputs** (tia_qp to i_rb 47.4 fF, tia_in to i_vm 16.4 fF, tia_qn to bwn_c 14.2 fF, tia_qp to i_tiai 13.4 fF, ain to vcm_bg 19.4 fF, aip to bwk_c 9.5 fF, and others). Besides vcm_bg, four more lines bridge the ADC inputs to the TIA outputs: i_cbpf, i_tiai, i_gm and vtn. The RF signal lines (RFIN and the LNA, gm and mixer outputs) and the LO lines have no such couplings.
- With parasitics, the circuits affected are the TIA reference voltage and bias, the VCO control voltage, the external bias pin and the gm tuning voltage. Comparing the waveforms at minimum gain (TT), the LO sidebands rise from −83 to −60 dBc at ±4.09 MHz and from about −100 to −63 dBc at ±8.18 MHz, and the 16.37 MHz component at the TIA output rises from 2 µV to 1.5 mV (I side). **At minimum gain this does not show in the receive figures (gain, I/Q match, image component).** What happens at maximum gain awaits the confirmation runs. Wiring inside the blocks has not been surveyed.

## 8. Defects found and fixed during the extra verification

| Defect | Symptom | Cause | Fix | Check |
|---|---|---|---|---|
| Band-gap start-up failure (fixed in `x1_run20`) | With device mismatch, some chips stay with the band-gap voltage at 0.3 V (16 of 40 runs at TT) | The circuit has two stable points, and the start-up circuit watched a branch current and wrongly judged "started" | The start-up circuit now watches the output voltage (one wire moved) | 0 failures in 210 runs over 5 conditions |
| Charge-pump bias start-up failure (fixed in `x1_run21`) | From power-up, the PLL took about 1.2 ms at room temperature and 10 to 60 ms at −40 °C to start moving | The bias circuit had no start-up circuit and relied on leakage | One transistor added | All 2400 runs with mismatch (6 corners × 2 supply ramps × 200) start during the supply ramp |

- Neither showed up in the per-block checks. The first was found by a mismatch analysis of the whole circuit, the second by the single whole-macro transient run.
- **Both remain in the `slot 0p5x0p5` version.**

Other changes taken from the final review: stronger supply entry, more decoupling on `VDDV`, a different common-mode voltage for the Gm-C filter, lower supply dependence of the LNA bias, and separation of the test clock wires from the IF signal wires ([doc/rev5_review2_claude.md](doc/rev5_review2_claude.md), [doc/rev5_testport.md](doc/rev5_testport.md)).

## 9. Other verification results

| Item | Result |
|---|---|
| Automatic VCO band selection | Settles on band 0 at TT and FF and band 3 at SS (confirmed by transient runs) |
| PLL phase margin | 39 to 48° in the automatically selected bands (loop bandwidth 1.6 to 2.5 MHz) |
| Reference spurs (referred to the LO, at ±32.7 MHz) | −38 to −43 dBc, outside the IF band |
| Phase noise (estimate, thermal noise only) | About −100 to −102 dBc/Hz referred to the LO (1 MHz offset) |
| Distortion | Input 1 dB compression of the RF part about −20 dBm. The IF part compresses from about 0.45 V (differential peak) at the ADC input |
| Image rejection with device mismatch (TT) | IF part: mean 33 dB, minimum 22 dB. RF part + VCO: about 37 to 45 dB. For the whole chip, around 30 dB typical and a little over 20 dB for a poor sample |
| ADC input offset (mismatch) | σ about 15 mV |
| Band-gap voltage spread | σ 14 mV (1.2 %) |
| Supply rejection (IF part, 4.092 MHz) | About 53 to 60 dB relative to the signal gain |
| Supply rejection (RF part) | 78.6 dB for ripple in the IF band; 36 dB for ripple near the RF frequency |
| VCO supply sensitivity | +3 / −1 / +11 MHz/V (TT / SS / FF) |
| ESD path of `REFIN` and `AFCOUT` | Two power clamps in the same ring section, path resistance below 0.1 Ω |
| Operating-point spread of the whole circuit (20 runs each at TT, SS, FF) | The band gap starts in every run. No device leaves saturation because of mismatch at TT |
| Independent final audit: 770 FETs × 8 corners (incl. `FS`/`SF`, `3.0 V`, `125 °C`, PDK `18519922`) | 0 overvoltage stress events (`> 3.63 V`) across all corners. `bgr_bias` `XMSU` leakage 0.000 nA (`FF 125 °C`), 1 ms slow-ramp startup clean in all 5 corners, PSRR −73 to −93 dB (10 Hz) / −54 to −56 dB (100 kHz) / −15 to −18 dB (16.4 MHz), box tempco 66.0 ppm/°C (−40 to 125 °C). `bgr_bias` cascode PMOS minimum saturation margin 41.7 mV (`TT −40 °C`) |
| Independent final audit: all 11 feedback loops STB (6 corners) | All loops stable: `bgr_main` 52.5 to 66.1°, `lna_replica` 74.1 to 76.5°, fixed `rf_gm` CMFB (PEX) **38.2° (TT −40 °C) to 61.2° (SS 85 °C)**, `tia_dm` 62.0 to 68.2°, `tia_cmfb1` 60.8 to 64.2°, `tia_cmfb2` 68.5 to 75.8° (A0 ≈ 10 dB), `gm_unit_cmfb` 83.1 to 84.1°, `vga_doc_max` 93.1 to 94.2°, `vco_replica` 68.3 to 86.2°, `r2r_buf` 85.7 to 97.1° |
| Independent final audit: `cp_r5` / `vc_win_r5` / `cbpf` / `vco` (incl. `FS`/`SF`) | `cp_r5` UP/DN current mismatch ±0.0 to 0.3 % (`0.5 to 2.3 V`; worst +1.1 % at SS 0.5 V). `vc_win_r5` window: TT 0.985 to 1.975 V, SS 0.965 to 1.875 V, FF 1.035 to 2.085 V. `gm_master` nominal `VTN`: TT 0.968 V / SS 1.153 V / FF 0.800 V / FS 0.875 V / SF 1.062 V (ripple 0.45 to 1.07 mVpp). `cbpf` IRR 41.4 to 42.0 dB, BW 4.07 to 4.27 MHz (all 7 corners). `vco_maneatis4` covers 785.664 MHz cleanly inside the window at `FS` and `SF` |
| Independent final audit: fresh `adc2b_r5` RC-PEX (Dec 7 layout, 6 corners) | 4/4 quantization codes across all 6 corners (incl. `SS 3.0 V`, `FF 3.63 V`, `FS`, `SF`), `MAG` thresholds ±130 to 160 mV. Newly discovered **±60 mV (120 mV total) SR-latch-induced hysteresis in `sa_comp_r5`** ([doc/rev5_final_audit_20261211.md](doc/rev5_final_audit_20261211.md)) |

- Even at 20 dB of image rejection, only noise falls in the image band of a low-IF GPS receiver, so the noise increase is 0.04 dB.
- At SS the saturation margin of the tail current sources in the Gm-C filter becomes small (20 to 51 mV at 3.135 V without mismatch, down to 2 mV with mismatch, and **−1.4 mV — entering triode — at 3.0 V**). This is a candidate for the next revision.

## 10. Points to note

- **An external DC-blocking capacitor on `RFIN` is mandatory (section 5.4).** DC-grounding `RFIN` jumps LNA current from 16.5 to 27–30 mA and collapses S11 to −3.9 dB.
- **`adc2b_r5` (`sa_comp_r5`) has ±60 mV decision-feedback hysteresis.** Because StrongARM dynamic nodes `op`/`on` drive the cross-coupled NAND2 SR latch directly without buffer inverters, asymmetric Miller loading depends on the previous bit state. Under AGC (ADC input ≈ 150 mV rms) all 4 codes operate, though small signals (manual low gain / no input) latch `SIGN` at +1 or −1, and AGC operation may incur ~0.5 to 1.5 dB extra quantization loss. Add matched buffer inverters between `op`/`on` and the SR latch in the next revision.
- **Fixed `rf_gm` (PEX) CMFB phase margin drops to 38.2° at TT −40 °C.** Oscillation is eliminated, but tuning nulling resistors `XRM_P/N` (10 kΩ → ~15 kΩ) in the next revision is recommended to lift worst-case PM above 55°.
- **The `VDDV` M3/M4 current density at the VCO east edge (M3 2.90 / M4 2.16 mA/µm) exceeds the 85 °C EM limit (2.09 mA/µm, section 6).** Safe for room-temperature prototype testing; reinforce the VCO east-edge power bus and vias in the next revision.
- **At a 3.0 V supply and high temperature (85 °C, 125 °C) the PLL band margin is small, and both `cbpf` tail FETs (`XMT1/2`) and `cp_r5` (`XMNCC`) enter triode.** A 3.0 V supply is outside the verified range of the analog part. Use a supply of 3.135 V or more.
- On chips faster than FF, or at low temperature, the control voltage can go above the window even in band 0 (the slowest band). The VCO keeps oscillating and the loop locks, but read-back bit `rd[23]` (inside the window) will be 0.
- At −40 °C, two or more bands fall inside the window at both TT and SS (3.135 V).
- The phase margin is 39° at FF, a little below the usual target (45 to 50°). The transient runs lock.
- On the standard COB board the supplies and the RF signal of this design run through general-purpose traces. A dedicated board is preferable for RF performance.
- How to combine this design with the other design on the south side (replacing pad cells, dummy metal, power ring) has not been decided.

## 11. Not verified

- A whole-chain transient with noise (ngspice transient analysis does not handle device noise). The NF is an estimate.
- Phase noise including flicker noise, and the noise of the reference clock, phase detector and charge pump.
- One transient run with the digital part (SPI, gain control, band selection) and the analog part together. One step is about 1 ms, which is too long; the digital side is checked by gate-level simulation and the analog side by transient runs, separately.
- Supply noise from the digital part into the analog part, and the supply impedance of the board.
- **The in-band disturbance that appears at the TIA output when the top-level wiring parasitics are included (section 7.2).** The component seen in the runs without parasitics was caused by the oscillation of the RF Gm and is gone with the fix. With the parasitics, 100 to 200 µV (1 to 2 µV referred to the RF input) still appears at the TIA output with no input after the fix (TT −40 °C and FF −20 °C; not at SS 85 °C). It does not depend on the IF gain, so it is not an oscillation through the IF gain; it enters through the LNA / Gm and the mixer (2026-12-11). It is thought to be leakage of the 96th harmonic of the reference clock, but the leakage path has not been identified. The runs cover only the first 9.5 µs after start-up, so whether it remains in the steady state after the PLL has settled is not known. If it remains, the sensitivity may be a few dB worse. The runs of 2026-12-04 to 05 that removed one coupling at a time were compared while the Gm was oscillating and cannot be used to decide.
- Which of the one-sided couplings on the TIA output and ADC input lines (section 7.2) matter, and by how much. Whether couplings of the same kind exist in the wiring inside the blocks.
- Whole-chain verification of the analog part at a 3.0 V supply (apart from start-up and band range, only one whole-macro run was made: SS 85 °C with the band fixed at 3. In that run the PLL locks, gain to the ADC input is +65.9 dB, 0.3 dB lower than at 3.135 V, and the control voltage is 0.983 V, about 40 mV above the lower edge of the window).
- Of the I/Q amplitude difference seen at the TIA output in the run with parasitics (+0.56 dB), about 0.2 dB has not been traced to a cause. It does not affect the ADC input.
- The +19 to +21 mV offset seen at the ADC input in the whole-macro runs is thought to be a transient left over from power-up, but this has not been confirmed.
- Measurements. Everything here is simulation.

## 12. Status of the long runs (B to E finished on 2026-12-03; 7 confirmation runs finished, the 9 additional runs finished, 6 of the next 7 finished, the RF front-end runs finished, 7 separation runs finished, 32 whole-macro runs with the fix finished, none in progress)

Each run took 13 to 24 hours. The results are in sections 7.2 and 11, and in section 9.6 of [doc/rev5_verify_20261130.md](doc/rev5_verify_20261130.md).

| Run | Condition | State |
|---|---|---|
| Sensitivity to the VSS bond wire | TT, with parasitics, VSS 1.5 nH and 0.25 nH | **Done (Dec 2).** No change at the ADC input (section 7.2; section 9.6 of the verification document) |
| A: whole macro with parasitics | SS, FF | **Done (Dec 2).** Figures at the ADC input at the same level as without parasitics (section 7.2; section 9.6 of the verification document) |
| B: whole macro with parasitics, maximum gain | TT | Done (section 7.2) |
| C: whole macro with parasitics, −40 °C | TT, SS | Done (section 7.2) |
| D: whole macro with parasitics, device mismatch | TT, 3 samples | Done (section 7.2) |
| E: whole macro with parasitics, 3.0 V supply | SS 85 °C | Done (section 11) |
| F: maximum gain, couplings between vcm_bg and ain / tia_in removed | TT, with parasitics, 9.5 µs | Done (Dec 4). Component left unchanged (section 7.2) |
| G: maximum gain, wire-to-wire capacitances of the ADC output bits removed | TT, with parasitics, 9.5 µs | Done (Dec 4). Component left unchanged (section 7.2) |
| H: maximum gain, without parasitics | TT, 9.5 µs | Done (Dec 4). About half remains without parasitics (section 7.2) |
| I: maximum gain, no RF input | TT, with parasitics, 9.5 µs | Done (Dec 4). The same amount remains with no input (section 7.2) |
| J: maximum gain | FF, with parasitics, 9.5 µs | Done (Dec 4). **The ADC input swings up to 0.48 to 0.94 V** (section 7.2) |
| K: maximum gain, −40 °C | TT, with parasitics, 9.5 µs | Done (Dec 4). **The ADC input swings up to 0.4 to 1.4 V** (section 7.2) |
| L: maximum gain, wire-to-wire capacitances of the four ADC input lines removed | TT, with parasitics, 9.5 µs | Done (Dec 4). Component left unchanged (section 7.2) |
| M to P: maximum gain, −40 °C (without parasitics / no RF input / vcm_bg couplings removed / ADC input couplings removed) | TT, 9.5 µs | **Done (Dec 5).** About half remains without parasitics; unchanged without input, without the vcm_bg couplings and without the ADC input couplings (section 7.2) |
| Q: maximum gain, without parasitics | FF, 9.5 µs | **Done (Dec 5, 10:19).** Remains at the same level as with parasitics (section 7.2) |
| R: maximum gain | SS 85 °C, with parasitics, 9.5 µs | **Done (Dec 5, about 13:30).** PLL locks, gain +98.2 dB, the component left is 0.14 to 0.29 V, about 1/4 of TT −40 °C (section 7.2) |
| T to V: maximum gain, −40 °C, with parasitics, with the ADCs removed / the ADC clock from an ideal source / the ADC bias currents from ideal sources | TT, 9.5 µs | **Done (Dec 5, 16:08).** Most of it remains without the ADC; the main path does not go through the ADC (section 7.2) |
| W, X: maximum gain, −40 °C, without parasitics, no RF input, solver tolerance 3e-3 / 1e-3 | TT, 9.5 µs | Done (Dec 6). The component stays in the same order (residual at the ADC input 130 mV → 57 mV). These two runs do not decide the question (section 7.2) |
| Y: same condition, solver tolerance 3e-4 | TT, 9.5 µs | Done (Dec 6). The component does not shrink (73 to 296 mV left at the ADC input) |
| Z1: −40 °C, without parasitics, no RF input, maximum gain, with the PLL loop opened | TT, 9.5 µs | Done (Dec 6). The component collapses into one constant line at +3.715 MHz (154 mV at the ADC input, 53 to 69 µV at the TIA output). The PLL loop is not the origin |
| Z2 to Z4: same condition (loop closed) with gain codes 000000, 110000, 111100 | TT, 9.5 µs | Done (Dec 6). The component at the TIA output is the same for every gain; the ADC input follows the gain (residual 3 / 9 / 30 mV rms) |
| Z5 to Z7: loop opened, with solver tolerance 1e-3 / ADCs removed / VCO control voltage 1.4351 V | TT, 9.5 µs | Done (Dec 7). No change without the ADCs. With the VCO lowered the line moves to 4.65 MHz. With tolerance 1e-3 the 3.7 MHz line disappears and lines at combinations of the Gm oscillation and the clock appear |
| Z8 to Z11: loop opened, with the mixer removed / LNA and RF Gm removed / reference clock stopped / 20 internal nodes recorded | TT, 9.5 µs | Done (Dec 7). The lines disappear without the LNA and Gm. Nothing reaches the TIA without the mixer. The reference clock is not involved |
| Z12: RF front end alone (LNA, Gm, mixer, TIA), ideal LO (8 phases at 785.639 MHz), no input ([s18.py](rev5_hybrid/scripts/pex_claude/s18.py)) | TT −40 °C, 9.5 µs | Done (Dec 6). No line at 3.7 MHz; a constant line at 24.82 MHz (section 7.2) |
| Z13: front end taken apart (TIA alone / LNA alone / LNA and Gm / Gm alone) and the loop gain of the Gm common-mode loop ([s19.py](rev5_hybrid/scripts/pex_claude/s19.py), [s20.py](rev5_hybrid/scripts/pex_claude/s20.py)) | TT −40 °C, 4 µs; loop gain at 8 conditions | Done (Dec 6). The common-mode loop of the RF Gm oscillates (phase margin −23 to −34°) |
| Z14: whole RF front end, solver tolerance 1e-4 | TT −40 °C, 4 µs | Done (Dec 6). Same as with 3e-3 (24.83 MHz, 2.67 / 3.90 mV differential and 61 mV common mode at the TIA output) |
| Z15: proposed fix of the RF Gm: loop gain at 8 conditions, transient of the Gm alone, RF properties ([s21.py](rev5_hybrid/scripts/pex_claude/s21.py)) | Schematic | Done (Dec 6). Phase margin 79° or more (35 µm squares) |
| Z16: front-end checks of the fix (two transients, three gain comparisons with 50 µV RF input), loop gain over 72 mismatch cases, supply-ripple sensitivity | TT −40 °C and others | Done (Dec 6). No oscillation, gain +0.22 dB, phase margin 77° or more |
| Z16b: slow supply ramp (50 µs, Gm alone) with the fix | TT −40 °C | Done (Dec 7). The circuit before the fix starts oscillating part-way up the ramp (`vcm_o` 2.13 V p-p); with the fix it stays at 0.001 mV or less |
| Z16c: whole front end with the fix at SS −40 °C 3.0 V and FF −40 °C | 4.5 µs | Done (Dec 7). No oscillation (0.3 µV or less at the TIA output) |
| Z16d: whole front end with the fix, RF input 7 mV | TT −40 °C, 5.5 µs | Done (Dec 7). No oscillation, gain 44.13 dB (−0.03 dB from the 50 µV value) |
| Z17 to Z19: whole macro with the fixed Gm (loop opened, no input / loop closed, no input / loop closed, RF input 1 µV) | TT −40 °C, maximum gain, 9.5 µs | Finished (Dec 8). 3 to 5 MHz content at the ADC input 157.5 mV → 1.4 mV (loop opened), residual 130 mV → 9.9 mV rms (loop closed). TIA gain 43.86 dB with RF 1 µV (schematic Gm) |
| Z20: whole macro with the Gm from before the fix as schematic (reference for the fixed one; loop opened, no input) | TT −40 °C, maximum gain, 9.5 µs | Finished (Dec 8). The schematic Gm also oscillates: 2.01 mV at 24.17 MHz at the TIA output, 63.8 mV at 5.00 MHz at the ADC input (1.1 µV and 1.4 mV with the fix) |
| Z21 to Z22: whole macro with the fixed Gm (loop closed, RF input 2 µV, no parasitics) | FF −20 °C, SS 85 °C, maximum gain, 9.5 µs | Finished (Dec 8). No oscillation line, PLL locked. TIA gain 41.85 / 36.41 dB (schematic Gm), phase −90.4° / −90.3°, largest line from 10 to 30 MHz at the TIA output 14.0 / 1.4 µV (before the fix, SS: 3.14 mV at 19 MHz) |
| Z24: whole front end with the extracted netlist of the new Gm layout. No input at 4 conditions (TT −40 °C, SS −40 °C 3.0 V, FF −40 °C, SS 125 °C 3.0 V) and RF input 50 µV | 4.5 to 5.5 µs | Finished (Dec 7). No oscillation (0.4 µV or less at the TIA output), gain 41.35 / 41.25 dB (+0.4 dB against the extracted netlist from before the fix) |
| Z25 to Z26: whole macro with only the fix components added to the extracted Gm from before the fix (loop closed, RF input 1 µV / loop opened, no input) | TT −40 °C, maximum gain, 9.5 µs | Finished (Dec 8). No oscillation line, PLL locked. Loop closed: TIA gain 40.93 dB (43.86 dB with the schematic Gm), phase −89.7°, image 45.2 dB, largest line at the TIA output in 10 to 30 MHz 10.0 µV. Loop opened, no input: 1.0 µV or less at the TIA output, 1.93 mV or less at the ADC input (2.01 mV and 63.8 mV before the fix) |
| Z27 to Z30: whole macro with the extracted netlist of the new Gm layout (TT −40 °C with the loop closed and RF input 1 µV and with the loop opened and no input; SS 85 °C and FF −20 °C with RF input 2 µV; no top-level wiring parasitics) | Maximum gain, 9.5 µs | Finished (Dec 8). No oscillation line and PLL locked in all four. TIA gain 41.19 dB at TT −40 °C / 33.48 dB at SS / 39.49 dB at FF, phase −89.7° / −90.3° / −91.8°, image 43.5 / 43.6 / 35.7 dB, largest line at the TIA output in 10 to 30 MHz 9.5 / 1.3 / 18.7 µV. Loop opened, no input: 1.0 µV or less at the TIA output, 1.86 mV or less at the ADC input |
| Z31: whole macro with the parasitics of the new top-level wiring (extracted netlist of the new Gm layout, loop closed, RF input 1 µV) | TT −40 °C, maximum gain, 9.5 µs | Finished (Dec 9). PLL locked. The Gm oscillation line (23.69 MHz, 4.03 mV in the chip before the fix) is gone. **The extra in-band component at the ADC input remains as large as in the chip before the fix** (972 mV at 4.08 MHz, 873 mV in the chip before the fix; a 1 µV RF input should give about 380 mV). Section 7.2 |
| Z33: whole macro with the extracted netlist of the new Gm layout at minimum gain (loop closed, RF input 50 µV, no parasitics) | TT −40 °C, 9.5 µs | Finished (Dec 9). PLL locked, TIA gain 41.16 dB, phase −90.2°, image 45.9 dB, ADC input 376 / 378 mV (gain 77.55 dB, image 51.2 dB) |
| Z34 to Z42: nine whole-macro runs of the fixed version with the top-level wiring parasitics (TT −40 °C at maximum gain: no input; loop opened and no input; without the couplings of `vcm_bg`; without the couplings of the ADC output bits; without the couplings of the ADC input lines; without the ADCs. TT −40 °C at minimum gain. SS 85 °C and FF −20 °C at maximum gain) | 9.5 µs | Finished (Dec 9, 23:17 to Dec 10, 01:40). Maximum gain at TT −40 °C oscillates even with no input (634 mV at the ADC input; 1865 mV with the loop opened). The three couplings and the ADCs are not the path. Minimum gain is normal (+77.77 dB, image 51.4 dB). SS 85 °C does not oscillate. FF shows the extra component |
| Z43 to Z49: seven more runs of the same kind with no input (gain codes 111110 / 111100 / 110000, FF −20 °C at maximum gain, maximum gain without the LNA and Gm / without the mixer / with internal nodes recorded) | 7.5 µs | Done (Dec 11, 00:57 to 02:29). The disturbance at the TIA output is 100 to 200 µV regardless of the IF gain; it is not an oscillation through the IF gain. It disappears without the LNA and Gm and without the mixer (section 7.2) |
| Z50 to Z53: RF input present at gain codes 111110 and 111100, with and without parasitics | 9.5 µs | The two runs without parasitics are done (Dec 11, about 03:00): gain +101.15 / +97.99 dB, image rejection 47.8 / 46.6 dB, normal. The two runs with parasitics were stopped on Dec 11 at 03:26 because their purpose was gone (no result) |
| Z32: additional checks of the fixed version (Gm noise, 500 µs supply ramp, STA with the 3.3 V libraries, pad wiring comparison) | 4 conditions each (3 corners for STA) | Finished (Dec 8). Noise −3.7 to +1.3 %, no oscillation during the ramp, STA SS −5.39 ns (before the fix −5.22 ns), RF input and supply wiring identical, the 58 blocks other than the Gm identical, S11 −17.9 dB or better |
| Z23: slow 500 µs supply ramp (Gm alone, before and after the fix) | TT −40 °C | Done (Dec 7). Same as 50 µs: the circuit before the fix oscillates (`vcm_o` 2.13 V p-p), the fixed one stays below 0.001 mV |
| S: IF section taken out of the macro (small-signal, transient, with TIAs / ADCs / test block) | 5 conditions, maximum gain | Finished (12/4). Does not keep swinging within this part (section 7.2) |

## 13. How to reproduce

```bash
export PDK_ROOT=$HOME/pdk PDK=gf180mcuD
python3 rev5_hybrid_gmfix/scripts/gen_cells_r5.py          # schematics
xschem -n -s -q --rcfile rev5_hybrid_gmfix/xschem/xschemrc -o rev5_hybrid_gmfix/sim/netlist -N gnss_afe_analog_r5.spice rev5_hybrid_gmfix/xschem/gnss_afe_analog_r5.sch
cd rev5_hybrid_gmfix && SIDE=7200 python3 scripts/layout/top_build_r5.py      # macro (about 9 minutes)
cp layout/gds/gnss_afe_analog_r5.gds chip/ip/gnss_afe_analog_r5_0p5x1/gds/   # same for lef / spice
cd chip && nix-shell --run "make librelane PDK_ROOT=$HOME/pdk"          # default is SLOT=0p5x1 (about 65 minutes)
nix-shell --run "make sim-gl PDK_ROOT=$HOME/pdk"
cd precheck_r5_0p5x1 && nix-shell $HOME/tools/gf180mcu-precheck/shell.nix --run "PDK_ROOT=$HOME/pdk PDK=gf180mcuD python3 $HOME/tools/gf180mcu-precheck/precheck.py --input ../final_r5_0p5x1/gds/chip_top.gds --slot 0p5x1 --cob --id DEADBEEF --workers 4 --threads 1 --output chip_top.oas"
```

- **LibreLane overwrites its output directory.** Running it in the same place rewrites `chip/final_r5_0p5x1`, so write-protect it first if the submission files are to be kept. The `slot 0p5x0p5` version and the version before the fix are under `rev5_hybrid/` and are not touched by work on the fixed version.
- When the macro size changes, update the position in `rev5_hybrid_gmfix/chip/librelane/macros/macros_gnss_r5_0p5x1.yaml` and the coordinates in `config_0p5x1.yaml` and `slots/slot_0p5x1.yaml`.
- The post-extraction verification scripts are in `rev5_hybrid/scripts/pex_claude/` (shared with the fixed version). With the environment variable `R5=$HOME/GPS/rev5_hybrid_gmfix` they read the netlists and extracted netlists of the fixed version. Extraction is done with Magic, fully flat, with a 2 µm halo.
- Requirements: xschem 3.4 or later, ngspice 41 or later, Magic 8.3.709, and nix (for LibreLane and the precheck).

## 14. List of documents

**Current (rev.5, `slot 0p5x1`)** — these are in Japanese.

| Document | Content |
|---|---|
| [RESULT.md](RESULT.md) | Summary of results (section 0 is the current fixed version; sections 1 onward record the `slot 0p5x0p5` version) |
| [doc/rev5_verify_20261130.md](doc/rev5_verify_20261130.md) | Record of the extra verification: the two defects and fixes, whole-macro transients, PLL, distortion, mismatch, supply rejection, audit of the numbers |
| [doc/rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md) | Move to `slot 0p5x1`, pad assignment and fill positions, circuit changes, per-block PEX verification |
| [doc/rev5_pinout_regmap.md](doc/rev5_pinout_regmap.md) | Table of all 72 pads, SPI register, RF input matching |
| [doc/rev5_testport.md](doc/rev5_testport.md) | Test pads and probe pads, how to use them |
| [doc/rev5_schematics.md](doc/rev5_schematics.md) | Schematics drawn with wires (every cell) |
| [doc/rev5_final_audit_20261211.md](doc/rev5_final_audit_20261211.md) | 2026-12-11 independent final audit (latest PDK `18519922` / Precheck `1.8.3`, 770 FETs × 8 corners, 11-loop STB, fresh `adc2b_r5` PEX, mandatory `RFIN` DC-block, ±60 mV comparator hysteresis, next-rev improvements; Japanese) |
| [doc/rev5_review2_claude.md](doc/rev5_review2_claude.md) | Final review (schematics and layout re-inspected) and what was applied |
| [doc/rev5_review_claude.md](doc/rev5_review_claude.md) | First review and the study of the noise and gain improvements |
| [doc/rev5_hybrid_report.md](doc/rev5_hybrid_report.md), [rev5_hybrid/RESULT.md](rev5_hybrid/RESULT.md) | Verification and sign-off report (section 0 is current; the rest is the `slot 0p5x0p5` version) |
| [design_rev5_0p5x0p5.md](design_rev5_0p5x0p5.md) | rev.5 design document (section 12 covers the changes for `slot 0p5x1`) |

**Earlier designs and other material**

| Document or place | Content |
|---|---|
| [doc/report_EN.md](doc/report_EN.md) ([Japanese](doc/report.md)) | Design report for the designs before rev.5 |
| [RESUME_EN.md](RESUME_EN.md) ([Japanese](RESUME.md)) | Resume notes for the designs before rev.5 |
| [doc/report_rev1_glonass_EN.md](doc/report_rev1_glonass_EN.md) | rev.1 (study of GLONASS support) |
| `xschem/`, `scripts/`, `layout/`, `chip/`, `sim/` | Schematics, generators, layout and chip integration of the designs before rev.5 |
| `archive/` | The old `0p5x1` version, old cells, and the README files that this document replaced |
| [inductor/README.md](inductor/README.md) | Spiral inductor generation and EM simulation (not used in this chip) |
| [gds/README.md](gds/README.md) | Fill cells for the pad ring (original GDS) |
| [TESTPORT.md](TESTPORT.md) / [TESTPORT_EN.md](TESTPORT_EN.md) | Up-to-date summary of the test port (pins, test select, probe pads, expected values, bring-up order, how to check that the RF Gm does not oscillate). Covers the fixed chip |
| `TESTPORT_gemini.md` | Reference material from the test-port study (not based on the latest design; the latest is [TESTPORT_EN.md](TESTPORT_EN.md), the history of the implementation is in [doc/rev5_testport.md](doc/rev5_testport.md)) |

## 15. History

| Date | Content |
|---|---|
| 2026-11-28 | `slot 0p5x0p5` version (56 pads) completed, precheck passed |
| 2026-11-28 to 29 | Moved to `slot 0p5x1` (72 pads, placed at the north end). Noise and gain improvements (TIA feedback, added fixed-gain stages, changed LO buffer and others) raised the conversion gain with the real VCO from +11.4 to +36.9 dB, and the NF went from about 34 dB (set by the IF chain) to a chip NF of 3 to 4.5 dB (TT) |
| 2026-11-29 | Four items from the final review applied. Pad assignment matched to the COB board |
| 2026-11-30 | Seven test pads and the probe pads added (`x1_run18`), clock wire routing corrected (`x1_run19`), band-gap start-up failure fixed (`x1_run20`) |
| 2026-12-01 | Charge-pump bias start-up failure fixed (`x1_run21`). PLL lock and the path to the ADC output confirmed by whole-macro transients |
| 2026-12-02 | Audit of the numbers (a read-out error caused by the simulator's output precision was fixed), start-up Monte Carlo, stability at maximum gain, band margin at a 3.0 V supply, sensitivity to the VSS bond wire (0.25 to 1.5 nH) |
| 2026-12-03 | Whole-macro runs with parasitics at SS and FF. Frequency settling time added. Cause of the FF gain difference (about 0.5 dB) narrowed down. Whole-macro runs with device mismatch (TT, 3 samples). Whole-macro run at a 3.0 V supply (SS 85 °C). Whole-macro run at maximum gain (TT). Whole-macro runs at −40 °C (TT, SS). Investigation of the origin of the in-band component started (simulator tolerance ruled out; 7 confirmation whole-macro runs started. Survey of the same kind of coupling over all top-level nets) |
| 2026-12-04 | Four confirmation whole-macro runs finished: neither the vcm_bg path nor the output-bit path is the cause; about half remains without parasitics. At maximum gain at TT −40 °C (with parasitics) the ADC input was found to swing up to 0.4 to 1.4 V; four more runs started. Same behaviour at maximum gain at FF. The component left is the same with no RF input. Two more runs added. Analyses of the IF section alone show that it does not keep swinging (the return path is thought to be on the VCO / PLL / RF side). Updated to PDK `90e033ba`, precheck 1.8.2 and the equivalent of template 1.6.2; the current GDS passed the re-check The chip was rebuilt with the new LibreLane and PDK into a separate output directory; DRC, LVS, antenna and timing are equivalent to the current build (submission unchanged). |
| 2026-12-05 | Two whole-macro runs at maximum gain without parasitics (TT −40 °C, FF) finished: a component of the same size remains at the ADC input without parasitics (parasitic coupling in the layout is not the main cause). Three more finished (−40 °C without input and without the vcm_bg couplings, SS 85 °C): it depends neither on the input nor on vcm_bg, and is about 1/4 at SS. Removing the ADC input couplings does not change it either. The three loop-breaking runs also finished: most of it remains without the ADC. Three runs with different solver tolerances and four runs with the PLL loop opened or other gain codes started |
| 2026-12-06 | The pad-ring supply cell was split into two cells remade by the user, one for VDD (`fill10_supplyVDD`) and one for DVDD (`fill10_supplyDVDD`); one of each in each of the four ring sections (eight in total) and the chip rebuilt. DRC, LVS and precheck 1.8.2 pass and the submission was replaced. Circuit and analog supplies unchanged |
| 2026-12-06 | Six whole-macro runs finished (three gain codes, PLL loop opened, two solver tolerances). The component left follows the IF gain, and with the loop opened it collapses into one constant line at +3.715 MHz. Three more runs were started to identify the cause. |
| 2026-12-06 | The runs of the RF front end alone showed that the output common-mode loop of the RF Gm (`rf_gm`) oscillates (phase margin −23 to −34° at every corner, about 20 MHz, about 50 mV in the common mode). This is the 23.7 MHz line seen at the TIA output of the whole macro. The submission has not been changed. |
| 2026-12-07 | Seven separation runs finished: both the in-band line and the 23.7 MHz line disappear when the LNA and the RF Gm are removed. The fix of the RF Gm (compensation capacitor `XCC_CM` removed; 10 kΩ + a 35 µm square MIM capacitor from each internal output to `vbp_gm`) was put into the layout; Gm cell and macro are DRC 0 and LVS match |
| 2026-12-08 | The chip of the fixed version was built in `rev5_hybrid_gmfix` (`RUN_2026-12-08_01-06-00`). It passed DRC, LVS, antenna, timing, the gate-level simulation and the official precheck 1.8.2. Additional checks before the replacement (Gm noise, slow supply ramp, STA with 3.3 V libraries, pad wiring, block-by-block comparison, RF input match). The test-port summary ([TESTPORT_EN.md](TESTPORT_EN.md)) was written |
| 2026-12-09 | Whole-macro runs with the extracted netlist of the new layout (TT −40 °C, SS 85 °C, FF −20 °C, minimum gain) finished: no oscillation, PLL locked. **The fixed version was made the current submission** (the version before the fix stays in `rev5_hybrid/`). With the top-level wiring parasitics the extra in-band component at the ADC input at maximum gain was found to remain as large as before the fix, and nine runs to isolate it were started |
| 2026-12-10 | The nine isolation runs finished: maximum gain with the top-level wiring parasitics (TT −40 °C) is an IF-band oscillation that persists with no input. Minimum gain, and maximum gain at SS 85 °C, are normal. The ADCs, the PLL loop and the three couplings examined are not the path. The IF part alone does not oscillate, so the loop includes the RF part or the VCO. Eleven more runs started (intermediate gain codes and others) |
| 2026-12-11 | The seven whole-macro runs with no input finished: the disturbance at the TIA output (100 to 200 µV) does not depend on the IF gain, so it is not an oscillation through the IF gain (the view up to Dec 10 is corrected). It enters through the LNA / Gm and the mixer and is thought to be leakage of the 96th harmonic of the reference clock. Whether it remains in the steady state is not confirmed |
| 2026-12-11 | Intermediate gain with an RF input (two runs without parasitics) finished, normal. The remaining runs were stopped, the results summarised and the submission package (`release_20261211`) made |
| 2026-12-11 | PDK updated to `18519922`, precheck to 1.8.3 and template to 1.6.3 (evening of Dec 10). The submission GDS was re-checked with the new precheck and passed; the output OAS is identical. The Magic DRC reports 32,071 errors from new rules (slots) and others, which are not used for pass/fail; all 237 spacing errors are between fill and the fill-block layer. It was found that the Magic DRC had exited part-way in the 1.8.2 precheck runs |
| 2026-12-11 | Completed independent final audit with latest PDK `18519922` and Precheck `1.8.3` ([doc/rev5_final_audit_20261211.md](doc/rev5_final_audit_20261211.md)): 770-FET × 8-corner (incl. `FS`/`SF`, `3.0 V`, `125 °C`) DC/stress audit, 11-loop STB (incl. fixed `rf_gm` PEX), and fresh `adc2b_r5` RC-PEX from the Dec 7 layout. Identified mandatory external `RFIN` DC-blocking cap, ±60 mV SR-latch hysteresis in `sa_comp_r5`, `rf_gm` PEX minimum CMFB PM = 38.2° at TT −40 °C, residual VCO east-edge `VDDV` EM hotspot, and `TESTPORT.md` `VTN`/`VCTRL` expectation discrepancies; updated main docs |
