# GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`) サマリ — 現行は `slot 0p5x1` 版 (2026-11-29)

（詳細: `../doc/rev5_0p5x1_frame.md`、`../doc/rev5_hybrid_report.md`、`../RESULT.md` と同期）

## 現状: `slot 0p5x1` 版 (2026-11-29)

2026-11-28〜29 に、チップを縦長ハーフスロット `0p5x1` (`1936 × 5122 µm`、72 パッド COB) の北端に載せ替え、あわせて雑音と利得の対策を回路に入れました。
経緯・検証の詳細は [rev5_0p5x1_frame.md](../doc/rev5_0p5x1_frame.md)、レビューと対策の検討過程は [rev5_review_claude.md](../doc/rev5_review_claude.md) にあります。
**この節が現在の状態です。次の見出し以降は `slot 0p5x0p5` 版 (2026-11-28) の記録で、当時の数値のままです。**

### 1 `0p5x0p5` 版からの変更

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

### 2 成果物と SHA-256

| 成果物 | パス | SHA-256 |
|---|---|---|
| Precheck `1.8.1` 通過 OASIS (1.8 MB) | `rev5_hybrid/chip/precheck_r5_0p5x1/chip_top.oas` | `d0cacdcc6e6f42407947beb77ef0ce237277bdc9665978c08ba9fa63d9be243a` |
| LibreLane フルチップ GDS (133 MB) | `rev5_hybrid/chip/final_r5_0p5x1/gds/chip_top.gds` | `df2371cd71cce909e4b325723c148234bc8006c83c7819243cbab982088af92a` |
| アナログマクロ GDS (55 MB、LEF `1014.60 × 2010.50 µm`) | `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds` (写し: `rev5_hybrid/chip/ip/gnss_afe_analog_r5_0p5x1/`) | `dd5d9a132d63961ef45d708de4078e85d10d6982ac123f374ac1fafe4ca20b74` |
| ピン配置・レジスタマップ | [rev5_pinout_regmap.md](../doc/rev5_pinout_regmap.md) (72 パッド版) | — |
| 全体図 | `doc/rev5_hybrid_chip_0p5x1.png` | — |

`0p5x0p5` 版の成果物 (`rev5_hybrid/chip/final_r5`、`precheck_r5`、`chip/ip/gnss_afe_analog_r5/`) は変更していません (GDS `97fe5da8ec5e…`、OASIS `735c0b8008fa…`)。

### 3 サインオフ結果 (LibreLane `x1_run21`、Precheck `RUN_2026-12-01_04-56-16`)

**2026-11-30: テストピン 7 本とプローブパッド 1 列を追加しました** ([rev5_testport.md](../doc/rev5_testport.md))。SPI に `ctl[21:19]` (テスト選択) と `rd[20:19]` (窓比較器の出力) が増え、マクロは 1004.9 × 1710.2 → 1014.6 × 2007.0 µm (南へ 297 µm) になりました。リセット後の値 (`000`) では従来と同じ動作です。下の表はこの版の結果です。

**2026-11-30 (採用後の点検、`x1_run19`)**: 採用版の最上位配線を点検し、テスト用に引いたクロック線 (`fb`、`refck_a`) が IF 信号・同調回路の同相基準と並走していた箇所を、配線ルールの追加で離しました。マクロの外形・ピン位置・電源メッシュ、チップのゲートレベルネットリストと SPEF は `x1_run18` と同一で、変わったのはマクロ内の信号配線だけです (詳細は [rev5_testport.md](../doc/rev5_testport.md) 7.1 節)。

**2026-12-01 (`x1_run21`)**: 全系を 1 本で流す過渡解析で、**チャージポンプのバイアス回路に起動回路がなく、PLL の立上がりがリーク電流頼みになっている不具合**を見つけて直しました (それまでは電源投入から PLL が動き出すまで常温で約 1.2 ms、−40 °C で 10〜60 ms)。`cp_r5` にトランジスタを 1 個追加し、電源の立上がりと同時に起動します。対策後のマクロの全系過渡解析では、TT・SS・FF とも電源投入から 3 µs 以内に PLL がロックし、ADC の出力まで信号が通りました (3.7 節)。マクロは高さが 3.5 µm 増えて 1014.6 × 2010.5 µm (北端と北側の端子位置は同じ)。LibreLane・LVS・プリチェックを通し直しています ([rev5_verify_20261130.md](../doc/rev5_verify_20261130.md) 3 節)。`0p5x0p5` 版には同じ回路が残っています。

