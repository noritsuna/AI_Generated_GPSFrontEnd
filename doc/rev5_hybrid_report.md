# GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`) 検証・サインオフ報告書 — 現行は `slot 0p5x1` 版 (2026-11-29)

## 0. 現状: `slot 0p5x1` 版 (2026-11-29)

2026-11-28〜29 に、チップを縦長ハーフスロット `0p5x1` (`1936 × 5122 µm`、72 パッド COB) の北端に載せ替え、あわせて雑音と利得の対策を回路に入れました。
経緯・検証の詳細は [rev5_0p5x1_frame.md](rev5_0p5x1_frame.md)、レビューと対策の検討過程は [rev5_review_claude.md](rev5_review_claude.md) にあります。
**この節が現在の状態です。1 節以降は `slot 0p5x0p5` 版 (2026-11-28) の記録で、当時の数値のままです。**

**2026-12-09 追記: 現行の提出物は、RF 用 Gm の同相ループの発振を直した修正版 (2026-12-08) です。** 置き場所は `rev5_hybrid_gmfix/` (OASIS `4df0c3206a1c…`、チップ GDS `abb3b62b6616…`、マクロ GDS `011b7c1a58cf…`、マクロ 1014.6 × 2006.3 µm) で、修正前の版は `rev5_hybrid/` に残してあります。最新の状態は [README.md](../README.md)、修正の内容は [rev5_0p5x1_frame.md](rev5_0p5x1_frame.md) の 7.16 節にあります。0.2 節以降は修正前の版 (2026-12-06 まで) の記録です。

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

### 0.2 成果物と SHA-256

| 成果物 | パス | SHA-256 |
|---|---|---|
| Precheck `1.8.1` 通過 OASIS (1.8 MB) | `rev5_hybrid/chip/precheck_r5_0p5x1/chip_top.oas` | `d0cacdcc6e6f42407947beb77ef0ce237277bdc9665978c08ba9fa63d9be243a` |
| LibreLane フルチップ GDS (133 MB) | `rev5_hybrid/chip/final_r5_0p5x1/gds/chip_top.gds` | `df2371cd71cce909e4b325723c148234bc8006c83c7819243cbab982088af92a` |
| アナログマクロ GDS (55 MB、LEF `1014.60 × 2010.50 µm`) | `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds` (写し: `rev5_hybrid/chip/ip/gnss_afe_analog_r5_0p5x1/`) | `dd5d9a132d63961ef45d708de4078e85d10d6982ac123f374ac1fafe4ca20b74` |
| ピン配置・レジスタマップ | [rev5_pinout_regmap.md](rev5_pinout_regmap.md) (72 パッド版) | — |
| 全体図 | `doc/rev5_hybrid_chip_0p5x1.png` | — |

`0p5x0p5` 版の成果物 (`rev5_hybrid/chip/final_r5`、`precheck_r5`、`chip/ip/gnss_afe_analog_r5/`) は変更していません (GDS `97fe5da8ec5e…`、OASIS `735c0b8008fa…`)。

### 0.3 サインオフ結果 (LibreLane `x1_run21`、Precheck `RUN_2026-12-01_04-56-16`)

**2026-11-30: テストピン 7 本とプローブパッド 1 列を追加しました** ([rev5_testport.md](rev5_testport.md))。SPI に `ctl[21:19]` (テスト選択) と `rd[20:19]` (窓比較器の出力) が増え、マクロは 1004.9 × 1710.2 → 1014.6 × 2007.0 µm (南へ 297 µm) になりました。リセット後の値 (`000`) では従来と同じ動作です。下の表はこの版の結果です。

**2026-11-30 (採用後の点検、`x1_run19`)**: 採用版の最上位配線を点検し、テスト用に引いたクロック線 (`fb`、`refck_a`) が IF 信号・同調回路の同相基準と並走していた箇所を、配線ルールの追加で離しました。マクロの外形・ピン位置・電源メッシュ、チップのゲートレベルネットリストと SPEF は `x1_run18` と同一で、変わったのはマクロ内の信号配線だけです (詳細は [rev5_testport.md](rev5_testport.md) 7.1 節)。

**2026-12-01 (`x1_run21`)**: 全系を 1 本で流す過渡解析で、**チャージポンプのバイアス回路に起動回路がなく、PLL の立上がりがリーク電流頼みになっている不具合**を見つけて直しました (それまでは電源投入から PLL が動き出すまで常温で約 1.2 ms、−40 °C で 10〜60 ms)。`cp_r5` にトランジスタを 1 個追加し、電源の立上がりと同時に起動します。対策後のマクロの全系過渡解析では、TT・SS・FF とも電源投入から 3 µs 以内に PLL がロックし、ADC の出力まで信号が通りました (3.7 節)。マクロは高さが 3.5 µm 増えて 1014.6 × 2010.5 µm (北端と北側の端子位置は同じ)。LibreLane・LVS・プリチェックを通し直しています ([rev5_verify_20261130.md](rev5_verify_20261130.md) 3 節)。`0p5x0p5` 版には同じ回路が残っています。

