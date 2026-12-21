# GNSS AFE rev.5b 回路図 (線で結線した図)

2026-12-11 更新。対象は最新サインオフ版 **`rev.5b`** (`rev5_hybrid_r5b/xschem/*.sch`、GF180MCU PDK `18519922`、`gf180mcu-precheck 1.8.3` 全 17/17 PASS、slot `0p5x1`) です。`rev.5b` で実施した以下の変更をすべて反映し、全 57 枚（セル 55 枚＋チップ全体 2 枚）を再生成しています。

- **`rf_gm`**: CMFB 誤差増幅器を再設計 (`MCM1/2` = `8u/4u nf=2`, `MCMT` = `4u/2u`, `MPCM1/2` = `8u/1u nf=2`, `I_tail` = `12.5 µA`) し、全ループ PM = 56.3°〜59.4° (PEX) を確保。
- **`lna_nc_r5`**: 出力抵抗 `R2` を `W=2u L=4.63u m=32`（32 並列、1 本あたり 0.40 mA）へ増強し EM マージン > 10×。
- **`sa_comp_r5`**: SR ラッチ出力に `inv_dig` 2 段バッファ 2 組 (`XBN1/2`, `XBP1/2`) を追加し、コンパレータ出力負荷を分離（下位セル 2 → 6）。
- **`bgr_bias`**: 精度抵抗 `RVBG` / `RVCM` 両端にダミー抵抗 4 本 (`RVBG_DUM1/2`, `RVCM_DUM1/2`) を追加しダミー計 8 本へ（素子 51 → 55）。
- **チップトップ (`chip_top_r5` / `chip_all_r5`)**: 電源リング給電フィラー (`fill10_supplyVDD x4` + `fill10_supplyDVDD x4`)、`chip_core.sv` `rev.5b` (`TEST_SEL=111` 時の `AM0=1` クランプ、`VC_LO` / `I_SIGN..Q_MAG` の `inv_8` アンテナ保護バッファ) を反映。

xschem の回路図 (`rev5_hybrid_r5b/xschem/*.sch`) はネットラベルで接続してあり、人が読むには向きません。ここの図は同じ回路図から素子と接続を読み出し、**すべての信号を線で結んで**描き直したものです。

- 素子は PDK の素子 (`nfet_03v3`、`pfet_03v3`、`ppolyf_u_1k`、`cap_mim_2f0_m4m5_noshield`、`diode_nd2ps_03v3`、`diode_pd2nw_03v3`、`pnp_05p00x05p00`) で、素子名の下にモデル名、その下に W・L・nf (フィンガー数)・m (並列数) を書いてあります。抵抗と容量にはおよその値も付けています。
- 電源 (`VDD`、`VDDV`、`VSS` など) だけは線で引かず、各端子に電源記号を付けています。MOS のバルクは、ソースにつながるものはソースへ線を引き、電源につながるものは電源名を添えています。
- 各図は PNG と SVG の両方があります。大きい図（特に `chip_all_r5`）は SVG のほうが拡大して読めます。
- 図は生成時に検査しています (各ネットの線が 1 本の木になって全端子に届くこと、別のネットの線と重ならないこと)。全 57 枚すべて 0 エラーで検査を通っています。
- 図の表題は xschem の回路図の表題をそのまま使っています。表題の中の数値が古いもの (例: `tia_if` の「VCM=1.15V」。現在は 0.80 V) があるので、値は図の中の素子の W・L と本文の各文書を見てください。

## 1. チップ全体

| 図 | 内容 |
|---|---|
| [chip_all_r5.png](sch_wired_r5/chip_all_r5.png) ([SVG](sch_wired_r5/chip_all_r5.svg)) | **全体回路図 (`rev.5b`)**。パッド (72 個)、パッドリングの切離し・給電セル (`fill10_supplyVDD x4 + fill10_supplyDVDD x4`)、デジタル部 (`chip_core.sv` `rev.5b`)、アナログマクロの中の全セルを 1 枚に結線 |
| [chip_top_r5.png](sch_wired_r5/chip_top_r5.png) ([SVG](sch_wired_r5/chip_top_r5.svg)) | 上と同じ内容で、アナログマクロを 1 ブロックにまとめた見やすい版 |
| [gnss_afe_analog_r5.png](sch_wired_r5/gnss_afe_analog_r5.png) ([SVG](sch_wired_r5/gnss_afe_analog_r5.svg)) | アナログマクロ `gnss_afe_analog_r5` の最上位 (セル間の結線) |

