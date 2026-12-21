# GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`) 結果まとめ — 現行は `slot 0p5x1` 版 (2026-11-29)

## 0. 現状: `slot 0p5x1` 版 (2026-11-29)

2026-11-28〜29 に、チップを縦長ハーフスロット `0p5x1` (`1936 × 5122 µm`、72 パッド COB) の北端に載せ替え、あわせて雑音と利得の対策を回路に入れました。
経緯・検証の詳細は [rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md)、レビューと対策の検討過程は [rev5_review_claude.md](doc/rev5_review_claude.md) にあります。
**この節が現在の状態です。1 節以降は `slot 0p5x0p5` 版 (2026-11-28) の記録で、当時の数値のままです。**

**2026-12-09 追記: 現行の提出物は、RF 用 Gm の同相ループの発振を直した修正版 (2026-12-08) です。** 置き場所は `rev5_hybrid_gmfix/` で、修正前の版は `rev5_hybrid/` に残してあります。最新の状態は [README.md](README.md)、修正の内容は [rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md) の 7.16 節と [rev5_verify_20261130.md](doc/rev5_verify_20261130.md) の 9.6 節にあります。

| 現行の成果物 (修正版) | パス | SHA-256 |
|---|---|---|
| プリチェック 1.8.2 通過 OASIS (1.8 MB) | `rev5_hybrid_gmfix/chip/precheck_r5_0p5x1/chip_top.oas` | `4df0c3206a1ca5b5dba463d76b5a6c4b5b6d7ec2595e15eaddf018fa6818053b` |
| チップ全体 GDS (134 MB) | `rev5_hybrid_gmfix/chip/final_r5_0p5x1/gds/chip_top.gds` | `abb3b62b661696e0489ae983bd941b375e7930c00c1037d14eca3ecbf8c698ad` |
| アナログマクロ GDS (55 MB、1014.6 × 2006.3 µm) | `rev5_hybrid_gmfix/layout/gds/gnss_afe_analog_r5.gds` | `011b7c1a58cf61cb84b1cf30c8a177255daa859a8948d273568081a2747da3a7` |

LibreLane `RUN_2026-12-08_01-06-00`: DRC・アンテナ・密度・XOR 0、LVS 一致、セットアップ +0.59 ns、ホールド +0.49 ns。プリチェック `RUN_2026-12-08_02-24-44` 合格。0.2 節と 0.3 節は 2026-12-01 の版 (`x1_run21`) の記録です。

### 0.1 `0p5x0p5` 版からの変更

| 分類 | 変更 | 目的 |
|---|---|---|
| フレーム | `slot 0p5x1`。設計はダイの北端 (`y ≥ 2475 µm`、ダイ高さの上側 52 %)。使うパッドは北辺 8 個と東西辺の北から各 14 個 (テスト用 7 個と、切り離した COB 電源位置を含む)。南側のコアと 48 パッドは別設計用に空けてある | 同じダイに別設計が載るため |
| パッド | 北辺は 1 ブロック `gf180mcu_gnss_io__afe_n` (西→東: `REFIN AFCOUT VDDV VSS (COB の電源位置: 切離し) VDDA RF VSS`)。SPI 系は西辺、I/Q 出力と `CLKOUT` は東辺、`VCTRL` は西辺最上段。wafer.space 標準 COB 基板 (run-2 `0p5x1-cob`) の GND 位置には GND パッドを置き、**COB の電源位置は使わない** (標準の電源パッドセルを置いて `fill10_noVDD` で切離し)。当設計の電源は汎用配線の位置のパッド (I/O パッドの位置を標準の電源パッドセルに置き換え) から入れる。COB の電源位置で分かれたリングの 4 区間には電源供給用 fill (`fill10_supplyVDD`) を入れてコアの VDD リングから給電する (fill の位置は `doc/rev5_0p5x1_frame.md` 3 節)。南側の COB 電源・GND 位置 10 か所は標準の電源パッドセル | 北辺のパッドが 11 → 8 個に減ったため |
| `tia_if` | 帰還 `1 kΩ // 8 pF` → `8 kΩ // 1.5 pF` | フィルタ前の利得を上げて NF を下げる |
| `if_pre_r5` (新規) | CBPF の前に固定利得 2 段 (+27 dB)。`vga_chain_r5` の固定段 `XV4` は削除 | 同上 (CBPF の雑音 170 nV/√Hz が NF を決めていた) |
| `cbpf_biquad1/2` | 積分容量の一部を接地容量にし、同相帰還を 1 ノード 1 個に整理 | 過渡解析でだけ現れる同相発振 (約 100 MHz) の解消 |
| `vga_chain_r5` | DCOC 差動対を `2/4 µm・12.5 µA` → `16/1 µm・100 µA` | 出力オフセット (ばらつきで σ 148 mV) の低減 |
| `bgr_bias` | `VCM_BG` を `1.15 V` → `0.80 V` (`RVCM` 2 × 48 → 2 × 33.4 µm) | ミキサスイッチの導通時間を延ばす |
| `lo_diff2se` | 最後の 2 段を `inv_lo2n` (8/9 µm)・`inv_lo3p` (4.5/16 µm) にして LO デューティを 45〜49 % → 51〜58 % に。分周器クロックは偏らせる前の段から `inv_ck` で取り出し (ポート `CKO`) | 実 VCO 駆動での変換利得の回復 |

