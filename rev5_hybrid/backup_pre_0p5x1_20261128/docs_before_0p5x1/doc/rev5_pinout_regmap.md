# GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`, `slot 0p5x0p5`) 56-Pin ピンアウト表・SPI レジスタマップ・評価基板ガイド

- **対象チップ**: `chip_top`（Wafer.Space `slot 0p5x0p5`, ダイ外形 **`1936.0 × 2531.0 µm`**, SealRing `26 µm`, 固定 56 パッド COB フレーム, パッド開口 `60 × 60 µm`）
- **根拠ファイル**: [chip_top.def](file:///home/noritsuna/GPS/rev5_hybrid/chip/final_r5/def/chip_top.def)、[slot_0p5x0p5.yaml](file:///home/noritsuna/GPS/rev5_hybrid/chip/librelane/slots/slot_0p5x0p5.yaml)、[chip_top.sv](file:///home/noritsuna/GPS/rev5_hybrid/chip/src/chip_top.sv)、[chip_core.sv](file:///home/noritsuna/GPS/rev5_hybrid/chip/src/chip_core.sv)、[gf180mcu_gnss_io__afe_rf.lef](file:///home/noritsuna/GPS/rev5_hybrid/chip/ip/gf180mcu_gnss_io/lef/gf180mcu_gnss_io__afe_rf.lef)
- **座標系**: ダイ左下原点 `(0, 0)`、単位 `µm`、ピン番号は反時計回り（South 西→東、East 南→北、North 東→西、West 北→南）

> [!IMPORTANT]
> **デジタル電源 `VDD / DVDD` は必ず `3.3 V`（最大 `3.63 V`）を供給してください。**
> `gf180mcu_fd_io` および `gf180mcu_fd_sc_mcu7t5v0` は 5 V 耐圧ですが、チップ内部でデジタル部出力（`IG*`, `B*`, `AFC*`, `ICP2`, `BWK`, `BWN`）がアナログマクロ `gnss_afe_analog_r5` の **3.3 V MOS ゲート**へ直接接続されています。全電源ドメイン（`VDD/DVDD`, `VDDA`, `VDDV`）を **独立 LDO による 3.3 V**（共通 GND 基準・星形配線）で給電してください。

---

## 1. 全 56 パッド物理座標・ピンアウト表（反時計回り）

### 1.1 South 辺（11 パッド、`y = 58.00 µm`、ピッチ `104.0 µm`、西→東）

| Pin# | 辺記号 | 開口中心 `(x, y)` µm | トップポート名 | 機能信号名 | 方向 / 種別 | 電源ドメイン | 備考（セル / プル設定） |
|---:|:---:|---:|---|---|---|---|---|
| 1 | `S01` | `(448.0, 58.0)` | `clk_PAD` | **`SCLK`** | IN (Schmitt) | `VDD / VSS` | SPI クロック（Mode 0, 最大 25 MHz, `in_s`） |
| 2 | `S02` | `(552.0, 58.0)` | `rst_n_PAD` | **`RST_N`** | IN (Active Low) | `VDD / VSS` | 非同期リセット（`in_c`, PU/PD なし → 外部プルアップ推奨） |
| 3 | `S03` | `(656.0, 58.0)` | `DVSS` | **`DVSS`** | PWR (GND) | `VSS` | デジタル I/O & コア GND（`dvss_pads[0]`） |
| 4 | `S04` | `(760.0, 58.0)` | `DVDD` | **`DVDD`** | PWR (**3.3 V**) | `VDD` | デジタル I/O & コア電源 3.3 V（`dvdd_pads[0]`） |
| 5 | `S05` | `(864.0, 58.0)` | `input_PAD[0]` | **`SDI`** | IN | `VDD / VSS` | SPI MOSI（MSB first, `in_c`, PU=0, PD=0） |
| 6 | `S06` | `(968.0, 58.0)` | `input_PAD[1]` | **`CS_N`** | IN (Active Low) | `VDD / VSS` | SPI チップセレクト（`in_c`, **内部 PU=1**：開放でラッチ保持） |
| 7 | `S07` | `(1072.0, 58.0)` | `bidir_PAD[0]` | **`I_SIGN`** | OUT | `VDD / VSS` | I チャネル 2-bit ADC 符号ビット（`bi_24t`, SL=1 スロースルー） |
| 8 | `S08` | `(1176.0, 58.0)` | `bidir_PAD[1]` | **`I_MAG`** | OUT | `VDD / VSS` | I チャネル 2-bit ADC 振幅ビット（`bi_24t`, SL=1） |
| 9 | `S09` | `(1280.0, 58.0)` | `bidir_PAD[2]` | **`Q_SIGN`** | OUT | `VDD / VSS` | Q チャネル 2-bit ADC 符号ビット（`bi_24t`, SL=1） |
| 10 | `S10` | `(1384.0, 58.0)` | `bidir_PAD[3]` | **`Q_MAG`** | OUT | `VDD / VSS` | Q チャネル 2-bit ADC 振幅ビット（`bi_24t`, SL=1） |
| 11 | `S11` | `(1488.0, 58.0)` | `bidir_PAD[4]` | **`CLKOUT`** | OUT | `VDD / VSS` | ADC サンプルクロック出力 `16.368 MHz`（`bi_24t`, SL=1） |

### 1.2 East 辺（17 パッド、`x = 1878.00 µm`、ピッチ `102.0 µm`、南→北）

| Pin# | 辺記号 | 開口中心 `(x, y)` µm | トップポート名 | 機能信号名 | 方向 / 種別 | 電源ドメイン | 備考 |
|---:|:---:|---:|---|---|---|---|---|
| 12 | `E01` | `(1878.0, 449.5)` | `bidir_PAD[5]` | **`SDO`** | OUT (3-state) | `VDD / VSS` | SPI MISO リードバック（`CS_N=0` で駆動, SL=1, 内部 PD=1） |
| 13–19 | `E02–E08` | `(1878.0, 551.5..1163.5)` | `nc_PAD[0..6]` | `NC` | Unused | — | 未接続アナログパッド（`asig_5p0`、開放または GND） |
| 20 | `E09` | `(1878.0, 1265.5)` | `DVSS` | **`DVSS`** | PWR (GND) | `VSS` | デジタル GND（`dvss_pads[1]`） |
| 21 | `E10` | `(1878.0, 1367.5)` | `DVDD` | **`DVDD`** | PWR (**3.3 V**) | `VDD` | デジタル電源 3.3 V（`dvdd_pads[1]`） |
| 22–28 | `E11–E17` | `(1878.0, 1469.5..2081.5)` | `nc_PAD[7..13]` | `NC` | Unused | — | 未接続アナログパッド（`asig_5p0`） |

### 1.3 North 辺（11 パッド、`y = 2473.00 µm`、ピッチ `104.0 µm`、東→西）— **RF / アナログ / PLL 主面**

| Pin# | 辺記号 | 開口中心 `(x, y)` µm | トップポート名 | 機能信号名 | 方向 / 種別 | 電源ドメイン | 備考（`afe_rf_pad` 内 GSG 配列・独立電源分離） |
|---:|:---:|---:|---|---|---|---|---|
| 29 | `N01` | `(1488.0, 2473.0)` | `VSS` | **`VSS (RF-G)`** | PWR (RF GND) | `VSS` | **RF GSG 東側 GND**（最短ボンディングワイヤで RF プレーンへ） |
| 30 | `N02` | `(1384.0, 2473.0)` | `rf_PAD` | **`RFIN`** | ANALOG IN (RF) | `VDDA / VSS` | **1575.42 MHz RF 入力**（GSG 中央、外部 2 素子 L 型整合推奨） |
| 31 | `N03` | `(1280.0, 2473.0)` | `VSS` | **`VSS (RF-G)`** | PWR (RF GND) | `VSS` | **RF GSG 西側 GND**（`N01` と対でコプレーナ GSG 形成） |
| 32 | `N04` | `(1176.0, 2473.0)` | `VDDA` | **`VDDA`** | PWR (**3.3 V**) | `VDDA` | **独立アナログ電源 3.3 V**（~42 mA、低雑音 LDO + 100 pF/10 nF/1 µF） |
| 33 | `N05` | `(1072.0, 2473.0)` | `VSS` | **`VSS (VCO-G)`** | PWR (ANA GND) | `VSS` | VCO / アナログ基準 GND（`afe_rf_pad`） |
| 34 | `N06` | `(968.0, 2473.0)` | `VDDV` | **`VDDV`** | PWR (**3.3 V**) | `VDDV` | **独立 VCO/PLL 電源 3.3 V**（~18 mA、リング分離済・専用 LDO 推奨） |
| 35 | `N07` | `(864.0, 2473.0)` | `analog_PAD[2]` | **`VCTRL`** | ANALOG OUT | **`VDDV / VSS`** | VCO 制御電圧（`VBP`）バッファモニタ出力（P1-3: `afe_rf_pad` 内蔵、`VDDV` ESD 帰属・`brk_w` で `DVDD` から分離） |
| 36 | `N08` | `(760.0, 2473.0)` | `DVDD` | **`DVDD`** | PWR (**3.3 V**) | `VDD` | デジタル電源 3.3 V（`dvdd_pads[2]`、`brk_w`/`brk_aux_e` でアナログ ESD から分離） |
| 37 | `N09` | `(656.0, 2473.0)` | `DVSS` | **`DVSS`** | PWR (GND) | `VSS` | デジタル GND（`dvss_pads[2]`） |
| 38 | `N10` | `(552.0, 2473.0)` | `analog_PAD[1]` | **`AFCOUT`** | ANALOG OUT | **`VDDA / VSS`** | 8-bit R-2R AFC DAC 出力（P1-3: `afe_aux_pad` 内蔵、**`VDDA` ESD 帰属**・`brk_aux_e` で `DVDD` から分離） |
| 39 | `N11` | `(448.0, 2473.0)` | `analog_PAD[0]` | **`REFIN`** | ANALOG IN | **`VDDV / VSS`** | **16.368 MHz 基準クロック入力**（AC 結合 1 nF、0.4〜1.8 Vpp；P1-3: `afe_aux_pad` 内蔵、**`VDDV` ESD 帰属**・`brk_aux_w` で `DVDD` から分離） |

### 1.4 West 辺（17 パッド、`x = 58.00 µm`、ピッチ `102.0 µm`、北→南）

| Pin# | 辺記号 | 開口中心 `(x, y)` µm | トップポート名 | 機能信号名 | 方向 / 種別 | 電源ドメイン | 備考 |
|---:|:---:|---:|---|---|---|---|---|
| 40–41 | `W01–W02` | `(58.0, 2081.5..1979.5)` | `nc_PAD[28..27]` | `NC` | Unused | — | 未接続アナログパッド（`asig_5p0`） |
| 42 | `W03` | `(58.0, 1877.5)` | `VDD` | **`VDD`** | PWR (**3.3 V**) | `VDD` | デジタルコア電源 3.3 V（`vdd_pads[0]`） |
| 43 | `W04` | `(58.0, 1775.5)` | `VSS` | **`VSS`** | PWR (GND) | `VSS` | デジタルコア GND（`vss_pads[0]`） |
| 44–56 | `W05–W17` | `(58.0, 1673.5..449.5)` | `nc_PAD[26..14]` | `NC` | Unused | — | 未接続アナログパッド（`asig_5p0`） |

---

## 2. 24-bit SPI レジスタマップ（Mode 0: CPOL=0, CPHA=0, MSB First）

- **書込みプロトコル**: `CS_N = 0` の間、`SCLK` 立上がりで `SDI` を 24-bit シフトレジスタ `sr` へ MSB（bit 23）から順に取込み、`CS_N` 立上がりエッジで `ctl[23:0]` へ一括ラッチ。
- **読出しプロトコル（SDO）**: `CS_N = 1` の間に自動制御状態（AGC / VCO バンド / ICP2 / ロック状態）をスナップショットし、`CS_N = 0` の間 `SCLK` 立下がりで `rd[23:0]` を MSB（bit 23）から `SDO` へシフト出力。
- **リセット初期値 (`RST_N = 0`)**: **`ctl = 24'h00_8000`**（全自動モード：`AGC=自動`, `VCO=自動`, `AFC=0x80` 中央値, `SC 帯域トリム=00` 公称 `15u`）。

### 2.1 書込みワード `ctl[23:0]`（MOSI / `SDI`）

| Bit | フィールド名 | リセット値 | 説明 |
|---:|---|---:|---|
| `23` | `MAN_VCO` | `0` | `0`: VCO バンド / `ICP2` 自動追従（`VC_HI/VC_LO` 窓比較器、2 ティック連続判定）<br>`1`: 手動モード（`ctl[7:6]`・`ctl[16]` を直接出力） |
| `22` | `MAN_AGC` | `0` | `0`: 自動 AGC（14-bit LFSR `1.0009 ms` ティック、MAG 比率 19.5%〜46.9% 目標 33%、10 段階 `gi=0..9`）<br>`1`: 手動 IF 利得（`ctl[5:0]` を直接出力） |
| `21:19` | `RESERVED` | `3'b000` | 予約（`0` 書込み） |
| `18:17` | `SC_BW_TRIM` | `2'b00` | 連続 SC 自動同調（`gm_master_r5`）帯域トリム：<br>• `00`: **公称（15 単位, `BWK=1, BWN=0`）**<br>• `01`: **広帯域（18 単位, `BWK=0, BWN=0`）**<br>• `10`: **狭帯域（12 単位, `BWK=1, BWN=1`）**<br>• `11`: 公称（`BWK=1, BWN=0`） |
| `16` | `ICP2` | `0` | チャージポンプ電流 2 倍切替（`MAN_VCO=1` 時有効） |
| `15:8` | `AFC[7:0]` | `8'h80` | 8-bit R-2R AFC DAC コード（`AFC7=ctl[15]` MSB 〜 `AFC0=ctl[8]` LSB、常時有効） |
| `7:6` | `VCO_BAND[1:0]` | `2'b00` | VCO 周波数バンド `B1=ctl[7], B0=ctl[6]`（`00` 低速 〜 `11` 高速、`MAN_VCO=1` 時有効） |
| `5:0` | `IF_GAIN[5:0]` | `6'b00_0000` | VGA 3 段利得コード `{IG3B, IG3A, IG2B, IG2A, IG1B, IG1A}`（`MAN_AGC=1` 時有効）<br>自動 AGC 時（`gi=0..9`）は `000000` → `000001` → `000010` → `000011`（リセット初期 `gi=3`）→ `000111` → `001011` → `001111` → `011111` → `101111` → `111111` の 10 ステップ |

### 2.2 読出しワード `rd[23:0]`（MISO / `SDO`）

| Bit | フィールド名 | 説明 |
|---:|---|---|
| `23` | `VCO_INWIN` | `1`: VCO 制御電圧が `VC_HI/VC_LO` ウィンドウ内（PLL ロック安定域） |
| `22` | `AGC_SETTLED` | `1`: 自動 AGC が 19.5%〜46.9% 目標窓内に収束（`MAN_AGC=1` 時は `0`） |
| `21` | `SC_TUNE_ACT` | 常時 `1`（rev.5 連続 SC 自動同調アクティブ識別ビット） |
| `20:19` | `RESERVED` | 常時 `2'b00` |
| `18:17` | `SC_BW_TRIM` | 現在設定中の `ctl[18:17]` |
| `16` | `ICP2_ACT` | 現在適用中の `ICP2`（手動時は `ctl[16]`、自動時は自動制御値） |
| `15:8` | `AFC[7:0]` | 現在設定中の `ctl[15:8]` |
| `7:6` | `VCO_BAND_ACT` | 現在適用中の VCO バンド（手動時は `ctl[7:6]`、自動時は自動選択バンド） |
| `5:0` | `IF_GAIN_ACT` | 現在適用中の VGA 利得コード（手動時は `ctl[5:0]`、自動時は `g_auto`） |

---

## 3. PCB 評価基板向け RF 入力整合・実装ガイド（パッド＋ストラップ＋ボンディングワイヤ PEX 実測）

[verify_rfin_pad_pex.py](file:///home/noritsuna/GPS/rev5_hybrid/scripts/verify_rfin_pad_pex.py) により、実際のチップ構造（`gf180mcu_fd_io__asig_5p0` の Magic 実抽出金属容量 `329.3 fF` ＋ 4×`diode_nd2ps_06v0` ＋ 4×`diode_pd2nw_06v0` ESD ダイオード ＋ `Odb.GnssAnalogStraps` 8 本並列 M2 ストラップ `1.37 Ω / 150 fF` ＋ ボンディングワイヤ `L_bw = 1.5 nH, Q = 40`）をすべて組み込んだ `1575.42 MHz` 入力整合を検証しました。

- **無整合時（チップ＋ボンディングワイヤ `1.5 nH` のみ、Magic `8.3.709` PEX）**: パッド・ESD・ストラップの並列容量により `Z_in = 25.1 - j11.8 Ω`（`TT S11 = -8.84 dB`, `SS -7.33 dB`, `FF -9.86 dB`）。
- **推奨 PCB 2 素子 L 型整合回路（標準 E24 チップ部品、0402/0201 高 Q 品）**:
  - **アンテナ / SAW 側（50 Ω）**: シャント容量 **`C_ext = 1.8 pF`**（GND へ）＋ DC ブロック容量 `100 pF`
  - **チップ `rf_PAD` (`N02`) 側**: 直列インダクタ **`L_ext = 3.6 nH`**（`Q ≥ 35 @ 1.575 GHz`、例: Murata LQW15AN3N6）
- **3 コーナー実測整合結果（`L_bw = 1.5 nH`、`1575.42 MHz`、Magic `8.3.709` PEX）**:
  - **TT**: `S11 = -8.84 dB` → **`-32.72 dB`**（`Z_in = 50.5 + j2.3 Ω`, `LNA_G = +11.52 dB`）
  - **SS**: `S11 = -7.33 dB` → **`-18.84 dB`**（`Z_in = 40.7 + j4.5 Ω`, `LNA_G = +11.19 dB`）
  - **FF**: `S11 = -9.86 dB` → **`-23.08 dB`**（`Z_in = 57.5 - j0.0 Ω`, `LNA_G = +11.80 dB`）
  - **5 ブロック RF FE 過渡変換利得 PEX（TT、`L_bw = 1.5 nH`、P0 PMOS 入力 `tia_if` + P2-3 `DNWELL` `pmix_iq`）**: 無整合 `CG(+4.092 MHz) = +16.75 dB` (`IQ_IRR = 40.7 dB`) → L 型整合後 **`+17.21 dB`**（`ph(Q-I) = -90.39°`, **`IQ_IRR = 46.2 dB`**）
- **実装ポイント**:
  - `N01` (`VSS`) – `N02` (`RFIN`) – `N03` (`VSS`) は可能な限り等長・最短（`≤ 1.5 mm`）の GSG ボンディングワイヤで PCB 50 Ω コプレーナ線路へ接続してください。
  - ボンディングワイヤ長が `1.5 nH` から ±0.5 nH ずれた場合でも、`L_ext` を `3.3〜3.9 nH` に微調整するだけで `S11 < -25 dB` に合わせ込めます。