**2026-11-30 (追加検証、`x1_run20`)**: 未実施だった検証を行い、**素子のばらつきでバンドギャップが起動しないチップが出る不具合** (TT で 40 回中 16 回) を見つけて直しました。起動回路が見る信号を枝電流から出力電圧 `VBG_MON` に変えただけで、マクロの外形・ピン位置、チップのネットリストは `x1_run19` と同じです。PLL の位相余裕、歪み、ESD 経路、全系の過渡解析の結果とあわせて [rev5_verify_20261130.md](../doc/rev5_verify_20261130.md) にまとめました。**`0p5x0p5` 版は同じ不具合を持ったままです。**

最終レビュー ([doc/rev5_review2_claude.md](../doc/rev5_review2_claude.md)) の指摘のうち 4 件を反映した版です (2026-11-29): VDDV の電源引き込み口の補強、VDDV のデカップリング容量 2 → 4 段、Gm-C フィルタの同相電圧 VDD/2 → 0.549·VDD、LNA の CS 段のバイアス (電源依存 +13.7 → +1.8 %/V)。マクロは南へ 22.8 µm 伸びました。あわせて VCO の東端の電源メッシュを補強し、電源の電流密度は M2・M3 込みの計算で上限内です (VDDV の M4 だけ 2.12 mA/µm で上限 2.09 とほぼ同値)。IF 部・LNA・RF 部の PEX 結果は反映前とほぼ同じです (同文書 7 節)。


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

### 4 PEX 検証結果 (新レイアウト、TT / SS / FF)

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

### 5 未実施・注意点

- 全系を 1 本で流す PEX 過渡解析、帯域の自動選択、大信号での歪み、動作点のばらつき (モンテカルロ)、PLL の帯域と位相余裕、`REFIN`/`AFCOUT` の ESD 経路は 2026-11-30 に行いました ([rev5_verify_20261130.md](../doc/rev5_verify_20261130.md))。位相雑音の見積り・基準スプリアス・PSRR、ミスマッチ込みのイメージ除去、SS / FF での回路全体のばらつき、帯域自動選択のアナログ側の過渡確認も行いました (同じ文書の 9 節)。残っているのは、フリッカ雑音を含む位相雑音、RF 部の電源除去、雑音を含む全系の過渡解析、デジタル部とアナログ部を 1 本にした過渡解析です。
- **SPI の使い方の制約 (3.0 V・125 °C の最悪条件から)**: `RST_N` の解除と `CS_N` の立ち下げは最初の SCLK 立ち下がりの 29 ns 以上前に行う (`x1_run21` で 27 ns から変更。必要な時間は 28.0 ns)。読み出し (SDO) を使うときの SCLK は 12 MHz 以下 (SDO は SCLK 立ち下がりから最大 33.4 ns 後に確定)。テストポート追加前 (`x1_run13`) は 25 ns / 15 MHz / 26.6 ns でした。書き込みだけなら 25 MHz。
- RF 入力の整合は計算し直しました (ボンドワイヤ 1.5 nH のとき、シャント 1.8 pF + 直列 3.3〜3.6 nH で S11 ≤ −21 dB)。ただし標準 COB 基板の配線とコネクタの寄生は含んでいません。標準 COB 基板では RF 信号が汎用配線とコネクタを通るので、実測で合わせる必要があります。
- ボンディング表と図は `doc/bonding_0p5x1.csv`・`.png` です。当設計の電源 (`VDDA`、`VDDV`、`DVDD` 4 個) と北辺東端の VSS は、標準 COB 基板では汎用配線に出ます。マザーボード側で該当するコネクタピンに 3.3 V / GND をつなぎます (ピン番号は `doc/rev5_pinout_regmap.md` 1.5 節)。LibreLane の IR ドロップ解析は、南側のパッドリングを分離した構成では接続検査がエラーになるため実行から外しています (`Makefile` の `SLOT_OPTS`)。
- 南側の別設計との結合方法 (未使用パッド、ダミーメタル、電源リング) は未定です。