SPI レジスタとデジタル論理 (`chip_core.sv`) は、載せ替えの時点では変えていません。2026-11-30 のテストポート追加で、`ctl[21:19]` (テスト選択) と `rd[20:19]` (窓比較器の出力) を追加しました。

### 0.2 成果物と SHA-256 (2026-12-01 の版の記録)

| 成果物 | パス | SHA-256 |
|---|---|---|
| Precheck `1.8.1` 通過 OASIS (1.8 MB) | `rev5_hybrid/chip/precheck_r5_0p5x1/chip_top.oas` | `b19755c32c043dbc3eb33230b726ac56cd71b42966628cbc9496d7f34ac308f0` |
| LibreLane フルチップ GDS (133 MB) | `rev5_hybrid/chip/final_r5_0p5x1/gds/chip_top.gds` | `f64013035fd0554125a494acfc0620afda91b1c94d9d1aed8059ca4133d67bdd` |
| アナログマクロ GDS (55 MB、LEF `1014.60 × 2010.50 µm`) | `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds` (写し: `rev5_hybrid/chip/ip/gnss_afe_analog_r5_0p5x1/`) | `dd5d9a132d63961ef45d708de4078e85d10d6982ac123f374ac1fafe4ca20b74` |
| ピン配置・レジスタマップ | [rev5_pinout_regmap.md](doc/rev5_pinout_regmap.md) (72 パッド版) | — |
| 全体図 | `doc/rev5_hybrid_chip_0p5x1.png` | — |

`0p5x0p5` 版の成果物 (`rev5_hybrid/chip/final_r5`、`precheck_r5`、`chip/ip/gnss_afe_analog_r5/`) は変更していません (GDS `97fe5da8ec5e…`、OASIS `735c0b8008fa…`)。

### 0.3 サインオフ結果 (2026-12-01 の版の記録。LibreLane `x1_run21`、Precheck `RUN_2026-12-01_04-56-16`)

**2026-11-30: テストピン 7 本とプローブパッド 1 列を追加しました** ([rev5_testport.md](doc/rev5_testport.md))。SPI に `ctl[21:19]` (テスト選択) と `rd[20:19]` (窓比較器の出力) が増え、マクロは 1004.9 × 1710.2 → 1014.6 × 2007.0 µm (南へ 297 µm) になりました。リセット後の値 (`000`) では従来と同じ動作です。下の表はこの版の結果です。

**2026-11-30 (採用後の点検、`x1_run19`)**: 採用版の最上位配線を点検し、テスト用に引いたクロック線 (`fb`、`refck_a`) が IF 信号・同調回路の同相基準と並走していた箇所を、配線ルールの追加で離しました。マクロの外形・ピン位置・電源メッシュ、チップのゲートレベルネットリストと SPEF は `x1_run18` と同一で、変わったのはマクロ内の信号配線だけです (詳細は [doc/rev5_testport.md](doc/rev5_testport.md) 7.1 節)。

**2026-12-01 (`x1_run21`)**: 全系を 1 本で流す過渡解析で、**チャージポンプのバイアス回路に起動回路がなく、PLL の立上がりがリーク電流頼みになっている不具合**を見つけて直しました (それまでは電源投入から PLL が動き出すまで常温で約 1.2 ms、−40 °C で 10〜60 ms)。`cp_r5` にトランジスタを 1 個追加し、電源の立上がりと同時に起動します。対策後のマクロの全系過渡解析では、TT・SS・FF とも電源投入から 3 µs 以内に PLL がロックし、ADC の出力まで信号が通りました (3.7 節)。マクロは高さが 3.5 µm 増えて 1014.6 × 2010.5 µm (北端と北側の端子位置は同じ)。LibreLane・LVS・プリチェックを通し直しています ([rev5_verify_20261130.md](doc/rev5_verify_20261130.md) 3 節)。`0p5x0p5` 版には同じ回路が残っています。

**2026-11-30 (追加検証、`x1_run20`)**: 未実施だった検証を行い、**素子のばらつきでバンドギャップが起動しないチップが出る不具合** (TT で 40 回中 16 回) を見つけて直しました。起動回路が見る信号を枝電流から出力電圧 `VBG_MON` に変えただけで、マクロの外形・ピン位置、チップのネットリストは `x1_run19` と同じです。PLL の位相余裕、歪み、ESD 経路、全系の過渡解析の結果とあわせて [doc/rev5_verify_20261130.md](doc/rev5_verify_20261130.md) にまとめました。**`0p5x0p5` 版は同じ不具合を持ったままです。**

最終レビュー ([doc/rev5_review2_claude.md](doc/rev5_review2_claude.md)) の指摘のうち 4 件を反映した版です (2026-11-29): VDDV の電源引き込み口の補強、VDDV のデカップリング容量 2 → 4 段、Gm-C フィルタの同相電圧 VDD/2 → 0.549·VDD、LNA の CS 段のバイアス (電源依存 +13.7 → +1.8 %/V)。マクロは南へ 22.8 µm 伸びました。あわせて VCO の東端の電源メッシュを補強し、電源の電流密度は M2・M3 込みの計算で上限内です (VDDV の M4 だけ 2.12 mA/µm で上限 2.09 とほぼ同値)。IF 部・LNA・RF 部の PEX 結果は反映前とほぼ同じです (同文書 7 節)。


