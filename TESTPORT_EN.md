# GNSS AFE rev.5b (`slot 0p5x1`): test port and bring-up procedure

- **Updated**: 2026-12-11 (updated for `rev.5b`)
- **Chip**: `chip_top` / `gnss_afe_analog_r5` (GF180MCU `gf180mcuD` PDK `18519922`, 3.3 V, wafer.space `slot 0p5x1`, 72-pad COB). This is **`rev.5b`** implementing all final-audit upgrades (`rev5_hybrid_r5b/chip/final_r5_0p5x1`; macro **1016.7 × 2088.9 µm**; official Precheck `1.8.3` 17/17 PASS).
- **Scope**: the implemented test pins, the test select, the probe pads, expected values and the bring-up order. Coordinates are chip coordinates (µm, centre of the pad opening).
- **Expected values are simulation results** (after parasitic extraction). They are not measurements.
- The Japanese version is [TESTPORT.md](TESTPORT.md). The full pad table and the register map are in [doc/rev5_pinout_regmap.md](doc/rev5_pinout_regmap.md), and the verification record is in [doc/rev5_verify_20261130.md](doc/rev5_verify_20261130.md) (both in Japanese).

---

## 1. What can be observed without the test pins

| Pin | Pad (connector pin) | What it shows | What it tells |
|---|---|---|---|
| `VCTRL` | `W01` (58.0, 4613.0) (37) | VCO control voltage (buffered) | PLL pull-in, operating point |
| `CLKOUT` | `E21` (1878.0, 3549.0) (52) | ADC sampling clock `f_VCO / 48` (16.368 MHz in lock) | VCO and divider operation; `f_VCO = 48 × f_CLKOUT` |
| `AFCOUT` | `N07` (623.0, 5064.0) (39) | Output of the 8-bit R-2R DAC | SPI writes, DAC operation |
| `I_SIGN`, `I_MAG`, `Q_SIGN`, `Q_MAG` | `E28`, `E24`, `E23`, `E22` (47, 49, 50, 51) | Outputs of the 2-bit ADCs | Final output of the IF chain and the ADCs |
| `SDO` | `W08` (58.0, 3549.0) (32) | 24-bit read-back word | See the table below |

Bits of the read-back word `rd[23:0]` used during bring-up:

| Bit | Name | Meaning |
|---:|---|---|
| 23 | `VCO_INWIN` | 1: the VCO control voltage is inside the window |
| 22 | `AGC_SETTLED` | 1: the automatic gain control has settled (0 in manual mode) |
| 21 | `SC_TUNE_ACT` | Always 1 |
| 20, 19 | `VC_HI`, `VC_LO` | Window comparator outputs (control voltage above / below the window) |
| 7:6 | `VCO_BAND_ACT` | VCO band in use |
| 5:0 | `IF_GAIN_ACT` | Gain code in use |

---

## 2. Test bonding pads (7 pads)

All of them are at general-purpose (`bidir_x`) positions of the COB board. The analog test pads are the standard `asig_5p0` cell (with ESD protection).

| Pin# | Side | Opening centre (x, y) µm | Signal | Cell | COB net (connector pin) | Description |
|---:|:---:|---|---|---|---|---|
| 55 | `W11` | (58.0, 3093.0) | `ATI` | `asig_5p0` | `bidir_30` (29) | IF test bus I+ (single-ended). PMOS follower + 100 Ω |
| 56 | `W12` | (58.0, 2941.0) | `ATQ` | `asig_5p0` | `bidir_31` (28) | IF test bus Q+ (single-ended). Same as above |
| 57 | `W13` | (58.0, 2789.0) | `REFCK_T` | `bi_24t` | `bidir_32` (27) | Buffered reference clock (the 16.368 MHz that enters the PLL, inverted) |
| 27 | `E19` | (1878.0, 3245.0) | `AMUX` | `asig_5p0` | `bidir_14` (56) | DC multiplexer output (buffer + 10 kΩ) |
| 26 | `E18` | (1878.0, 3093.0) | `VBGT` | `asig_5p0` | `bidir_13` (57) | Bandgap voltage (through 100 kΩ; read it with a high-impedance voltmeter) |
| 25 | `E17` | (1878.0, 2941.0) | `IBIAS` | `asig_5p0` | `bidir_12` (58) | Copy of the bias current (sourced by a PMOS mirror; put 10 kΩ to GND and read the voltage) |
| 24 | `E16` | (1878.0, 2789.0) | `FB_T` | `bi_24t` | `bidir_11` (59) | PLL divider output (16.368 MHz, inverted) |