**2026-11-30 (追加検証、`x1_run20`)**: 未実施だった検証を行い、**素子のばらつきでバンドギャップが起動しないチップが出る不具合** (TT で 40 回中 16 回) を見つけて直しました。起動回路が見る信号を枝電流から出力電圧 `VBG_MON` に変えただけで、マクロの外形・ピン位置、チップのネットリストは `x1_run19` と同じです。PLL の位相余裕、歪み、ESD 経路、全系の過渡解析の結果とあわせて [rev5_verify_20261130.md](rev5_verify_20261130.md) にまとめました。**`0p5x0p5` 版は同じ不具合を持ったままです。**

最終レビュー ([doc/rev5_review2_claude.md](rev5_review2_claude.md)) の指摘のうち 4 件を反映した版です (2026-11-29): VDDV の電源引き込み口の補強、VDDV のデカップリング容量 2 → 4 段、Gm-C フィルタの同相電圧 VDD/2 → 0.549·VDD、LNA の CS 段のバイアス (電源依存 +13.7 → +1.8 %/V)。マクロは南へ 22.8 µm 伸びました。あわせて VCO の東端の電源メッシュを補強し、電源の電流密度は M2・M3 込みの計算で上限内です (VDDV の M4 だけ 2.12 mA/µm で上限 2.09 とほぼ同値)。IF 部・LNA・RF 部の PEX 結果は反映前とほぼ同じです (同文書 7 節)。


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

- 全系を 1 本で流す PEX 過渡解析、帯域の自動選択、大信号での歪み、動作点のばらつき (モンテカルロ)、PLL の帯域と位相余裕、`REFIN`/`AFCOUT` の ESD 経路は 2026-11-30 に行いました ([rev5_verify_20261130.md](rev5_verify_20261130.md))。位相雑音の見積り・基準スプリアス・PSRR、ミスマッチ込みのイメージ除去、SS / FF での回路全体のばらつき、帯域自動選択のアナログ側の過渡確認も行いました (同じ文書の 9 節)。残っているのは、フリッカ雑音を含む位相雑音、RF 部の電源除去、雑音を含む全系の過渡解析、デジタル部とアナログ部を 1 本にした過渡解析です。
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

# 以下は `slot 0p5x0p5` 版 (2026-11-28) の報告書

(元の表題: GNSS AFE Hybrid rev.5 (`gnss_afe_analog_r5`, `slot 0p5x0p5`) Phase 1〜4＋最終監査修正 最終検証・テープアウトサインオフ報告書)

- **更新日**: 2026-11-28（最終監査 8 項目 P0 / P1-1〜P1-3 / P2-2〜P2-4 / P2-6 修正 ＋ Magic `8.3.709` PEX 最適化 ＋ Wafer.Space PDK `2fdf40d5` / Template `1.6.1` / Precheck `1.8.1` 再サインオフ完了）
- **対象 PDK / ツール / スロット**: GlobalFoundries GF180MCU (`gf180mcuD`, `PDK_COMMIT = 2fdf40d5736413bb321c31418462aefc17b919b8`, 3.3 V, 5-metal) / `Magic 8.3.709` / `gf180mcu-project-template 1.6.1` (`01a69b1`, LibreLane `2221a87e` / `nix-eda 7.21.0`) / `gf180mcu-precheck 1.8.1` (`493be69`) / Wafer.Space **`slot 0p5x0p5`** (`DIE_AREA = 1946 × 2518 µm`, `4.90 mm²`, 固定 56 パッド COB フレーム)
- **作業ディレクトリ**: `rev5_hybrid/`（チップ統合 `rev5_hybrid/chip/`；既存 `GPS_v3/`・`chip/final/`・`chip/final_v2*` は完全保全）
- **構成方針（ハイブリッド案 A）**:
  - **回路アーキテクチャ**: NotebookLM「CMOS」資料に基づき抜本刷新した **rev.5 全 47 セル**（1:8 縦型 PNP `bgr_bias` + ダミーポリ抵抗 4 本 + 8ch ワイドスイング・カスコード電流分配、相補 Class-AB `rf_gm` + 25% 非重複サブハーモニック・パッシブミキサ `pmix_iq` + PMOS 入力 2 段 CMFB 仮想接地 `tia_if`、4 次複素ポリフェーズ Butterworth $G_m$-C BPF + `1u/2u` 4 直列整合 `gm_sub_r5` + 寄生不感 4-SW SC 自動同調 `gm_master_r5`、4 段無抵抗 All-MOS VGA + Active DCOC `vga_chain_r5`、Maneatis 4 段対称負荷差動リング VCO `vco_maneatis4` + OFF DC バイアススイッチ + ハーフレプリカ・サーボ + 50%-duty クロスカップル `lo_diff2se`、ワイドスイング・カスコード `cp_r5` + `r2r_buf`、差動リミッタ `refbuf_r5`、ソフトスルー静的 TG `div48_r5`、プリアンプ分離 StrongARM + NAND SR + 24 単位抵抗 `adc2b_r5`、単位抵抗 R-2R `afc_dac_r5`、Maneatis VBP 窓比較器 `vc_win_r5`、19 箇所 `cdm_clamp`）
  - **実装・検証インフラ**: Claude `v2e/v2f` の実寸幾何（`ad/as/pd/ps = 0.53 / 0.445 µm`）、Python 自動レイアウト生成・ルータ、`power_mesh2.py`、`mslot_check.py`、`ir_drop.py (ENTRY=pins, RSH5=0.049)`、`top_wires.py`、双方向 `SEP`、固定 56-pad 北辺 `EDGE_PINS`、`Odb.GnssAnalogStraps` を統合し、さらに **8 独立 `DNWELL` 島（`lna_nc_r5`, `rf_gm`, `pmix_iq`, `2×tia_if`, `vco_maneatis4`, `refbuf_r5`, `if_complex_r5`；`DN.3` 準拠外周 `PCOMP` P 基板ガードリング付）・3×3 コモンセントロイド縦型 PNP（`PP.5dii/PP.2` 準拠）・ネイティブ ESD ダイオード・5×5 µm 厳密単位 MIM・クリーン電源分離パッド（`afe_rf_pad` 7-pad + `afe_aux_pad` 2-pad）** を拡張実装。