| 項目 | 結果 |
|---|---|
| マクロ: Magic DRC / Netgen LVS / `MSLOT.1` | 0 / 一致 / 全層 0 |
| マクロ配置 | `[461.9, 2645.61]`、`FN`。コア領域 `[410, 2532.16]–[1526, 4680]` |
| LibreLane: KLayout DRC / Magic DRC / 配線 DRC | 0 / 0 / 0 |
| LibreLane: アンテナ / 密度 / XOR | 0 / 0 / 0 |
| LibreLane: Netgen LVS | 一致 (`Circuits match uniquely.`) |
| Post-PnR STA (9 コーナー、4.5〜5.5 V) | セットアップ違反 0 (最悪 +0.73 ns)、ホールド違反 0 (最悪 +0.46 ns)、スルー違反 0、最大容量超過 26 件 (パッド端子と、クロック系・テスト用クロックのバッファ) |
| STA (3.3 V 系ライブラリ: SS 125 °C 3.0 V / TT 3.3 V / FF −40 °C 3.6 V) | セットアップ −5.22 / +3.13 / +6.67 ns、ホールド +3.38 / +1.54 / +0.76 ns。SS の違反は `RST_N` 解除の 5 経路だけで、使い方の制約で回避 (下記) |
| COB 基板との照合 | COB の GND 位置には GND パッド、COB の電源位置は切離し (当設計の領域 5 か所) か南側用の標準電源パッド (3 か所)。衝突なし (`doc/bonding_0p5x1.csv`) |
| cocotb (SPI・BWK/BWN・AGC・VCO) | RTL 合格、ゲートレベル合格 |
| 公式 Precheck `1.8.1` (`--slot 0p5x1 --cob`) | 合格 (サイズ一致、72 パッドのマスク照合一致、密度 0、アンテナ 0、Magic DRC 0、KLayout DRC 0) |
| マクロ IR ドロップと電流密度 (`ir_drop3.py`、M2 / M3 込み、実電流) | `VDDA` (49.4 mA) 19.0 mV・最大 1.31 mA/µm、`VDDV` (27.8 mA) 33.0 mV・M4 1.79 / M5 1.72 mA/µm、`VSS` (77.4 mA) 20.2 mV・M5 2.78 mA/µm。上限 (M1〜M4 2.09、M5 4.5 mA/µm) 以内 |

### 0.4 PEX 検証結果 (新レイアウト、TT / SS / FF)

コーナーは TT (27 °C、3.3 V)、SS (85 °C、3.135 V)、FF (−20 °C、3.465 V)。寄生抽出は Magic、全平坦、ハロー 2 µm。

| 項目 | TT | SS | FF |
|---|---|---|---|
| IF 部 利得 (TIA 出力 → ADC 入力、最小〜最大) | 35.0〜66.6 dB | 34.3〜66.5 dB | 35.6〜66.5 dB |
| IF 部 −3 dB 帯域 (最大利得) | 2.07〜6.46 MHz | 1.85〜5.96 MHz | 2.35〜7.06 MHz |
| IF 部 イメージ除去 | 42.1 dB | 46.4 dB | 39.4 dB |
| IF 部 雑音 (TIA 出力換算、4.092 MHz) | 10.0 nV/√Hz | 9.8 | 9.8 |
| IF 部 出力オフセット σ (最大利得、回路図 MC 40 回) | 16.7 mV | 16.7 mV | 16.7 mV |
| VCO: 785.7 MHz になる帯域 / VBP | 1 / 1.411 V | 3 / 1.124 V | 0 / 1.918 V |
| LO デューティ (8 相) | 53.8〜54.6 % | 55.1〜57.7 % | 51.0〜52.0 % |
| RF 部 変換利得 (実 VCO 駆動、RF 入力 → TIA 出力) | +36.93 dB | +32.92 dB | +38.71 dB |
| RF 部 I/Q イメージ除去 / 位相差 | 54.0 dB / −90.1° | 40.5 dB / −91.1° | 48.4 dB / −90.3° |
| PLL 閉ループ (VBP = VDD から起動) | 785.95 MHz (+0.04 %、6 µs) | 785.55 MHz (−0.015 %、約 8 µs で収束) | 785.64 MHz (−0.003 %、6 µs) |
| 分周器 (SS、VBP 固定) | — | 1116 MHz まで正しく 48 分周 | — |
| 全系の利得 (RF 入力 → ADC 入力) | 72.0〜103.5 dB | 67.2〜99.5 dB | 74.3〜105.2 dB |
| チップ NF の見込み | 3.1〜4.5 dB | 4.6〜7.5 dB | 2.7〜3.4 dB |

- 全系の利得と NF は、IF 部と RF 部の個別の PEX 結果を掛け合わせた値です。NF は「LNA の NF 2.2 dB + TIA の雑音 + IF 部の雑音」の概算で、RF トランスコンダクタとミキサ自身の雑音は含めていません。
- 必要な総合利得はアクティブアンテナ時 約 84 dB、パッシブアンテナ時 約 100 dB です。
- `0p5x0p5` 版は、実 VCO 駆動の変換利得が +11.4 dB、IF 系の雑音だけで NF 約 34 dB でした。

### 0.5 未実施・注意点