- `VBGT` and `IBIAS` are always present, whatever the test select.
- `REFCK_T` and `FB_T` are high-impedance only when the test select is `111`.
- `ATI` / `ATQ` and `AMUX` are isolated from the internal nodes by followers or resistors, so the pad and board capacitances do not affect reception.

---

## 3. Test select `TEST_SEL` (`ctl[21:19]`)

The SPI word is 24 bits, mode 0, MSB first. After reset it is `0x008000` (test select `000`).

| `ctl[21:19]` | IF test bus (`ATI` / `ATQ`, probe pads 2 to 5) | DC multiplexer (`AMUX`) | Test clocks | Use |
|:---:|---|---|:---:|---|
| `000` | Off | `VCM_BG` (TIA common-mode voltage) | On | After reset; normal operation |
| `001` | TIA output | `VCM_BG` | On | Looks at the RF part (LNA, Gm, mixer, TIA) |
| `010` | Off | `VTN` (filter tuning voltage) | On | |
| `011` | VGA output (ADC input) | `VCM_GM` (common-mode voltage of the Gm cells) | On | Looks at the whole IF chain |
| `100` | Off | `VTN` | On | Same as `010` |
| `101` | Off | `VCM_GM` | On | |
| `110` | Off | VCO control voltage (same signal as the `VCTRL` pad) | On | |
| `111` | Off | Clamped to `VCM_BG` (`AM0=1`, rev.5b) | Off | Quiet mode (`AMUX` never floats) |

- **Use `111` when measuring the receiver sensitivity.** This keeps the harmonics of the 16.368 MHz test clocks from coupling into the RF input.
- An IF tap is a switch, a 2 pF AC coupling capacitor and a source follower. The DC voltage is not visible there (read the common-mode voltage on `AMUX`).
- The test block draws 0.35 mA when unused (`000`) and 3.2 mA when an IF tap is on (`VDDA`).

---

## 4. Probe pads (inside the macro, one row of 7)

They are just south of the test block. Each is an 80 µm square of Metal5 with a 70 µm square opening; the pitch is 100.1 µm. The centre of the row is at **y = 2678.41 µm** (`rev.5c`). In `rev.5b` the opening centres were at y = 2688.21 µm and 1.4 µm further west than in the table below (the earlier value 2689.21 µm was 1 µm off). The Dec 8 build: 2770.81 µm.

| Position (west to east) | Signal | Opening centre x, µm | Description |
|:---:|---|---:|---|
| 1 | `VSS` | 813.0 | GND |
| 2 | IF I+ | 913.1 | IF test bus. NMOS follower + 100 Ω |
| 3 | IF I− | 1013.2 | Same as above |
| 4 | IF Q+ | 1113.3 | Same as above |
| 5 | IF Q− | 1213.4 | Same as above |
| 6 | `AMUX` | 1313.5 | Same net as the `AMUX` bonding pad |
| 7 | `VBGT` | 1413.6 | Same net as the `VBGT` bonding pad |

- The four IF pads are two differential pairs, so I and Q can be measured together with differential probes.
- The `ATI` / `ATQ` bonding pads carry I+ / Q+ through one more follower.
- On the bonding-pad side the bandwidth is set by the board and cable capacitance. Use the probe pads when the absolute amplitude matters.

---

## 5. Test path characteristics and expected values

### 5.1 Test path

| Item | Value |
|---|---|
| Gain to the probe pad (2 pF load) | −2.1 dB |
| −3 dB bandwidth at the probe pad | 86 to 143 MHz (depends on the corner) |
| Gain and phase to the bonding pad (20 pF load, 4.092 MHz) | −3.4 dB / −26° |
| DC multiplexer error | Below 2 mV |

### 5.2 Expected DC values