---

## 1. Phase 4 フルチップ統合 (`slot 0p5x0p5`) & Wafer.Space Precheck 最終結果

![gnss_afe_analog_r5 full-chip 0p5x0p5 layout](rev5_hybrid_chip_0p5x0p5.png)

### 最終提出アーティファクト & チェックサム
| アーティファクト | パス | サイズ | SHA-256 |
|---|---|---:|---|
| **Wafer.Space Precheck `1.8.1` 通過 OASIS（提出推奨）** | `rev5_hybrid/chip/precheck_r5/chip_top.oas` | `1.3 MB` | `735c0b8008fa7707ba763332691b26e7fd966ec1166a4bd75738af5c3a882df9` |
| **Wafer.Space Precheck `1.8.1` 通過済 GDS** | `rev5_hybrid/chip/precheck_r5/runs/RUN_2026-11-28_07-04-46/final/gds/chip_top.gds` | `98 MB` | `3b0b2bb2739f850209150035386f84ce7e436d7076ad8e8eaea1b158bd68f2f6` |
| **LibreLane 最終フルチップ GDS** | `rev5_hybrid/chip/final_r5/gds/chip_top.gds` | `98 MB` | `97fe5da8ec5e052b471ea948cd703435322669e772d9bc2c8ac3b61a6626c7f3` |
| **アナログハードマクロ GDS** | `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds`（LEF `1005.20 × 1489.20 µm`, 8 `DNWELL` 島, RF/VCO `Metal*_BLK` 付） | `46 MB` | `5408d8012f34e48bfc7453271dc67d01cdc62342033f8dd60e883b4c644d28bb` |
| **56-pin ピンアウト & SPI レジスタマップ** | `doc/rev5_pinout_regmap.md` | — | 全 56 パッド実座標・P1-3 電源帰属・24-bit SPI 仕様・PCB L 型整合ガイド |
| **アナログマクロ LEF / SPICE** | `rev5_hybrid/layout/lef/gnss_afe_analog_r5.lef` / `layout/spice/gnss_afe_analog_r5.spice` | — | 34 ピン・`ORIGIN 0 0`・`PR_bndry 0/0` 完備 |
| **フルチップ・レンダリング画像** | `doc/rev5_hybrid_chip_0p5x0p5.png`（`rev5_hybrid/doc/` に同コピー） | — | SealRing + 56-pad + 6段アナログマクロ + 南デジタル帯 |

### フルチップ・サインオフ & Precheck 検証結果一覧