- 全系を 1 本で流す PEX 過渡解析、帯域の自動選択、大信号での歪み、動作点のばらつき (モンテカルロ)、PLL の帯域と位相余裕、`REFIN`/`AFCOUT` の ESD 経路は 2026-11-30 に行いました ([doc/rev5_verify_20261130.md](doc/rev5_verify_20261130.md))。位相雑音の見積り・基準スプリアス・PSRR、ミスマッチ込みのイメージ除去、SS / FF での回路全体のばらつき、帯域自動選択のアナログ側の過渡確認も行いました (同じ文書の 9 節)。残っているのは、フリッカ雑音を含む位相雑音、RF 部の電源除去、雑音を含む全系の過渡解析、デジタル部とアナログ部を 1 本にした過渡解析です。
- **SPI の使い方の制約 (3.0 V・125 °C の最悪条件から)**: `RST_N` の解除と `CS_N` の立ち下げは最初の SCLK 立ち下がりの 29 ns 以上前に行う (`x1_run21` で 27 ns から変更。必要な時間は 28.0 ns)。読み出し (SDO) を使うときの SCLK は 12 MHz 以下 (SDO は SCLK 立ち下がりから最大 33.4 ns 後に確定)。テストポート追加前 (`x1_run13`) は 25 ns / 15 MHz / 26.6 ns でした。書き込みだけなら 25 MHz。
- RF 入力の整合は計算し直しました (ボンドワイヤ 1.5 nH のとき、シャント 1.8 pF + 直列 3.3〜3.6 nH で S11 ≤ −21 dB)。ただし標準 COB 基板の配線とコネクタの寄生は含んでいません。標準 COB 基板では RF 信号が汎用配線とコネクタを通るので、実測で合わせる必要があります。
- ボンディング表と図は `doc/bonding_0p5x1.csv`・`.png` です。当設計の電源 (`VDDA`、`VDDV`、`DVDD` 4 個) と北辺東端の VSS は、標準 COB 基板では汎用配線に出ます。マザーボード側で該当するコネクタピンに 3.3 V / GND をつなぎます (ピン番号は `doc/rev5_pinout_regmap.md` 1.5 節)。LibreLane の IR ドロップ解析は、南側のパッドリングを分離した構成では接続検査がエラーになるため実行から外しています (`Makefile` の `SLOT_OPTS`)。
- 南側の別設計との結合方法 (未使用パッド、ダミーメタル、電源リング) は未定です。

### 0.6 再現手順 (`slot 0p5x1`)

```bash
python3 rev5_hybrid/scripts/gen_cells_r5.py          # 回路図
xschem -n -s -q --rcfile rev5_hybrid/xschem/xschemrc -o rev5_hybrid/sim/netlist -N gnss_afe_analog_r5.spice rev5_hybrid/xschem/gnss_afe_analog_r5.sch
cd rev5_hybrid && SIDE=7200 python3 scripts/layout/top_build_r5.py      # マクロ (約 9 分)
cp layout/gds/gnss_afe_analog_r5.gds chip/ip/gnss_afe_analog_r5_0p5x1/gds/   # lef / spice も同様に複製
cd chip && nix-shell --run "make librelane PDK_ROOT=$HOME/pdk"          # 既定は SLOT=0p5x1 (約 65 分)
nix-shell --run "make sim-gl PDK_ROOT=$HOME/pdk"
cd precheck_r5_0p5x1 && nix-shell $HOME/tools/gf180mcu-precheck/shell.nix --run "PDK_ROOT=$HOME/pdk PDK=gf180mcuD python3 $HOME/tools/gf180mcu-precheck/precheck.py --input ../final_r5_0p5x1/gds/chip_top.gds --slot 0p5x1 --cob --id DEADBEEF --workers 4 --threads 1 --output chip_top.oas"
```

マクロの寸法が変わったときは、`chip/librelane/macros/macros_gnss_r5_0p5x1.yaml` の位置 (東端 1476.5 µm、上端 4652.61 µm を保つ) と、`config_0p5x1.yaml`・`slots/slot_0p5x1.yaml` の座標を合わせ直します。PEX 検証のスクリプトは `rev5_hybrid/scripts/pex_claude/` にあります。`SLOT=0p5x0p5` を付ければ旧版の構成でも実行できます。

---

# 以下は `slot 0p5x0p5` 版 (2026-11-28) の記録

