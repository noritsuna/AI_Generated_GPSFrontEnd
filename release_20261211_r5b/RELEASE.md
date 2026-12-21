# GNSS AFE rev.5b (`slot 0p5x1`, 2026-12-11) リリースノート

2026-12-11 の独立最終監査で特定した全課題および優先度 1〜5 の改善提案をすべて実装し、最新 PDK（`gf180mcuD` コミット `18519922fbe66f4bb44388c662ab9bb1daa19f53`）および公式 `gf180mcu-precheck 1.8.3` にて完全サインオフした `rev.5b` 提出用パッケージです。

## 成果物・SHA-256

| ファイル | サイズ | SHA-256 |
|---|---:|---|
| `layout/chip_top.oas`（提出用 OASIS） | 1.8 MB | `fa9d7a21575e25581a2d8d0992fc866e20a0ce523bd40606617ced3c9e957454` |
| `layout/chip_top.gds`（フルチップ GDS） | 129 MB | `ad520f86ee05f5299f2aae86a5b67ae7d549d491bbdfe64f2e66fe5f54108a5f` |
| `layout/gnss_afe_analog_r5.gds`（アナログマクロ GDS） | 54 MB | `1ca24fd3b7a8555371898236abb5275671c1c6eff96df798c6845f10274a50ee` |
| `layout/gnss_afe_analog_r5.lef` / `.spice` | 17 KB / 441 KB | アナログハードマクロ LEF / 抽出 SPICE |
| `precheck/precheck_1.8.3_pdk18519922_r5b.log` | — | 公式 Precheck `1.8.3` 全 17 ステージ合格ログ |

## サインオフ結果（最新 PDK `18519922` / Precheck `1.8.3`）

- **公式 Precheck `1.8.3` (`--slot 0p5x1 --cob --id DEADBEEF`)**: **17/17 ステージ合格**
  - KLayout DRC: **0** / Magic DRC: **0** / KLayout Antenna: **0** / Density: **0** / Zero-Area Polygons: **0**
- **LibreLane (`RUN_2026-12-11_06-05-50`)**: Netgen LVS **Circuits match uniquely** / KLayout XOR **0** / `make sim-gl` **PASS** (`40,375,140 ns`)
- **アナログマクロ (`1016.7 × 2088.9 µm`)**: MSLOT.1 **0** / `ir_drop3.py` 4 層 EM 解析にて `VDDA`/`VDDV` 全層 `< 2.09 mA/µm` (`85 °C` 制限以下)
- **フレッシュ RC-PEX 検証（全 8 改修ブロック）**:
  - `sa_comp_r5` / `adc2b_r5`: ヒステリシス **±60 mV → 0 mV (`< 1 mV`)**、全 6 コーナー 4/4 コード PASS
  - `rf_gm`: 真のトータルループ CMFB 位相余裕 **56.3°〜59.4°**（全 6 コーナー、GM `24.9〜27.0 dB`）
  - `bgr_bias`: 温度係数 **13.6 ppm/°C**（回路図）、PEX 5 コーナー 1 ms ランプ立上り 100% PASS
  - `lna_nc_r5`: 32 並列単位抵抗 `R2` で全 8 コーナー `on_i - d2r = +0.0 mV`、PEX `S11 = -13.0..-15.7 dB`, `Gain = +12.4..+13.2 dB`, `NF = 2.67..3.20 dB`
  - `tia_if`: 全 PMOS ミラー `L=1u` 整合（ミラー誤差 **−0.1%**）、PEX `Idd = 2.60..2.63 mA`
  - `if_complex_r5`: `VCM_IF = 0.568 VDD`（SS 3.0 V 時飽和余裕 `+267 mV`）、PEX `TT27 IRR = +46.9 dB` / `SS85 IRR = +42.6 dB`
  - `chip_core.sv`: `TEST_SEL = 111` 時 `AMUX` を `VCM_BG (0.80 V)` クランプ、ADC 出力 4 本 `inv_8` アンテナガード実装
- **エンドツーエンド全系リンク RC-PEX / 3.3 V STA / 外付け整合 S11 / 全ワイヤ結線回路図（2026-12-11 追補完了）**:
  - クローズドループ PLL 全 RC-PEX: 3 µs 以内ロック (`VBP = 1.399 V`, `f_VCO = 785.85 MHz`, 誤差 `+0.02%`)
  - 帯域内・実 VCO 駆動 6 ブロック RF FE 全 RC-PEX (`f_IF = 3.950 MHz`): `CG = +31.10 dB` (`Vs/2` 基準), `ph(Q-I) = -88.74°`, `IQ_IRR = 37.5 dB`, 10〜40 MHz 最大スプリアス `24.2 µV` (`3×f_IF`, `-57.4 dBc`, CMFB 発振ゼロ)
  - 全 10 ブロック RC-PEX ＋ `rev.5b` トップ配線寄生 50 容量: 最悪条件 TT −40 °C 最大利得・無信号にて 17〜40 MHz 最大 `35.4 µV`（旧発振 `2.8〜4.0 mV` に対し 100 倍低減・発振ゼロ）
  - 3.3 V ライブラリ STA (`OpenSTA 3.1.0`): TT `+3.06 ns` / FF `+6.64 ns` / SS 3.0 V 125 °C 同期経路 `+21.04 ns` (MET)・`RST_N` 解除のみ `-5.36 ns`（29 ns 制約適合）
  - 外付け L 整合 (`100 pF` DC ブロック + `1.8 pF` + `3.6 nH` + `1.5 nH` BW): 1575.42 MHz S11 = **TT `-33.1 dB` / SS `-19.1 dB` / FF `-23.8 dB`**
  - ワイヤ結線回路図（全 57 枚 PNG/SVG、`doc/sch_wired_r5/`）およびチップ/マクロ最新図版を再生成済み

## 基板設計・測定上の重要注意事項

1. **`RFIN` 外部 DC ブロック容量（推奨 100 pF）必須**（DC 接地厳禁）。
2. **プローブパッド中心座標**: `y = 2689.21 µm`（X 座標は従来通り `811.6..1412.2 µm`、`TESTPORT.md` 参照）。
3. **正式提出 ID**: 本パッケージの `chip_top.oas` は仮 ID `--id DEADBEEF` です。wafer.space から正式プロジェクト ID が割り当てられている場合は、`--id <正式ID>` で `precheck.py` を 1 回再実行してください。
4. 詳細は `doc/rev5_final_audit_20261211.md` 第 5 節および `README.md` を参照してください。