| Pin (test select) | Expected value | Remarks |
|---|---|---|
| `VBGT` | About 1.19 to 1.22 V | It is read through 100 kΩ, so a 10 MΩ voltmeter reads about 1 % low |
| `IBIAS` (10 kΩ to GND) | About 0.47 to 0.50 V at TT (47 to 50 µA); 0.41 to 0.55 V over the corners | |
| `AMUX` (`000`, `001`) | `VCM_BG` 0.78 to 0.80 V | |
| `AMUX` (`010`, `100`) | `VTN` about 0.94 to 0.97 V at TT (nominal `BWK=1, BWN=0`), about 1.15 V at SS, about 0.80 to 0.81 V at FF, about 0.87 V at FS, about 1.06 V at SF | If the filter tuning works, it follows a change of `SC_BW_TRIM` (note: earlier "1.05 V at TT" was from an older setting) |
| `AMUX` (`011`, `101`) | `VCM_GM` 0.568 × `VDDA` (50/88, about 1.875 V at 3.3 V in `rev.5b`; previous Dec 8 build was 0.549 × `VDDA` ≈ 1.81 V) | |
| `AMUX` (`110`), `VCTRL` | Inside the window in lock under automatic band selection (window thresholds: TT 0.985 to 1.975 V, SS 0.965 to 1.875 V, FF 1.035 to 2.085 V). Fixed band-0 simulation examples: 1.42 V at TT −40 °C, 1.92 V at FF −20 °C (fixed band-0 at SS 85 °C gives 0.55 V, below the window with `VC_HI=1`, so automatic mode steps to band 1 to 3 and locks inside the window) | Under automatic band selection it should agree with `rd[23]` = 1 and `rd[20:19]` = `00`. In `rev.5b`, quiet mode (`ctl[21:19] = 111`) keeps `AM0=1` so `AMUX` stays clamped to `VCM_BG` (0.80 V) and never floats |
| `CLKOUT`, `REFCK_T`, `FB_T` | 16.368 MHz | The PLL is locked when `REFCK_T` and `FB_T` have the same frequency |

### 5.3 Expected signal values

With 1575.42 MHz at the RF input, the IF appears at 4.092 MHz (the LO is 1571.328 MHz).

| Where (test select) | Expected value | Remarks |
|---|---|---|
| TIA output (`001`) | Gain from the RF input about 41 dB (TT −40 °C; the whole-macro runs with the extracted netlist of the new layout give 41.2 dB, 33.5 dB at SS 85 °C and 39.5 dB at FF −20 °C). 90° between I and Q | Value with 50 Ω connected directly to the macro pin. With the matching network the LNA output is about 0.4 dB lower. Add the test path gain (section 5.1) |
| VGA output = ADC input (`011`) | When the automatic gain control has settled, the amplitude at which the ADC `MAG` bits are 1 about 33 % of the time | In manual gain (`MAN_AGC` = 1) the 10 gain steps can be checked one by one |
| `I_MAG`, `Q_MAG` | About 33 % ones (target window 19.5 to 46.9 %) | `rd[22]` = 1 |

---

## 6. Bring-up order

1. **Supplies and bias.** Apply 3.3 V to `VDDA`, `VDDV` and `DVDD` (`VDDA` and `VDDV` together) and read `VBGT` and `IBIAS`. This shows whether the bandgap and the bias distribution are alive. Typical supply currents are 44 mA on `VDDA` and 26 mA on `VDDV` (TT).
2. **SPI.** Check writing and read-back, and step `AFCOUT` through the codes `0x00`, `0x80` and `0xFF`.
3. **Reference clock.** Feed 16.368 MHz into `REFIN` (AC-coupled through 1 nF, 0.4 to 1.8 Vpp) and check that 16.368 MHz appears on `REFCK_T`.
4. **PLL and VCO.** Check that `FB_T` and `CLKOUT` are at 16.368 MHz and that `rd[23]` = 1. Set `ctl[21:19] = 110`, read the control voltage on `AMUX` and compare it with the `VCTRL` pad and `rd[20:19]`. In manual mode (`MAN_VCO` = 1) the frequencies of bands 0 to 3 can also be checked.
5. **DC voltages.** Read `VCM_BG` with `000`, `VCM_GM` with `101` and `VTN` with `010` (section 5.2).
6. **No oscillation of the RF Gm (section 7).**
7. **RF to IF.** Feed a 1575.42 MHz test signal into the RF input and look at the TIA output with `001` (gain, I/Q phase) and at the VGA output with `011`. Moving the RF frequency to both sides of the LO shows the pass band at 4.092 MHz and the image rejection.
8. **ADC and automatic gain control.** Go back to `000` and look at the ratio of `I_MAG` / `Q_MAG` and at `rd[22]`.
9. **Sensitivity measurement.** Set `111` (quiet mode) first.

Usage constraints of the SPI (from the worst case at 3.0 V and 125 °C):

- Release `RST_N` and lower `CS_N` at least 29 ns before the first falling edge of `SCLK`.
- Keep `SCLK` at 12 MHz or below when reading `SDO`. Writing alone works up to 25 MHz.
- Do not set `ICP2` (`ctl[16]`) to 1 in manual mode.

---

## 7. Checking that the RF Gm does not oscillate

In the version before the fix (`rev5_hybrid/chip/final_r5_0p5x1`) the common-mode loop of the RF Gm oscillates. The following steps confirm that the fixed version does not.