(元の表題: GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`, `slot 0p5x0p5`) Phase 1〜4＋最終監査修正 テープアウト完了結果まとめ)

- **更新日**: 2026-11-28（最終監査 P0 / P1-1〜P1-3 / P2-2〜P2-4 / P2-6 全 8 項目修正 ＋ Magic `8.3.709` PEX 最適化 ＋ Wafer.Space PDK `2fdf40d5` / Template `1.6.1` / Precheck `1.8.1` 再サインオフ完了）
- **対象 PDK / ツール / スロット**: GlobalFoundries GF180MCU (`gf180mcuD`, `PDK_COMMIT = 2fdf40d5736413bb321c31418462aefc17b919b8`, 3.3 V, 5-metal) / `Magic 8.3.709` / `gf180mcu-project-template 1.6.1` (`01a69b1`, LibreLane `2221a87e` / `nix-eda 7.21.0`) / `gf180mcu-precheck 1.8.1` (`493be69`) / Wafer.Space **`slot 0p5x0p5`** (`1946 × 2518 µm`, 固定 56 パッド COB)
- **既存資産の保全**: `GPS_v3/`・`chip/final/`（v1 テープアウト）・`chip/final_v2*` は一切変更せず、ハイブリッド rev.5 の全成果物は `rev5_hybrid/`（チップ統合 `rev5_hybrid/chip/`）および `doc/rev5_hybrid_report.md` / `doc/rev5_hybrid_chip_0p5x0p5.png` に格納。
- **全 4 フェーズ＋最終監査 8 項目修正完了（P2-1 / P2-5 は意図的に対象外）**:
  1. **P0（`tia_if` コールドスタートデッドロック & CMFB 発振根治）**: PMOS 入力 1 段目＋RC 補償 1 段目 CMFB（`PM 56.7°〜58.9°`）＋ダイオードクランプ・リードゼロ 2 段目 CMFB（`PM 61.9°〜73.6°`）へ刷新。全 5 コーナー＋Magic `8.3.709` RC PEX で `5 µs uic` / `1 ms` 緩立上り・`±100 mV` VCM ステップ・`±500 mV` ブロッカ復帰を全通過（`Z_in = 27.8〜30.0 Ω`）。
  2. **P1-1（`vco_maneatis4` OFF 浮遊ノード解消＋Magic `8.3.709` PEX 最適化）**: `VDC = VDD/2` と対称 DC バイアススイッチ 8 個/セルを追加し浮遊ノード・順バイアス・過電圧を完全解消。さらに Magic `8.3.709` の厳密寄生 R/C 抽出に合わせ `MP=14u/MN=32u/MTAIL=192u`＋`S1_t..S4_t: 3T NONECK` へ再最適化し、**フル RC PEX で `SS 85 °C B=3 VBP=1.0 V = 888.6 MHz`（`+13.1%` 余裕）**・`FF -20 °C B=0 VBP=2.2 V = 516.4 MHz` を達成。
  3. **P1-2（トップ配線クロストーク `SEP` 強化）**: `fs <-> aip/ain/aqp/aqn`、`i_win <-> vmon/VCTRL`、`i_gm <-> i_vco` の結合容量をすべて `< 0.5 fF` へ抑圧。
  4. **P1-3（`REFIN` / `AFCOUT` / `VCTRL` ESD 電源分離）**: 7-pad `gf180mcu_gnss_io__afe_rf`（`VCTRL`→`VDDV`）＋2-pad `gf180mcu_gnss_io__afe_aux`（`REFIN`→`VDDV`, `AFCOUT`→`VDDA`）＋4 箇所リングブレーク（`brk_aux_w/e`, `brk_w/e`）＋`REFIN` M2→`Via2_2X2`→M3 専用ブリッジで全 56 COB 座標 `0.000 µm` 誤差のままデジタル `DVDD` から完全分離（フルチップ LVS = `0`）。
  5. **P2-2 / P2-3 / P2-4 / P2-6**: `gm_sub_r5` 縮退 MOS を `W=1u/L=2u` 4 直列整合（CBPF IRR `40.6 dB`）、`pmix_iq`＋`refbuf_r5` へ `DNWELL` 追加（計 **8 独立 `DNWELL` 島**）、`chip_top.sdc` へ `cs_n_clk` (200 ns, async) と `bidir_PAD[0..4]`（`fs_clk` 基準）を追加＋`u_sdo_oe_inv` (`inv_8`) で全 9 コーナー Max Slew `0`、`bgr_bias` ダミー抵抗 4 本追加・`power_mesh2` `PROTECT` 最適化（`VDDA` M4 EM `2.39 → 1.64 mA/µm`）・`Metal*_BLK` ノッチ整形により **LibreLane `Magic.DRC = 0`（旧 172 → 0）** を達成。
  6. **Magic `8.3.709` 連結 PEX で検出した `div48_r5` / `pll_core_r5` SS 85 °C 速度修正**: 最終連結チェックで発覚した旧 `inv_ck (L=0.45u)`＋`500 Ω` `XCL` による `SS 85 °C 785.664 MHz` 分周失敗を、`inv_ck (4u/8u, L=0.28u)`＋前段 TG 拡幅＋高速 `cdm_clamp_hf (100 Ω)` で根治。**Magic `8.3.709` フル RC PEX で `SS 85 °C 1000 MHz OK`（`+27.3%` 余裕）・`TT 1200 MHz OK`、閉ループ PLL コールドスタート `< 5 µs` ロック（`785.55 MHz`, 誤差 `-0.02%`）** を実証。
- **最終提出アーティファクト & SHA-256**:
  - **Wafer.Space Precheck `1.8.1` 通過 OASIS（提出推奨、`1.3 MB`）**: `rev5_hybrid/chip/precheck_r5/chip_top.oas`
    - SHA-256: `735c0b8008fa7707ba763332691b26e7fd966ec1166a4bd75738af5c3a882df9`
  - **Wafer.Space Precheck `1.8.1` 通過 GDS (`98 MB`)**: `rev5_hybrid/chip/precheck_r5/runs/RUN_2026-11-28_07-04-46/final/gds/chip_top.gds`
    - SHA-256: `3b0b2bb2739f850209150035386f84ce7e436d7076ad8e8eaea1b158bd68f2f6`
  - **LibreLane 最終フルチップ GDS (`98 MB`)**: `rev5_hybrid/chip/final_r5/gds/chip_top.gds`
    - SHA-256: `97fe5da8ec5e052b471ea948cd703435322669e772d9bc2c8ac3b61a6626c7f3`
  - **アナログハードマクロ GDS (`46 MB`)**: `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds`（LEF `1005.20 × 1489.20 µm`, 8 `DNWELL` 島, RF/VCO 4 ブロック `Metal1_BLK〜Metal5_BLK` 付与済；自立コピー `rev5_hybrid/chip/ip/gnss_afe_analog_r5/`）
    - SHA-256: `5408d8012f34e48bfc7453271dc67d01cdc62342033f8dd60e883b4c644d28bb`
  - 詳細レポート・56-pin ピンアウト & SPI レジスタマップ・レンダリング画像: `doc/rev5_hybrid_report.md`、`doc/rev5_pinout_regmap.md`、`doc/rev5_hybrid_chip_0p5x0p5.png`

---

## 1. ハイブリッド構成（rev.5 抜本アナログ刷新 × Claude `v2e/v2f` インフラ）

| 領域 | 採用内容 |
|---|---|
| **アナログ回路（rev.5 全 47 セル）** | 1:8 縦型 PNP `bgr_bias` + 8ch ワイドスイング・カスコード電流分配、相補 Class-AB `rf_gm` + 25% 非重複サブハーモニック・パッシブミキサ `pmix_iq` + 仮想接地 `tia_if`、4 次複素ポリフェーズ Butterworth $G_m$-C BPF (`cbpf_biquad1/2`) + 寄生不感 4-SW SC 自動同調 (`gm_master_r5`, `BWK/BWN`)、4 段無抵抗 All-MOS VGA + Active DCOC (`vga_chain_r5`)、Maneatis 4 段対称負荷差動リング VCO (`vco_maneatis4`) + ハーフレプリカ・サーボ + 50%-duty クロスカップル `lo_diff2se`、ワイドスイング・カスコード `cp_r5` + `r2r_buf`、差動リミッタ `refbuf_r5`、ソフトスルー静的 TG `div48_r5`、プリアンプ分離 StrongARM + NAND SR + 24 単位抵抗 `adc2b_r5`、単位抵抗 R-2R `afc_dac_r5`、Maneatis VBP 窓比較器 `vc_win_r5`、19 箇所 `cdm_clamp` |
| **デジタル部 (`rev5_hybrid/chip/src/chip_core.sv`)** | 24-bit SPI Mode 0 送受信・リードバック (`SDO`)、14-bit LFSR ティックによる自動 AGC（ゲイン 0〜9）・自動 VCO バンド/ICP2 選択（`VC_HI/VC_LO`、`u_vc_lo_in` `inv_8` アンテナ保護付）、連続 SC 自動同調帯域トリム (`ctl[18:17]` → `BWK/BWN`: リセット `00` = 公称 15u `BWK=1, BWN=0`) |
| **物理・検証インフラ（`v2e/v2f` 統合 + 拡張）** | 実寸 `ad/as/pd/ps` (`0.53 / 0.445 µm`)、Python 自動配置配線 (`auto_r5.py`)、**6 独立 `DNWELL` 島**（`DN.3` 準拠の連続外周 `PCOMP` P 基板ガードリング付）、ファウンドリ準拠 **3×3 コモンセントロイド縦型 PNP**（`PP.5dii` / `PP.2` 準拠）、ネイティブ ESD ダイオード、厳密 **5×5 µm 単位 MIM アレイ**、`power_mesh2.py`、`mslot_check.py`、`ir_drop.py (ENTRY=pins, RSH5=0.049)`、`top_wires.py`、双方向 `SEP`、固定 56-pad 北辺 `EDGE_PINS`、`Odb.GnssAnalogStraps` |

---

## 2. Phase 4 フルチップ統合・サインオフ & Wafer.Space Precheck 最終結果

| 検証項目 | 実測結果 | 判定 |
|---|---|---|
| **アナログマクロ外形 (`gnss_afe_analog_r5`)** | **LEF `1005.20 × 1489.20 µm`**（配線後 `1014.2 × 1489.0 µm`、`slot 0p5x0p5` 上限 `1022.4 × 1500.5 µm` 内、`ORIGIN 0 0`、`PR_bndry 0/0` 完備） | **PASS** |
| **チップ内マクロ配置 (`macros_gnss_r5.yaml`)** | `[472.1, 572.4]`, `orientation: FN`（右端 `1477.30` / 上端 `2061.60 µm`、南側デジタル帯 `129.4 µm`） | **PASS** |
| **北辺アナログ直結 (`Odb.GnssAnalogStraps`)** | `afe_rf_pad` (`VDDA` 6 / `VDDV` 6 / `VSS` 14 / `rf_PAD` 8 / `VCTRL` straight) ＋ `afe_aux_pad` (`VDDA` 2 / `VDDV` 1 / `AFCOUT` straight / `REFIN` M2→`Via2_2X2`→M3 専用ブリッジ) | **PASS** |
| **静的 IR ドロップ & EM (`ir_drop.py`, `ENTRY=pins`)** | **`VDDA (45.2 mA)`**: max drop **`22.26 mV`** (M4 **`1.642`**, M5 `2.043 mA/µm`, via4 `0.191 mA`)<br>**`VDDV (18.3 mA)`**: max drop **`25.28 mV`** (VCO mean `17.19 mV`, via4 `0.280 mA`)<br>**`VSS (64.2 mA)`**: max drop **`14.13 mV`** (M4 **`1.364`**, M5 `1.956 mA/µm`, via4 `0.258 mA`) | **PASS** |
| **マクロ Magic `8.3.709` DRC / Netgen LVS / `MSLOT.1`** | **Magic DRC = `0`** / **`Final result: Circuits match uniquely.`** / `MSLOT.1`: `M2=0, M3=0, M4=0, M5=0` | **PASS** |
| **LibreLane `KLayout.DRC` / `Magic.DRC`** | **`klayout__drc_error__count = 0`** / **`magic__drc_error__count = 0`** / **`route__drc_errors = 0`** / `LIBRELANE_EXIT = 0` | **PASS** |
| **LibreLane `KLayout.Antenna` / `Density` / `XOR`** | **Antenna = `0`** / **Density = `0`**（M1 `41.39%`〜M5 `72.63%`、RF/VCO 4 ブロック上ダミーメタル **全層 0 枚**） / **XOR = `0`** | **PASS** |
| **LibreLane フルチップ `Netgen.LVS`** | **`design__lvs_error__count = 0`**（素子差 0・ネット差 0・未一致 0、`Circuits match uniquely.`） | **PASS** |
| **LibreLane Post-PnR STA（全 9 コーナー）** | **Setup 違反 `0`**（最悪 `max_ss_125C_4v50` WS **`+4.401 ns`**）、**Hold 違反 `0`**（最悪 WS **`+0.091 ns`**, `min_ff_n40C_5v50` `+0.096 ns`）、**Max Slew 違反 `0`**（P2-4 `cs_n_clk` & `fs_clk` `bidir_PAD[0..4]` 制約＋`u_sdo_oe_inv` 適用済） | **PASS** |
| **cocotb SPI + BWK/BWN + AGC + VCO 検証** | RTL (`4.77 s`) & **Gate-Level (`make sim-gl`, `8.97 s`, `RUN_2026-11-28_06-47-36`)** とも全テスト PASS | **PASS** |
| **公式 Wafer.Space Precheck `1.8.1` (`--slot 0p5x0p5 --cob`)** | **`PRECHECK_EXIT=0` — 全 17/17 ステージ完了 (`Precheck successfully completed.`)**<br>CheckTopLevel・CheckSize・56-pad COB チェック・Density (`0`)・ZeroAreaPolygons (`0`)・Antenna (`0`)・KLayout DRC (`0 violations`)・`chip_top.oas` (`1.3 MB`) 出力 | **PASS (17/17)** |
| **パッド＋ストラップ＋ワイヤ込み `RFIN` 整合 (`verify_rfin_pad_pex.py`, Magic `8.3.709` PEX)** | `asig_5p0` (`329.3 fF` + ESD) + 8×M2 (`1.37 Ω/150 fF`) + `L_bw = 1.5 nH`: PCB L 型整合（シャント `1.8 pF`＋直列 `3.6 nH`）で **`S11 = -32.72 dB (TT) / -18.84 dB (SS) / -23.08 dB (FF)`**、5 ブロック RF FE `CG = +16.75 → +17.21 dB`, `ph(Q-I) = -90.39°`, **`IQ_IRR = 46.2 dB`** | **PASS** |

---

## 3. 全ブロック & システム連結 フル RC PEX 検証結果（Phase 4 縮小後回帰確認済）

| ブロック（Magic `.pex.spice` + `ngspice`） | 縮小後レイアウト (`W×H`, µm) | フル RC PEX 実測結果 (`TT / SS / FF`) | 判定 |
|---|---:|---|---|
| **`bgr_bias`** (3×3 縦型 PNP + P2-6 ダミー抵抗 4 本) | `200.6 × 182.4` | Magic `8.3.709` PEX: TT `VBG=1.2062 V`, SS `1.2180 V`, FF `1.1978 V`, `I_LNA/I_CP` 誤差 **`< 0.06%`**（旧 `43.7 ppm/°C` TC 維持） | **PASS** |
| **`vc_win_r5`** | `132.6 × 80.0` | TT `HI=0.951/1.050, LO=2.010/1.938 V`；SS `0.898/0.998, 1.913/1.838 V`；FF `1.006/1.104, 2.110/2.038 V` | **PASS** |
| **`r2r_buf` + `cp_r5`** | `113.0 × 70.2` / `262.9 × 128.3` | `r2r_buf` 誤差 `10.2〜15.8 mV`；`cp_r5 @1.65 V` UP/DN 整合 **`TT +0.57% / SS -0.25% / FF +0.61%`**（SS 全域 `< 0.5%`） | **PASS** |
| **`refbuf_r5` (`DNWELL`) + `div48_r5` (高速化)** | `137.1 × 172.9` / `265.4 × 121.3` | Magic `8.3.709` PEX: `refbuf_r5` (`DNWELL`) `duty=51.3%`；`div48_r5`+`cdm_clamp_hf` **`SS 85 °C 1000 MHz OK` (+27.3% 余裕) / `TT 1200 MHz OK` / `FF 3.63 V 1100 MHz OK`** | **PASS** |
| **`vco_maneatis4`** (`DNW_VCO`, P1-1 + Magic `8.3.709` PEX) | `453.6 × 267.6` | OFF 浮遊ノード完全解消（DC バイアススイッチ 8 個/セル）＋`MP=14u/MN=32u/MTAIL=192u`：Magic `8.3.709` RC PEX **`TT B=1 VBP=1.40/1.50 V = 810.1/736.6 MHz (duty 46.7%, pushing +8.5 MHz/V)`**、**`SS 85 °C B=3 VBP=1.0 V = 888.6 MHz (+13.1% 余裕)`**、`FF B=0 VBP=2.2 V = 516.4 MHz` | **PASS** |
| **閉ループ PLL Magic `8.3.709` フル RC PEX**<br>(`refbuf_r5 + pll_core_r5 + vco_maneatis4`) | `700.7 × 266.2` + VCO + RefBuf | TT 完全コールドスタート (`VBP=3.30 V`, `B=1, ICP2=0`): `3.30 → 3.216 (1u) → 1.927 (2u) → 1.347 (3u) → 1.432 (4u) → 1.419 V (5u)`（**`f_VCO=785.55 MHz` (誤差 `-0.02%`) / `f_FS=16.419 MHz` へ 5 µs 未満でロック!**） | **PASS** |
| **実 VCO 駆動 6 ブロック連結 Magic `8.3.709` PEX**<br>(`vco + lna + rf_gm + pmix + 2×tia`) | 全 6 ブロック Magic `8.3.709` RC PEX | 理想 LO 電源なし実駆動 (TT, `B=1, VBP=1.425 V`): **`f_VCO=785.45 MHz` (`duty=48.0%`)**, **`CG(+4.51 MHz)=+11.41 dB`**, **`ph(Q-I)=-90.77°`**, **`IQ_IRR=38.9 dB`**（複素 BPF 込み総合 **> `75 dB`**） | **PASS** |
| **RF FE 5 ブロック連結 Magic `8.3.709` PEX**<br>(`lna_nc_r5+rf_gm+pmix_iq(DNW)+2×tia_if(P0)`) | `lna 209×156`, `rf_gm 189×181`, **`pmix 90.7×113.6` (`DNWELL`)**, **`tia_if 249.7×196.6`** | P0 PMOS 入力 `tia_if` (`Z_in=28.6/30.0/27.8 Ω`, `PM_cm1≥56.7°`, `PM_cm2≥61.9°`, 5 コーナーコールドスタート 0 デッドロック) ＋ LNA NF `2.23/3.21/1.46 dB`：<br>**TT**: **`CG(+4.092M)=+17.58 dB, IQ_IRR=28.7 dB, ph=-89.7°`**（パッド+L-match 込 **`+17.21 dB, IRR=46.2 dB`**）<br>**SS**: **`CG=+13.80 dB, IQ_IRR=35.1 dB, ph=-90.7°`**<br>**FF**: **`CG=+20.57 dB, IQ_IRR=35.1 dB, ph=-90.8°`** | **PASS** |
| **複素 IF (`gm_master_r5 + cbpf_biquad1/2 + vga_chain_r5`, P2-2 `gm_sub_r5`)** | `gm_sub 119.9×40.5`, **`if_complex 976.5×442.4`** | P2-2 `MDEG` `1u/2u` 4 直列整合（`Gm_sub/Gm_unit = 0.2524 / 0.2503 / 0.2538`）：<br>**TT**: **`CBPF IRR=40.60 dB`** / **SS**: **`36.17 dB`** / **FF**: **`38.39 dB`**、VGA `23.2〜54.2 dB` (`DCOC 61.7〜65.9 dB`) | **PASS** |
| **`adc2b_r5` + `afc_dac_r5`（縮小後再検証）** | `adc 264.8×188.5`, `dac 134.0×121.3` | ADC TT/SS/FF (3.63 V) 4 値完全遷移 PASS；DAC 256 コード **`max|DNL|=0.167〜0.206 LSB`, `max|INL|=0.114〜0.136 LSB`**, 単調 **YES** | **PASS** |

---

## 4. 再現手順（`~/GPS/` 直下から実行）

```bash
# 1. Phase 1: 全 47 セル回路図生成 & ネットリスト & 5 コーナー + MC 検証
python3 rev5_hybrid/scripts/gen_cells_r5.py
xschem -n -s -q --rcfile rev5_hybrid/xschem/xschemrc \
  -o rev5_hybrid/sim/netlist -N gnss_afe_analog_r5.spice rev5_hybrid/xschem/gnss_afe_analog_r5.sch
python3 rev5_hybrid/scripts/verify_phase1.py

# 2. Phase 2B / 3 / 4: コンパクト化トップマクロ生成・power_mesh2・DRC/LVS・GDS/LEF/SPICE・MSLOT・IR/EM
cd rev5_hybrid && SIDE=7200 python3 scripts/layout/top_build_r5.py
python3 scripts/verify_pex_blocks.py

# 3. Phase 4: LibreLane slot 0p5x0p5 フルチップ PnR・DRC・LVS・Antenna・Density・STA
cd rev5_hybrid/chip && nix-shell --run "make librelane PDK_ROOT=$HOME/pdk"

# 4. Phase 4: ゲートレベル cocotb SPI + BWK/BWN + AGC + VCO 検証
cd rev5_hybrid/chip/cocotb && nix-shell ../shell.nix --run \
  "GL=1 FINAL=final_r5 PDK_ROOT=$HOME/pdk PDK=gf180mcuD SLOT=0p5x0p5 python3 gnss_spi_r5_tb.py"

# 5. Phase 4: 公式 Wafer.Space Precheck 1.8.1 (slot 0p5x0p5, --cob)
cd rev5_hybrid/chip/precheck_r5 && nix-shell $HOME/tools/gf180mcu-precheck/shell.nix --run \
  "PDK_ROOT=$HOME/pdk PDK=gf180mcuD python3 $HOME/tools/gf180mcu-precheck/precheck.py --input ../final_r5/gds/chip_top.gds --slot 0p5x0p5 --cob --id DEADBEEF --workers 4 --threads 1"
```