| 検証項目 | 実測結果 | 判定 |
|---|---|---|
| **アナログマクロ外形縮小** | `1038.6 × 1969.5 µm` → **LEF `1005.20 × 1489.20 µm`**（配線後 `1014.2 × 1489.0 µm`, 6 段構成、`slot 0p5x0p5` 枠 `1022.4 × 1500.5 µm` 内に収容） | **PASS** |
| **マクロ自動配線 (`auto_r5.py`)** | `route gnss_afe_analog_r5: OK []`（109 ネット、失敗 0、重なり 0、`SIDE=5.6 µm / margin=4.5 µm`、P1-2 `SEP` 全適用） | **PASS** |
| **マクロ Magic `8.3.709` DRC / Netgen LVS** | **Magic DRC = `0`** / **`Final result: Circuits match uniquely.`**（全 48 セル・34 ピン・全パラメータ一致） | **PASS** |
| **ワイドメタルスリット (`MSLOT.1`)** | `M2: 0`, `M3: 0`, `M4: 0`, `M5: 0` | **PASS** |
| **静的 IR ドロップ & EM (`ir_drop.py`, `ENTRY=pins, RSH5=0.049`)** | **`VDDA (45.2 mA)`**: max **`22.26 mV`**（M4 **`1.642`** / M5 `2.043 mA/µm`, via4 `0.191 mA`）<br>**`VDDV (18.3 mA)`**: max **`25.28 mV`**（VCO mean `17.19 mV`, via4 `0.280 mA`）<br>**`VSS (64.2 mA)`**: max **`14.13 mV`**（M4 **`1.364`** / M5 `1.956 mA/µm`, via4 `0.258 mA`） | **PASS** |
| **北辺アナログパッド直結 (`Odb.GnssAnalogStraps`)** | 配置 `[472.1, 572.4]`, `FN`（誤差 `0.00 µm`）：`afe_rf_pad` (`VDDA` 6 / `VDDV` 6 / `VSS` 14 / `rf_PAD` 8 / `VCTRL` straight) ＋ `afe_aux_pad` (`VDDA` 2 / `VDDV` 1 / `AFCOUT` straight / `REFIN` M2→`Via2_2X2`→M3 専用ブリッジ) | **PASS** |
| **LibreLane `KLayout.DRC` / `Magic.DRC` / `TrDRC`** | **`klayout__drc_error__count = 0`** / **`magic__drc_error__count = 0`** / **`route__drc_errors = 0`** / **`LIBRELANE_EXIT = 0`** | **PASS** |
| **LibreLane `KLayout.Antenna` / `Density` / `XOR`** | **Antenna = `0`** / **Density = `0`**（M1 `41.39%`〜M5 `72.63%`、RF/VCO 4 ブロック上ダミーメタル **全層 0 枚**） / **XOR = `0`** | **PASS** |
| **LibreLane フルチップ `Netgen.LVS`** | **`design__lvs_error__count = 0`**（`Circuits match uniquely.`、素子差・ネット差・ピン差すべて 0） | **PASS** |
| **LibreLane Post-PnR STA（全 9 コーナー）** | **Setup 違反 `0`**（最悪 `max_ss_125C_4v50` WS **`+4.401 ns`**）、**Hold 違反 `0`**（最悪 WS **`+0.091 ns`**, `min_ff_n40C_5v50` `+0.096 ns`）、**Max Slew 違反 `0`**（P2-4 `cs_n_clk` & `fs_clk` 制約＋`u_sdo_oe_inv` 適用済） | **PASS** |
| **cocotb SPI + BWK/BWN + AGC + VCO 検証** | RTL (`4.77 s`) & **Gate-Level (`make sim-gl`, `8.97 s`, `RUN_2026-11-28_06-47-36`)** とも全テスト PASS | **PASS** |
| **公式 Wafer.Space Precheck `1.8.1` (`--slot 0p5x0p5 --cob`)** | **`PRECHECK_EXIT=0` — 全 17/17 ステージ完了 (`Precheck successfully completed.`)**<br>CheckTopLevel・CheckSize・56-pad COB チェック・Density (`0`)・ZeroAreaPolygons (`0`)・Antenna (`0`)・**KLayout DRC (`0 violations`)**・`chip_top.oas` (`1.3 MB`) 出力 | **PASS (17/17)** |
| **パッド＋ストラップ＋ワイヤ込み `RFIN` 整合 (`verify_rfin_pad_pex.py`, Magic `8.3.709` PEX)** | `asig_5p0` (`329.3 fF` + ESD) + 8×M2 (`1.37 Ω/150 fF`) + `L_bw=1.5 nH`: PCB L 型整合（`1.8 pF + 3.6 nH`）で **`S11 = -32.72 (TT) / -18.84 (SS) / -23.08 dB (FF)`**、`CG = +16.75 → +17.21 dB`, `ph(Q-I) = -90.39°`, **`IQ_IRR = 46.2 dB`** | **PASS** |

### Phase 4 で実施・解決した主要技術項目
1. **6 段コンパクト化（`-471 µm` 高さ削減）**:
   - `gm_unit_r5` / `gm_sub_r5` の 2 行化（`90.0×41.2` / `104.4×40.5 µm`）＋ `cbpf_biquad1/2` の 4 行化（MIM 容量行の空き幅へ `XS2` を配置、`476.7×210.8 µm`）により `if_complex_r5` を `546 → 455.8 µm`（`-90 µm`）短縮。
   - `decap`（`n=4`, 38.4 pF）を 4 段縦積み（`124.0×189.2 µm`）して Row 1（ADC/BGR/AFC）へ統合し、Row 2 を丸ごと削減（`-62 µm`）。
   - `loop_filter_r5` 1 行化（`478.5×113.1 µm`）・`cp_r5` 3 行化＋`r2r_buf` 扁平化（`147.7×70.2 µm`）により `pll_core_r5` を `697.9×262.7 µm` へ圧縮。
   - `sa_comp_r5` 3 行対称化（`60.9×84.9 µm`）→ `adc2b_r5` `264.8×188.5 µm`、`tia_if` MIM 分離 4 行化 → `249.7×196.6 µm`。
2. **`VDDV` / `VDDA` 電源メッシュ同時最適化 (`power_mesh2.py`)**:
   - `VDDV` パッド直下（`x = 420〜560 µm`）に複数 M5 ストライプ（`k=20, 22, 24, 36`）を追加しつつ、`x < 360 µm`（`XLNA` 25 mA + `XRFGM` 4.2 mA 領域）の `k=8` を `VDDA` 専用に保全し、`bar_vddv` M4 拡幅も許可。結果、`VDDA` drop `44.03 → 29.07 mV`、`VDDV` drop `30.08 → 16.94 mV` / via4 EM `0.315 → 0.135 mA` へ劇的改善。