| Step | Fixed version (normal) | When it oscillates (simulated values before the fix) |
|---|---|---|
| With no RF input, set `ctl[21:19] = 001` and look at the spectrum of `ATI` / `ATQ` or of probe pads 2 to 5 from 10 to 40 MHz | No line (15 µV or less at the TIA output) | A line between 19 and 25 MHz, several tens of mV single-ended at the TIA output (61 mV common mode at 24.8 MHz at TT −40 °C) |
| With no RF input and maximum gain (`MAN_AGC` = 1, `IF_GAIN` = `111111`), set `ctl[21:19] = 011` and look at 3 to 5 MHz | About 10 mV or less at the ADC input | 50 to 160 mV at the ADC input |

- **The oscillation line is a common-mode component.** It has the same sign on I+ and I−, so it is visible on the single-ended `ATI` / `ATQ` but becomes small when the probe pads are measured differentially (2.6 to 3.8 mV differential). Measure single-ended.
- **Lines at integer multiples of 16.368 MHz are not the oscillation.** They are coupling from the test clocks and `CLKOUT`. The oscillation line is not at a multiple of 16.368 MHz, and its frequency moves with temperature and supply voltage (in simulation 19 MHz at SS 85 °C and 24 to 25 MHz at TT −40 °C).
- **One line remains in the fixed version.** With the PLL locked, a line of about 10 mV appears near 3.68 MHz at the ADC input at maximum gain (about 4 µV at the TIA output, about 0.03 µV referred to the RF input). It comes from the PLL and is not a fault.
- Simulation has confirmed that a slow supply ramp (500 µs) does not start the oscillation either.
- **The values in the column "Fixed version (normal)" were confirmed by whole-macro runs with the extracted netlist of the new layout (TT −40 °C, SS 85 °C, FF −20 °C).** The largest line at the TIA output from 10 to 30 MHz was 18.7 µV, and the ADC input with no RF input was 1.9 mV or less. These runs do not include the top-level wiring parasitics.
- **The second row (maximum gain) may read higher on the real chip (2026-12-11).** In the whole-macro runs with the top-level wiring parasitics (TT −40 °C and FF −20 °C) there is no Gm oscillation line, but with no RF input a disturbance of 100 to 200 µV appears at the TIA output around 3 to 5 MHz (1 to 2 µV referred to the RF input). Its size does not depend on the IF gain; at the ADC input it becomes 0.04 to 0.11 V p-p at gain code `110000`, about 0.3 V p-p at `111100`, 0.4 to 0.7 V p-p at `111110` and 2.0 to 2.7 V p-p at `111111`. It is not an oscillation through the IF gain and is separate from the Gm oscillation. The runs cover only the first 9.5 µs after start-up, so whether it remains after the PLL has settled is not known. Judge the Gm oscillation from the first row (10 to 40 MHz).
- **How to check this disturbance on the real chip.** Terminate the RF input with 50 Ω and wait at least 1 s after the PLL has locked. With `ctl[21:19] = 001`, look at the spectrum of the TIA output from 2 to 6 MHz. If lines or humps are 20 µV or less, the disturbance exists only at start-up. If about 100 µV remains, the sensitivity may be a few dB worse. In that case, lower the amplitude of the reference clock (`REFIN`) and see whether the size changes (if it does, clock coupling is involved; the initial view that it is leakage of the 96th harmonic of the reference clock, 1571.328 MHz, is corrected because that harmonic falls to DC when the PLL is locked; see section 1 of the [audit report](doc/rev5_final_audit_20261211.md)). The automatic gain control lowers the gain from the size of the ADC output, so no limit on the manual gain is needed.

---

## 8. Nodes that are not brought out

The following nodes are on neither a bonding pad nor a probe pad, because a few tens of fF of extra parasitic capacitance would change the RF or oscillator behaviour.

1. LNA output and RF Gm output (1.575 GHz)
2. Mixer output (TIA input)
3. Internal nodes of the VCO and the 8-phase LO
4. The raw loop-filter output (use the buffered `VCTRL` pad or `AMUX` with `110`)
5. Output of the complex filter (the tap wiring would create an I/Q gain difference)

---

## 9. Related files

- Circuit: [gen_cells_r5.py](rev5_hybrid_gmfix/scripts/gen_cells_r5.py) (`tap_sf`, `test_r5`)
- Chip: [chip_core.sv](rev5_hybrid_gmfix/chip/src/chip_core.sv) (decoding of the test select), [chip_top.sv](rev5_hybrid_gmfix/chip/src/chip_top.sv)
- Bonding: [doc/bonding_0p5x1.csv](doc/bonding_0p5x1.csv), [doc/bonding_0p5x1.png](doc/bonding_0p5x1.png)
- History of the implementation and its effect on the design: [doc/rev5_testport.md](doc/rev5_testport.md) (in Japanese)