- チップのピン名は「信号名 [辺とパッド番号]」です。番号は [bonding_0p5x1.csv](bonding_0p5x1.csv) の番号です。
- パッドセルは PDK の `gf180mcu_fd_io` と、このプロジェクトのセル (`gf180mcu_gnss_io__afe_n`、`gf180mcu_gnss_io__vddx`、`fill10_noVDD`、`fill10_supplyVDD`、`fill10_supplyDVDD`) です。パッドセルとデジタル部 (`chip_core.sv` を合成した標準セル) は中身を描かず、1 個の箱にしています。
- 南側の未使用パッド 28 個と南側の電源パッド 8 個は、それぞれ 1 個の箱にまとめています。コーナー・フィラー・シールリング・ID セルは「pad ring」の箱 1 個です。

## 2. セルの階層

字下げは「上のセルの中で使われている」ことを表します。2 回目以降に現れるセルは名前だけです。

- [gnss_afe_analog_r5](sch_wired_r5/gnss_afe_analog_r5.png) ([SVG](sch_wired_r5/gnss_afe_analog_r5.svg)): GNSS AFE rev.5 Analog Macro (Passive Mixer+TIA, Complex BPF, Maneatis VCO, BGR, DNWELL)。素子 47 個、下位セル 53 個
  - [adc2b_r5](sch_wired_r5/adc2b_r5.png) ([SVG](sch_wired_r5/adc2b_r5.svg)): 2-bit Sign/Magnitude ADC rev.5 (Preamp StrongARM, NAND SR Latch, <3.63V)。素子 30 個、下位セル 4 個
    - [nand2](sch_wired_r5/nand2.png) ([SVG](sch_wired_r5/nand2.svg)): NAND2。素子 4 個
    - [sa_comp_r5](sch_wired_r5/sa_comp_r5.png) ([SVG](sch_wired_r5/sa_comp_r5.svg)): Preamp-Isolated StrongARM Comparator rev.5 (low kickback, <3.63V stress)。素子 18 個、下位セル 6 個 (`rev.5b`: SR ラッチ出力に `inv_dig` 2 段バッファ × 2 組を追加)
      - `nand2` (上記)
      - `inv_dig` (後述)
  - [afc_dac_r5](sch_wired_r5/afc_dac_r5.png) ([SVG](sch_wired_r5/afc_dac_r5.svg)): 8-bit Unit-Resistor R-2R AFC DAC (2R = 2x 1R, weighted MSB drivers)。素子 25 個、下位セル 16 個
    - [inv_dac](sch_wired_r5/inv_dac.png) ([SVG](sch_wired_r5/inv_dac.svg)): inv_dac: CMOS inverter。素子 2 個
    - [inv_dac2](sch_wired_r5/inv_dac2.png) ([SVG](sch_wired_r5/inv_dac2.svg)): inv_dac2: CMOS inverter。素子 2 個
    - [inv_dac4](sch_wired_r5/inv_dac4.png) ([SVG](sch_wired_r5/inv_dac4.svg)): inv_dac4: CMOS inverter。素子 2 個
    - [inv_dig](sch_wired_r5/inv_dig.png) ([SVG](sch_wired_r5/inv_dig.svg)): inv_dig: CMOS inverter。素子 2 個
  - [bgr_bias](sch_wired_r5/bgr_bias.png) ([SVG](sch_wired_r5/bgr_bias.svg)): Vertical-PNP (1:8) Bandgap Reference + 8-ch Wide-Swing Cascode 50uA Current Dist。素子 55 個 (`rev.5b`: `RVBG`/`RVCM` ダミー抵抗 4 本追加で計 8 本、`R1/R2` 比最適化)
  - [cdm_clamp](sch_wired_r5/cdm_clamp.png) ([SVG](sch_wired_r5/cdm_clamp.svg)): Cross-domain CDM protection: 500 ohm series R + secondary diodes to receiver rails。素子 3 個
  - [decap](sch_wired_r5/decap.png) ([SVG](sch_wired_r5/decap.svg)): decap decoupling: 4 x 16 NMOS fingers (~38 pF)。素子 4 個
  - [decap_vco](sch_wired_r5/decap_vco.png) ([SVG](sch_wired_r5/decap_vco.svg)): decap_vco decoupling: 4 x 16 NMOS fingers (~38 pF)。素子 4 個
  - [gm_master_r5](sch_wired_r5/gm_master_r5.png) ([SVG](sch_wired_r5/gm_master_r5.svg)): Parasitic-Insensitive 4-Switch SC Master Auto-Tuner (5x5u Unit MIM + 1/2 Dummies)。素子 75 個、下位セル 16 個
    - [gm_unit_r5](sch_wired_r5/gm_unit_r5.png) ([SVG](sch_wired_r5/gm_unit_r5.svg)): Linearized MOS-Degenerated Gm Cell + Exact-Ratio 2-Pair CMFB。素子 15 個
    - `inv_dig` (上記)
    - `nand2` (上記)
    - [nor2](sch_wired_r5/nor2.png) ([SVG](sch_wired_r5/nor2.svg)): NOR2。素子 4 個
  - [if_complex_r5](sch_wired_r5/if_complex_r5.png) ([SVG](sch_wired_r5/if_complex_r5.svg)): Rev.5 Complex IF: 4th-Order Polyphase Gm-C BPF (+4.092 MHz) + I/Q VGA+DCOC。素子 18 個、下位セル 6 個
    - [cbpf_biquad1](sch_wired_r5/cbpf_biquad1.png) ([SVG](sch_wired_r5/cbpf_biquad1.svg)): cbpf_biquad1: Complex Polyphase Gm-C Biquad (C1=58u, C2=18u, shift=12/4 x 0.25Gm)。素子 20 個、下位セル 16 個
      - [gm_unit_nc_r5](sch_wired_r5/gm_unit_nc_r5.png) ([SVG](sch_wired_r5/gm_unit_nc_r5.svg)): Gm cell without CMFB (fixed-bias PMOS loads; one gm_unit_r5 per node keeps the CMFB)。素子 8 個
      - `gm_unit_r5` (上記)
    - [cbpf_biquad2](sch_wired_r5/cbpf_biquad2.png) ([SVG](sch_wired_r5/cbpf_biquad2.svg)): cbpf_biquad2: Complex Polyphase Gm-C Biquad (C1=24u, C2=38u, shift=5/8 x 0.25Gm)。素子 20 個、下位セル 16 個
      - [gm_sub_nc_r5](sch_wired_r5/gm_sub_nc_r5.png) ([SVG](sch_wired_r5/gm_sub_nc_r5.svg)): 0.25x Gm cell without CMFB (fixed-bias PMOS loads)。素子 14 個
      - `gm_unit_nc_r5` (上記)
      - `gm_unit_r5` (上記)
    - [if_pre_r5](sch_wired_r5/if_pre_r5.png) ([SVG](sch_wired_r5/if_pre_r5.svg)): IF pre-amplifier in front of the CBPF (2 x fixed All-MOS stage, +27 dB)。素子 8 個、下位セル 2 個
      - [vga_fix_r5](sch_wired_r5/vga_fix_r5.png) ([SVG](sch_wired_r5/vga_fix_r5.svg)): VGA_FIX rev.5: DC-coupled All-MOS fixed-gain stage (~14.2 dB)。素子 7 個
    - [vga_chain_r5](sch_wired_r5/vga_chain_r5.png) ([SVG](sch_wired_r5/vga_chain_r5.svg)): 3-Stage All-MOS VGA Chain + Active DCOC Loop (11..42 dB, zero inter-stage caps)。素子 15 個、下位セル 3 個
      - [vga_r5](sch_wired_r5/vga_r5.png) ([SVG](sch_wired_r5/vga_r5.svg)): VGA rev.5: DC-coupled All-MOS resistor-free gain stage (~3.6/6.0/9.1/14.2 dB)。素子 29 個
  - `inv_dig` (上記)
  - [inv_lo2](sch_wired_r5/inv_lo2.png) ([SVG](sch_wired_r5/inv_lo2.svg)): inv_lo2: CMOS inverter。素子 2 個
  - [lna_nc_r5](sch_wired_r5/lna_nc_r5.png) ([SVG](sch_wired_r5/lna_nc_r5.svg)): Noise-cancelling CG-CS balun LNA rev.5 (local IREF mirror, DNW_LNA)。素子 29 個 (`rev.5b`: 出力抵抗 `R2` を `W=2u L=4.63u m=32` へ増強)
  - [pll_core_r5](sch_wired_r5/pll_core_r5.png) ([SVG](sch_wired_r5/pll_core_r5.svg)): PLL Core rev.5 (Wide-Swing CP, R2R Buffer, VDDV-Ref Loop Filter, Static /48)。素子 0 個、下位セル 10 個
    - `cdm_clamp` (上記)
    - [cdm_clamp_hf](sch_wired_r5/cdm_clamp_hf.png) ([SVG](sch_wired_r5/cdm_clamp_hf.svg)): High-speed CDM clamp (100 ohm R + low-C diodes for 785.664 MHz LO_CK)。素子 3 個
    - [cp_r5](sch_wired_r5/cp_r5.png) ([SVG](sch_wired_r5/cp_r5.svg)): Wide-Swing Cascode Current-Steering CP + 1/2 Dummies + Rail-to-Rail Buffer。素子 32 個、下位セル 3 個
      - `inv_dig` (上記)
      - [r2r_buf](sch_wired_r5/r2r_buf.png) ([SVG](sch_wired_r5/r2r_buf.svg)): Rail-to-Rail complementary-input unity-gain buffer (0.25 V .. VDD-0.25 V)。素子 14 個
    - [div48_r5](sch_wired_r5/div48_r5.png) ([SVG](sch_wired_r5/div48_r5.svg)): Static TG /48 Divider rev.5 (785.664 MHz -> 16.368 MHz)。素子 0 個、下位セル 7 個
      - [div2_r5](sch_wired_r5/div2_r5.png) ([SVG](sch_wired_r5/div2_r5.svg)): Static TG /2 rev.5。素子 0 個、下位セル 1 個
        - [dff_st_r5](sch_wired_r5/dff_st_r5.png) ([SVG](sch_wired_r5/dff_st_r5.svg)): Static TG DFF rev.5 (zero floating nodes, high-speed Magic 8.3.709 PEX)。素子 8 個、下位セル 6 個
          - [inv_ck](sch_wired_r5/inv_ck.png) ([SVG](sch_wired_r5/inv_ck.svg)): inv_ck: CMOS inverter。素子 2 個
          - `inv_dig` (上記)
      - [div3_r5](sch_wired_r5/div3_r5.png) ([SVG](sch_wired_r5/div3_r5.svg)): Static TG /3 rev.5。素子 0 個、下位セル 3 個
        - `dff_st_r5` (上記)
        - `nor2` (上記)
      - [inv_lo1](sch_wired_r5/inv_lo1.png) ([SVG](sch_wired_r5/inv_lo1.svg)): inv_lo1: CMOS inverter。素子 2 個
      - `inv_lo2` (上記)
    - `inv_ck` (上記)
    - `inv_dig` (上記)
    - `inv_lo2` (上記)
    - [loop_filter_r5](sch_wired_r5/loop_filter_r5.png) ([SVG](sch_wired_r5/loop_filter_r5.svg)): 3rd-order passive loop filter (referenced to VDDV for Maneatis supply rejection)。素子 5 個
    - [pfd_r5](sch_wired_r5/pfd_r5.png) ([SVG](sch_wired_r5/pfd_r5.svg)): Tri-state PFD with anti-deadzone reset delay。素子 0 個、下位セル 9 個
      - [dff_r](sch_wired_r5/dff_r.png) ([SVG](sch_wired_r5/dff_r.svg)): Edge DFF (D=1) with async clear for PFD。素子 0 個、下位セル 6 個
        - `nand2` (上記)
        - [nand3](sch_wired_r5/nand3.png) ([SVG](sch_wired_r5/nand3.svg)): NAND3。素子 6 個
      - `inv_dig` (上記)
      - `nand2` (上記)
  - [pmix_iq](sch_wired_r5/pmix_iq.png) ([SVG](sch_wired_r5/pmix_iq.svg)): 25% Non-Overlapping Sub-Harmonic Passive I/Q Mixer (DC=0, DNWELL, 8-phase 785.664 MHz)。素子 33 個
  - `r2r_buf` (上記)
  - [refbuf_r5](sch_wired_r5/refbuf_r5.png) ([SVG](sch_wired_r5/refbuf_r5.svg)): Differential Limiting Reference Buffer (16.368 MHz, PSRR > 35 dB, VDDV)。素子 13 個、下位セル 2 個
    - `inv_lo1` (上記)
  - [rf_gm](sch_wired_r5/rf_gm.png) ([SVG](sch_wired_r5/rf_gm.svg)): Complementary Class-AB RF Transconductor (Vds=1.65V headroom, Rout>1.4k, AC out)。素子 33 個 (`rev.5b`: CMFB OTA を `12.5 µA / MCM1,2=8u/4u nf=2` へ再設計、補償は内部出力 2 点から `vbp_gm` へ `RM_P/N` 10 kΩ + `CM_P/N` MIM 35 µm 角)。修正前の図: [rf_gm_before_fix](sch_wired_r5/rf_gm_before_fix.png) ([SVG](sch_wired_r5/rf_gm_before_fix.svg))
  - [test_r5](sch_wired_r5/test_r5.png) ([SVG](sch_wired_r5/test_r5.svg)): Test ports: IF test bus (probe pads + 2 bond pads) and DC mux。素子 36 個、下位セル 18 個
    - `inv_dig` (上記)
    - `nand2` (上記)
    - `nor2` (上記)
    - `r2r_buf` (上記)
    - [tap_sf](sch_wired_r5/tap_sf.png) ([SVG](sch_wired_r5/tap_sf.svg)): IF test tap: TG + 2 pF + NMOS source follower (off: < 5 fF on the node)。素子 7 個
  - [tia_if](sch_wired_r5/tia_if.png) ([SVG](sch_wired_r5/tia_if.svg)): Virtual-Ground Differential TIA (PMOS-in, Rf=8k//Cf=1.5p, Diode CMFB, VCM=1.15V)。素子 43 個
  - [vc_win_r5](sch_wired_r5/vc_win_r5.png) ([SVG](sch_wired_r5/vc_win_r5.svg)): Maneatis VBP Window Comparator (HI: VBP<0.29VDD, LO: VBP>0.60VDD, ~50mV hyst)。素子 26 個、下位セル 4 個
    - `inv_dig` (上記)
  - [vco_maneatis4](sch_wired_r5/vco_maneatis4.png) ([SVG](sch_wired_r5/vco_maneatis4.svg)): 4-stage Maneatis Diff Ring VCO (785.664 MHz, 8-phase, Replica Bias, pushing < 5 MHz/V)。素子 3 個、下位セル 13 個
    - `cdm_clamp` (上記)
    - `inv_dig` (上記)
    - [lo_diff2se](sch_wired_r5/lo_diff2se.png) ([SVG](sch_wired_r5/lo_diff2se.svg)): Symmetric 50%-duty Cross-Coupled 2-phase LO buffer (785.664 MHz)。素子 22 個、下位セル 6 個
      - `inv_ck` (上記)
      - [inv_lo2n](sch_wired_r5/inv_lo2n.png) ([SVG](sch_wired_r5/inv_lo2n.svg)): inv_lo2n: CMOS inverter。素子 2 個
      - [inv_lo3p](sch_wired_r5/inv_lo3p.png) ([SVG](sch_wired_r5/inv_lo3p.svg)): inv_lo3p: CMOS inverter。素子 2 個
    - [maneatis_cell](sch_wired_r5/maneatis_cell.png) ([SVG](sch_wired_r5/maneatis_cell.svg)): Maneatis symmetric-load diff delay cell (fixed Av>2.5 + 2-bit switched MIM cap + DC bias)。素子 21 個
    - [vco_replica](sch_wired_r5/vco_replica.png) ([SVG](sch_wired_r5/vco_replica.svg)): Maneatis half-replica bias servo (locks V_low = VBP across PVT)。素子 15 個

## 3. 現行のチップでは使っていないセル

回路図は残っていますが、`gnss_afe_analog_r5` からは使われていません。

- [gm_sub_r5](sch_wired_r5/gm_sub_r5.png): 0.25x Gm Sub-Unit (exact matched scaling for complex BPF cross-coupling)

## 4. 作り方

```bash
python3 scripts/schem/wired_r5.py        # 全セル (約 2 分)
```

```bash
python3 scripts/schem/chip_top_r5.py     # チップ全体 2 枚
```

配置と配線は ELK (`scripts/schem/elk_layout.js`、`node` と `elkjs` が必要) で行っています。素子の記号は PDK の xschem 用シンボルです。回路図 (`rev5_hybrid_r5b/xschem`) を `gen_cells_r5.py` で作り直したあとに上の 2 つを流せば、図も更新されます。