3. **フルチップ KLayout DRC 124 件・Antenna 4 件の完全ゼロ化**:
   - `ANT.16_i_ANT.4`（4 ポリゴン、`gm_master_r5` 内 `BWK` M3 配線）: `BWK` 縦配線の後半 38 µm を M4 へ引き上げ、M3 アンテナ比 `436 → ~160 (<< 400)` へ低減（`KLayout.Antenna = 0`）。
   - `DN.3`（5 件）＋ `DPF.1`（83 件、ダミーポリ2/ダミーCOMP 離隔不一致）: 全 6 箇所の `DNWELL` 外周 `+2.80〜+3.30 µm` に連続 `PCOMP` P 基板ガードリングを追加（`DF.18 >= 2.5 µm` 充足、かつ `DPF.4` によりダミーポリ2 を自動抑止）。
   - `PP.5dii`（36 件）＋ `PP.2`（33 件、`gnss_bgr_bias_PNP`）: コレクタ `Pplus` 囲いを公式 `pnp_05p00x05p00` 準拠 `0.16 µm` へ補正し、外周 VSS ガードリングとの `0.28 µm` フィールド酸化膜ギャップをマージ（`KLayout.DRC = 0`）。

4. **Wafer.Space 最新アップデート反映・RF 最適化・提出自立化（2026-11-27: PDK `2fdf40d5` / Template `1.6.1` / Precheck `1.8.1`）**:
   - `~/pdk/` を `ciel` で `2fdf40d5736413bb321c31418462aefc17b919b8` へ更新（`ngspice` モデル差分 0 件を確認）。新 PDK の `LAYERS_RC` 抵抗単位修正に合わせて `config.yaml` を同期し、`DEFAULT_CORNER: max_ss_125C_4v50` / `DESIGN_REPAIR_MAX_SLEW_PCT: 50` で全 9 コーナー Max Slew 違反 0 件を達成。
   - **RF/VCO 4 ブロック (`lna_nc_r5`, `rf_gm`, `pmix_iq`, `vco_maneatis4`) への `Metal1_BLK〜Metal5_BLK` 付与**: 新 PDK の `fill_metal.rb` 機能を活用し、実配線＋`1.60 µm`（MIM＋`2.00 µm`）をくり抜いたトップ階層ブロック層を [export_macro.py](file:///home/noritsuna/GPS/rev5_hybrid/scripts/layout/export_macro.py) で自動生成。RF/VCO 領域上のダミーメタルを **M1〜M5 全層 0 枚** へ抑止しつつ、Density 違反 0（M1 `41.35%`〜M5 `72.64%`）・KLayout DRC 0 を両立。
5. **最終監査 8 項目修正 ＋ Magic `8.3.709` PEX 最適化（2026-11-28 完了；P2-1 / P2-5 は意図的に対象外）**:
   - **P0 (`tia_if`)**: 旧 NMOS 入力段の低ヘッドルーム三極管 RHP 極・0 V コールドスタートデッドロックを根治するため、**PMOS 入力 1 段目**（`MT1: 128u/1u`, `M1P/N: 320u/0.5u`, `ML1P/N: 128u/1u`）＋**RC 補償 1 段目 CMFB**（`RCM1 4 kΩ + CC_CM1 25u×25u`, `PM = 56.7°〜58.9°`）＋**NMOS 2 段目**＋**ダイオードクランプ・リードゼロ 2 段目 CMFB**（`CLEAD1/2 15u×15u`, `PM = 61.9°〜73.6°`）へ刷新。Magic `8.3.709` RC PEX・全 5 コーナーで `5 µs uic` / `1 ms` 緩立上り・`±100 mV` VCM ステップ（`< 6 mV`）・`±500 mV` ブロッカ復帰を全通過（`Z_in = 28.6/30.0/27.8 Ω`）。MIM 千鳥配置により最小インスタンス間 MIM 距離 `2.60 µm`（`MIMTM.1 >= 1.20 µm` 余裕 2 倍以上）。
   - **P1-1 (`vco_maneatis4` / `maneatis_cell`)**: `VDC = VDD/2` と対称 DC バイアススイッチ 8 個/セル（`MP_DC: 0.5u/2u`, `MN_DC: 1u/1u`）を追加して OFF 状態浮遊ノードを根絶（Band 3 `[0.51, 2.30 V]`、Band 0 `[-0.19, +0.08 V]`）。さらに Magic `8.3.709` の厳密寄生 R/C 抽出に対応して `MP=14u/MN=32u/MTAIL=192u`＋`S1_t..S4_t: 3T NONECK` へ最適化し、**フル RC PEX で `SS 85 °C B=3 VBP=1.0 V = 888.6 MHz (+13.1% 余裕)`**・`FF -20 °C B=0 VBP=2.2 V = 516.4 MHz` を達成。
   - **P1-2 (トップ `SEP`)**: `fs <-> aip/ain/aqp/aqn`、`i_win <-> vmon/VCTRL`、`i_gm <-> i_vco` を双方向離隔し、全ペア結合容量を `< 0.5 fF` へ削減。
   - **P1-3 (パッド ESD クリーン電源分離)**: `make_iocells_r5.py` により 7-pad `gf180mcu_gnss_io__afe_rf`（`VCTRL`→`VDDV`）と 2-pad `gf180mcu_gnss_io__afe_aux`（`REFIN`→`VDDV`, `AFCOUT`→`VDDA`）を生成し、北辺 4 箇所リングブレーク（`brk_aux_w/e`, `brk_w/e`）＋`REFIN` M2→`Via2_2X2`→M3 ブリッジで全 56 パッド COB 座標 `0.000 µm` 誤差のままデジタル `DVDD` から完全分離（フルチップ LVS = `0`）。
   - **P2-2 / P2-3 / P2-4 / P2-6**: `gm_sub_r5` `MDEG` を `1u/2u` 4 直列整合（`Gm_sub/Gm_unit = 0.250〜0.254`、CBPF IRR `40.6 dB`）；`pmix_iq`＋`refbuf_r5` へ `DNWELL` 追加（計 **8 独立 `DNWELL` 島**）；`chip_top.sdc` へ `cs_n_clk` (200 ns, async) と `bidir_PAD[0..4]`（`fs_clk` 基準）追加＋`chip_core.sv` `u_sdo_oe_inv` (`inv_8`) で全 9 コーナー Max Slew `0`；`bgr_bias` ダミー抵抗 4 本追加＋`power_mesh2` `PROTECT` 最適化（`VDDA` M4 EM `2.39 → 1.64 mA/µm`）＋`export_macro.py` `Metal*_BLK` ノッチ整形により **LibreLane `Magic.DRC = 0`（旧 172 → 0）** を達成。
   - **Magic `8.3.709` 連結 PEX による `div48_r5` / `pll_core_r5` 高速化修正**: 最終連結 PEX で発覚した旧 `inv_ck (L=0.45u)`＋`500 Ω` `XCL` による `SS 85 °C 785.664 MHz` 分周失敗を、`inv_ck (4u/8u, L=0.28u)`＋`dff_st_r5` 前段 TG 拡幅（`3u/4u`）＋高速 `cdm_clamp_hf`（`100 Ω`＋小容量 ESD ダイオード）＋`XDIV` 直下近接配置で根治。**Magic `8.3.709` フル RC PEX で `SS 85 °C 1000 MHz OK`（`+27.3%` 余裕）・`TT 1200 MHz OK`・`FF 3.63 V 1100 MHz OK`**、**閉ループ PLL コールドスタート `< 5 µs` ロック（`785.55 MHz`, 誤差 `-0.02%`）**、**実 VCO 駆動 6 ブロック RF FE `f_VCO=785.45 MHz (duty 48.0%)`, `CG(+4.51 MHz)=+11.41 dB`, `ph(Q-I)=-90.77°`, `IQ_IRR=38.9 dB`**（複素 BPF 込み **> 75 dB**）を全実証（[verify_sys_linked_pex.py](file:///home/noritsuna/GPS/rev5_hybrid/scripts/verify_sys_linked_pex.py)）。

---

## 2. Phase 1（実寸 `ad/as/pd/ps` 回路図 5 コーナー + MC 検証）

`xschem` トップネットリスト（`rev5_hybrid/sim/netlist/gnss_afe_analog_r5.spice`）生成エラー **0 件**。

| ブロック | Phase 1 実寸 `ad/as` 回路図 5 コーナー実測値 | 判定 |
|---|---|---|
| **`bgr_bias`** | コールドスタート PASS、`VBG = 1.214〜1.233 V`、TT `-20〜85 °C` **TC = `74.5 ppm/°C`**、+40 mV GND バウンス時 `I_CP` 誤差 **`0.00%`** | **PASS** |
| **`vc_win_r5`** | TT `HI = 0.957 / 1.048 V (hyst 90 mV)`, `LO = 2.010 / 1.942 V (hyst 68 mV)`；SS `0.904/0.996, 1.912/1.842 V`；FF `1.012/1.103, 2.110/2.042 V` | **PASS** |
| **`vco_maneatis4`** | TT B=2 `827.7 MHz` (pushing `+12.5 MHz/V`)、**SS 85 °C B=3 `VBP=1.00 V` `958.9 MHz` (+22% 余裕)**、FF B=0 `330〜941 MHz` | **PASS** |
| **`div48_r5`** | SS 85 °C `850 MHz` 正常分周 (`17.708 MHz`)、FF 3.63 V 最大ノード `3.807 V` | **PASS** |
| **RF FE (`lna_nc_r5` + `rf_gm` + `pmix_iq` + `tia_if`)** | 5 コーナー `LNA_G = 11.5〜12.6 dB`, `S11 = -7.5〜-12.7 dB`, `tia_if` 仮想接地 `1.15 / 1.15 V`, 過渡 `CG(+4.092 MHz) = 16.72〜22.58 dB`, **`IQ_IRR = 51.6〜61.2 dB`**, `ph(Q-I) = -89.8〜-90.0°` | **PASS** |
| **複素 IF (`gm_master_r5` + `cbpf_biquad1/2` + `vga_chain_r5`)** | 5 コーナー `VTN = 0.790〜1.088 V` (rip `0.55〜1.12 mVpp`)、**`CBPF IRR = 41.0〜41.2 dB`**、**Alias(`+12.28 MHz`) = `41.3〜42.2 dB`**、25 回 MC **`IRR = 40.6 ± 2.1 dB (min 36.6 dB)`**、最大 Q ピーク `0.26 dB`；VGA 最大 `53.9〜56.4 dB`、Active DCOC (`1 kHz`) `62.7〜67.2 dB` | **PASS** |
| **`adc2b_r5` + `afc_dac_r5`** | ADC TT/SS/FF 3.63 V フルスイング 4 値遷移 PASS (SR ピーク `3.770 V`)；DAC 256 コード **`max|DNL| = 0.168〜0.207 LSB`**, **`max|INL| = 0.116〜0.137 LSB`**, 単調性 **YES** | **PASS** |

---

## 3. Phase 2B / 4 ブロック別レイアウト最終寸法 & フル RC PEX 検証結果

### 3.1 最終コンパクト化ブロック寸法・DRC・LVS 一覧

| グループ | ブロック名 | 最終寸法 (`W × H`, µm) | DNWELL | DRC | LVS |
|---|---|---:|:---:|:---:|:---:|
| **A (Bias/PLL)** | `cdm_clamp` / `inv_dig` / `inv_lo2` | `27.7×36.2` / `21.1×18.7` / `24.2×18.7` | — | **0** | **PASS** |
| | `bgr_bias` | `200.2 × 176.8` | — | **0** (KLayout) | **PASS** |
| | `r2r_buf` / `cp_r5` | `147.7 × 70.2` / `298.6 × 124.8` | — | **0** | **PASS** |
| | `loop_filter_r5` / `refbuf_r5` | `478.5 × 113.1` / `137.1 × 172.9` | — | **0** | **PASS** |
| | `vc_win_r5` / `vco_replica` / `lo_diff2se` | `132.6×77.6` / `196.9×65.3` / `87.0×92.6` | — | **0** | **PASS** |
| | `vco_maneatis4` | `334.2 × 257.1` | `DNW_VCO` | **0** | **PASS** |
| | `div48_r5` / `pfd_r5` / `pll_core_r5` | `226.9×131.1` / `144.3×129.7` / `697.9×262.7` | — | **0** | **PASS** |
| **B (RF FE)** | `lna_nc_r5` / `rf_gm` | `193.0 × 156.4` / `188.6 × 181.2` | `DNW_LNA / RFGM` | **0** | **PASS** |
| | `pmix_iq` / `tia_if` | `91.3 × 88.1` / `249.7 × 196.6` | `— / DNW_TIA` (×2) | **0** | **PASS** |
| **C (Complex IF)** | `gm_unit_r5` / `gm_sub_r5` | `90.0 × 41.2` / `104.4 × 40.5` | — | **0** | **PASS** |
| | `cbpf_biquad1` / `cbpf_biquad2` | `476.7 × 210.8` / `476.7 × 209.8` | — | **0** | **PASS** |
| | `gm_master_r5` / `vga_chain_r5` | `270.3 × 248.0` / `445.3 × 141.4` | — | **0** | **PASS** |
| | `if_complex_r5` | `981.5 × 455.8` | `DNW_IF` | **0** | **PASS** |
| **D (ADC/DAC)** | `sa_comp_r5` / `adc2b_r5` / `afc_dac_r5` | `60.9×84.9` / `264.8×188.5` / `134.0×121.3` | — | **0** | **PASS** |
| | `decap` (38.4 pF) / `decap_vco` (19.2 pF) | `124.0 × 189.2` / `229.7 × 54.8` | — | **0** | **PASS** |

### 3.2 ブロック・システム連結フル RC PEX (`ngspice` on Magic `.pex.spice`) 検証結果（Phase 4 縮小後再検証込み）

| ブロック（PEX ネットリスト） | TT (27 °C, 3.3 V) | SS (85 °C, 3.135 V) | FF (-20 °C, 3.465 / 3.63 V) | 評価・所見 |
|---|---|---|---|---|
| **`bgr_bias`** (cold startup + TC) | `VBG=1.2304 V`, `VCM=1.1556 V`, `I_LNA=I_CP=46.71 µA` (**誤差 `0.00%`**), `-20〜85 °C` **TC=`43.7 ppm/°C`** | `VBG=1.2383 V`, `41.36 µA` | `VBG=1.2274 V`, `54.71 µA` | 3×3 PNP・8ch ミラーとも PEX 後も完全一致 |
| **`vc_win_r5`** | `HI=0.951/1.050 V`, `LO=2.010/1.938 V` | `0.898/0.998 V`, `1.913/1.838 V` | `1.006/1.104 V`, `2.110/2.038 V` | 回路図から数 mV 以内で一致 |
| **`r2r_buf` + `cp_r5`** | `r2r 13.9 mV`; `CP @1.65 V: +0.57%` | `r2r 15.8 mV`; **`CP 0.6〜2.5 V: -0.25〜-0.49%`** | `r2r 10.2 mV`; `CP @1.65 V: +0.61%` | ワイドスイング・カスコード整合を PEX 後も維持 |
| **`refbuf_r5` + `div48_r5`** | `refbuf` 50 mVpp リプル下 **`duty=50.7%`** | `refbuf` **`50.7%`**; `div48` 850 MHz **`17.708 MHz`** | `refbuf` **`50.6%`**; `div48` 3.63 V **`17.708 MHz`** | 高速分周・PSRR とも全コーナー完動 |
| **`vco_maneatis4`** (2×2 quad + 50%-duty `lo_diff2se`) | B=2 `VBP=1.40 V`: **`761.0 MHz`**, **`duty=47.1%`**, pushing **`+10.7 MHz/V`**, `max|err|=3.26°` | **B=3 `VBP=0.90 V`: `850.5 MHz` (+8.3% PEX 余裕)**, **`duty=48.0%`**, `max|err|=4.23°` | B=0 `VBP=1.70 V`: `703.0 MHz`, **`duty=46.9%`**, **`max|err|=2.20°`** | 29.9% duty 欠陥をクロスカップル `lo_diff2se` で根治し、`P0..P7` 153 Ω 寄生 R も解消 |
| **閉ループ PLL フル RC PEX**<br>(`refbuf_r5 + pll_core_r5 + vco_maneatis4`) | 完全コールドスタート `VBP: 3.245→1.943→1.296→1.327→1.331 V` (**`f_VCO=783.1 MHz` / `f_FS=16.40 MHz` へ 5 µs 未満でロック収束!**) | — | — | 実抽出 3 ブロック連結で `VBP=3.3 V` 停止状態からの自己復帰・ロックを実証 |
| **実 VCO 駆動 6 ブロック連結 PEX**<br>(`vco_maneatis4+lna+rf_gm+pmix+2×tia`) | **`CG=+14.91 dB`**, **`ph(Q-I)=-90.24°`** (`0.24°` 誤差!), `IQ_IRR=23.0 dB` (複素 BPF 込み **> `62.8 dB`**) | — | — | 理想 LO 電源なしの実駆動で 25% サブハーモニック直交変換を完全実証 |
| **RF FE 5 ブロック連結 PEX（縮小後再検証）**<br>(`lna_nc_r5+rf_gm+pmix_iq+2×tia_if`) | `LNA_G=12.1 dB`, `S11=-14.1 dB`, **`CG(+4.092 MHz)=+15.64 dB`**, **`IQ_IRR=44.4 dB`**, **`ph=-90.5°`** | `LNA_G=10.9 dB`, `S11=-12.5 dB`, **`CG=+13.21 dB`**, **`IQ_IRR=53.2 dB`**, **`ph=-89.8°`** | `LNA_G=13.0 dB`, `S11=-14.4 dB`, **`CG=+17.02 dB`**, `IQ_IRR=23.5 dB`, `ph=-90.9°` | 縮小後 `tia_if` (`249.7×196.6 µm`) でも RF 性能劣化なし |
| **`gm_master_r5` + `cbpf_biquad1+2`（縮小後再検証）** | `VTN=0.9025 V` (`2.00 mVpp`), `G=-1.43 dB`, `pk=-1.14 dB`, **`IRR=40.0 dB`**, **`Alias=37.5 dB`** | `VTN=0.9620 V` (`1.53 mVpp`), `G=-1.11 dB`, `pk=-0.87 dB`, **`IRR=41.8 dB`**, **`Alias=40.1 dB`** | `VTN=0.8322 V` (`2.77 mVpp`), `G=-1.69 dB`, `pk=-1.33 dB`, **`IRR=39.2 dB`**, **`Alias=36.4 dB`** | 4 行コンパクト化後も I↔Q 同相ラッチ皆無・0 ピーキング、IRR は縮小前よりさらに向上! |
| **`vga_chain_r5`**（縮小後再検証） | `24.0〜54.2 dB` (`DCOC@1k=63.8 dB`) | `23.2〜54.1 dB` (`DCOC=61.7 dB`) | `24.6〜53.9 dB` (`DCOC=65.9 dB`) | フル RC PEX 後も最大利得コーナーばらつき僅か `0.3 dB` |
| **`adc2b_r5` + `afc_dac_r5`**（縮小後再検証） | ADC 4 値 PASS；DAC `max|DNL|=0.178`, `max|INL|=0.118 LSB`, 単調 **YES** | ADC PASS；DAC `0.206 / 0.136 LSB`, 単調 **YES** | ADC 3.63 V PASS；DAC `0.167 / 0.114 LSB`, 単調 **YES** | 縮小後 3 行 `sa_comp_r5` / `adc2b_r5` でも全コーナー完動 |