### 6 再現手順 (`slot 0p5x1`)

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

(元の表題: GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`, `slot 0p5x0p5`) Phase 1〜4＋最終監査修正 テープアウト完了サマリ)

（詳細レポート本体: `../doc/rev5_hybrid_report.md` および `../RESULT.md` と同期）

- **環境バージョン（2026-11-28 最終監査 8 項目反映済）**: PDK `gf180mcuD` (`2fdf40d5736413bb321c31418462aefc17b919b8`) / Template `1.6.1` (`01a69b1`, LibreLane `2221a87e` / `nix-eda 7.21.0`) / Precheck `1.8.1` (`493be69`) / Magic `8.3.709`
- **関連資料**: [詳細レポート](../doc/rev5_hybrid_report.md) / [56-pin ピンアウト・SPI レジスタマップ・PCB 整合ガイド](../doc/rev5_pinout_regmap.md) / `doc/rev5_hybrid_chip_0p5x0p5.png`
- **最終提出アーティファクト（`rev5_hybrid/chip/` 完全自立化済）**:
  - **Wafer.Space Precheck `1.8.1` 通過 OASIS（提出推奨、`1.3 MB`）**: `chip/precheck_r5/chip_top.oas` (SHA-256 `735c0b8008fa7707ba763332691b26e7fd966ec1166a4bd75738af5c3a882df9`)
  - **Wafer.Space Precheck `1.8.1` 通過 GDS (`98 MB`)**: `chip/precheck_r5/runs/RUN_2026-11-28_07-04-46/final/gds/chip_top.gds` (SHA-256 `3b0b2bb2739f850209150035386f84ce7e436d7076ad8e8eaea1b158bd68f2f6`)
  - **LibreLane 最終フルチップ GDS (`98 MB`)**: `chip/final_r5/gds/chip_top.gds` (SHA-256 `97fe5da8ec5e052b471ea948cd703435322669e772d9bc2c8ac3b61a6626c7f3`)
  - **アナログハードマクロ GDS / LEF / SPICE**: `layout/gds/gnss_afe_analog_r5.gds`（LEF `1005.20 × 1489.20 µm`, 8 `DNWELL` 島, RF/VCO 4 ブロック `Metal1_BLK〜Metal5_BLK` 付与済, SHA-256 `5408d8012f34e48bfc7453271dc67d01cdc62342033f8dd60e883b4c644d28bb`; `chip/ip/gnss_afe_analog_r5/` に同期コピー）
- **最終監査修正（P0 + P1-1〜P1-3 + P2-2〜P2-4 + P2-6 + `div48_r5` Magic `8.3.709` 速度修正）＆フルチップ・サインオフ結果**:
  - **公式 Wafer.Space Precheck `1.8.1` (`--slot 0p5x0p5 --cob --output chip_top.oas`)**: **`PRECHECK_EXIT=0` — 17/17 ステージ全通過（`Precheck successfully completed.`）**
    - CheckTopLevel・CheckSize・56-pad COB チェック・Density (`0`: M1 `41.39%`〜M5 `72.63%`)・ZeroAreaPolygons (`0`)・Antenna (`0`)・KLayout DRC (`0 violations`)
  - **LibreLane フルチップサインオフ (`RUN_2026-11-28_06-47-36`, `LIBRELANE_EXIT=0`)**:
    - **KLayout DRC**: `0` / **Magic DRC**: **`0`** / **KLayout Antenna**: `0` / **KLayout Density**: `0` / **KLayout XOR**: `0` / **Routing DRC**: `0` / **RF/VCO 4 ブロック上ダミーメタル**: **全層 0 枚**
    - **Netgen LVS**: `0` エラー（`Circuits match uniquely.` — P1-3 `afe_aux_pad` + 7-pad `afe_rf_pad` + 4 リングブレーク + `REFIN` M2→`Via2_2X2`→M3 ブリッジ全通過）
    - **Post-PnR STA（全 9 コーナー、P2-4 `cs_n_clk` & `fs_clk` 制約込み）**: Setup 違反 `0`（最悪 **`+4.401 ns`**）、Hold 違反 `0`（最悪 **`+0.091 ns`**）、Max Slew 違反 `0`（`u_sdo_oe_inv` 適用済）
    - **北辺アナログパッド直結 (`Odb.GnssAnalogStraps`)**: `[472.1, 572.4]`, `FN` — `afe_rf_pad` (`VDDA` 6 / `VDDV` 6 / `VSS` 14 / `rf_PAD` 8 / `VCTRL` straight) ＋ `afe_aux_pad` (`VDDA` 2 / `VDDV` 1 / `AFCOUT` straight / `REFIN` M2→`Via2_2X2`→M3 ブリッジ)
  - **cocotb SPI + BWK/BWN + AGC + VCO 検証**: RTL (`4.77 s`) & Gate-Level (`make sim-gl`, `8.97 s`) とも **PASS**
  - **Magic `8.3.709` フル RC PEX 検証結果（全連結・システムレベル含む）**:
    - **`div48_r5` / `pll_core_r5`（`inv_ck 4u/8u L=0.28u`＋`cdm_clamp_hf 100 Ω`）**: **`SS 85 °C 1000 MHz OK (+27.3% 余裕)`** / `TT 1200 MHz OK` / `FF 3.63 V 1100 MHz OK`
    - **閉ループ PLL 3 ブロック連結 PEX（`refbuf_r5 + pll_core_r5 + vco_maneatis4`）**: TT `VBP=3.30 V` コールドスタート → `3.216 → 1.927 → 1.347 → 1.432 → 1.419 V`（**`f_VCO = 785.55 MHz` 誤差 `-0.02%` / `f_FS = 16.419 MHz`** へ `< 5 µs` ロック）
    - **実 VCO 駆動 6 ブロック連結 RF FE PEX（`vco + lna + rf_gm + pmix + 2×tia_if`）**: TT **`f_VCO = 785.45 MHz (duty 48.0%)`、`CG(+4.51 MHz) = +11.41 dB`、`ph(Q-I) = -90.77°`、`IQ_IRR = 38.9 dB`**（複素 BPF 込み **> 75 dB**）
    - **`tia_if`（P0 PMOS 入力＋2 段 CMFB）**: 全 5 コーナー・`5 µs uic` & `1 ms` 緩立上り・`±100 mV` VCM・`±500 mV` ブロッカ復帰デッドロック/発振 0；`Z_in = 28.6 (TT) / 30.0 (SS) / 27.8 Ω (FF)`、`Z_tia = 1056 / 1169 / 927 Ω`
    - **`vco_maneatis4`（P1-1 DC バイアススイッチ＋Magic `8.3.709` PEX 最適化）**: 浮遊ノード 0、`TT B=1 pushing = +8.5 MHz/V`、**`SS 85 °C B=3 VBP=1.0 V = 888.6 MHz (+13.1% 余裕)`**、`FF -20 °C B=0 VBP=2.2 V = 516.4 MHz`
    - **RF FE 5 ブロック PEX + パッド＋ワイヤ (`verify_rfin_pad_pex.py`)**: PCB 2 素子 L 型整合（`1.8 pF + 3.6 nH`, `L_bw=1.5 nH`）で **`S11 = -32.72 (TT) / -18.84 (SS) / -23.08 dB (FF)`**、**`CG(+4.092 MHz) = +17.21 dB`, `ph(Q-I) = -90.39°`, `IQ_IRR = 46.2 dB`**
    - **`bgr_bias` / `gm_sub_r5`**: BGR `VBG = 1.2062/1.2180/1.1978 V` (`I_LNA/I_CP < 0.06%`)；`gm_sub_r5` `1u/2u` 4 直列整合 CBPF `IRR = 40.60 / 36.17 / 38.39 dB`
    - **マクロ IR-drop & EM (`ir_drop.py`, `ENTRY=pins, RSH5=0.049`)**: `VDDA (45.2 mA)` max **`22.26 mV`** (M4 `1.642 mA/µm`), `VDDV (18.3 mA)` max **`25.28 mV`**, `VSS (64.2 mA)` max **`14.13 mV`** (M4 `1.364 mA/µm`), `MSLOT.1` 全層 `0`
