# GF180MCU 次期 LC-VCO 用 対称差動インダクタ TEG 設計仕様・検証レポート

次期 GNSS AFE（GPS L1 / Galileo E1, $f_{\text{LO}} = 1571.328\text{ MHz}$）に搭載予定の **対称差動 LC-VCO**（主ターゲット $2 f_{\text{LO}} \approx 3.143\text{ GHz}$＋÷2 直交生成、および $1.571\text{ GHz}$ 直接発振領域）向けに設計・検証した、オンウェハ RF 評価用 **インダクタ TEG（Test Element Group）** 一式です。

---

## 0. 横 7 パッド・独立 GDS 版（`teg_7pad/` — `M1`〜`M5` フルスタック開放ガードリング ＆ `M4` 配線・北側 `CT` 引き出し）

ご指定の最新プローブパッド・ガードリング仕様に完全準拠した **独立 GDS ファイル群**（生成: [`gen_teg_7pad.py`](gen_teg_7pad.py) / 基盤コイル生成: [`gen_inductor.py`](gen_inductor.py) / EM 対応: [`sim_openems.py`](sim_openems.py) / 一覧描画: [`plot_teg_7pad.py`](plot_teg_7pad.py)）です。

### 0.1 パッド・配線・M1〜M5 ガードリング仕様
- **パッドサイズ**: `Metal5` **`80 × 80 µm`**（`Pad 37/0` パッシベーション開口 **`74 × 74 µm`**、片側 `3.0 µm` 囲いで `MSLOT5.1` 免除）
- **パッド間隙間**: **`20 µm`**（中心ピッチ **`100.0 µm`**、横 7 パッド全幅 **`680 µm`**）
- **パッド割当（一番左のみ `VSS`、真ん中と一番右を北側 `CT` ピンへ割当）**:
  - **`[Pad0: VSS, Pad1: A_P1, Pad2: A_P2, Pad3: A_CT, Pad4: B_P1, Pad5: B_P2, Pad6: B_CT]`**
  - DUT A（West 側）は Pad 1, 2（差動 `P1/P2`）＋ Pad 3（北側センタータップ `A_CT`）、DUT B（East 側）は Pad 4, 5（差動 `P1/P2`）＋ Pad 6（北側センタータップ `B_CT`）へ全ピン接続。
- **インダクタ–パッド間接続（全ピン `Metal4`）**:
  - 差動ポート `P1 / P2` はコイル直下で `Via4` アレイにより `Metal4` へ落とし、等長配線で各パッドへ接続（M1〜M5 ガードリング南辺の `M4` 通過窓をくぐり、`M5` ガード壁の連続性を保持）。
  - 北側センタータップ `CT` も `Metal4` でガードリング北側開放スリットから引き出し、各インダクタ東側外周を回って Pad 3（`A_CT`）・Pad 6（`B_CT`）へ接続。
- **M1〜M5 フルスタック開放ガードリング（`with_guard/`）と離隔距離**:
  - 外部ノイズ遮蔽のため、`COMP + Pplus + Contact + Metal1 + Via1 + Metal2 + Via2 + Metal3 + Via3 + Metal4 + Via4 + Metal5` の **全 5 層メタル垂直シールド壁**（幅 `5 µm`）を各インダクタ部のみに配置（パッド周囲には非配置）。
  - 北側に開放スリットを設けて全 5 層の閉ループ渦電流を遮断し、`Pad 0 (VSS)` から Guard Wall A（フル M1〜M5）→ Guard Wall B（`M4` 通過窓付き M1/M2/M3/M5 ブリッジ）へ接地。
  - **インダクタ–M5 ガード壁間の離隔距離は `40 µm`**（下記 OpenEMS 3D EM 検証により $L$ 変化 `< 1.1%`・$Q$ 劣化ゼロを確認済み）。
- **3 バリエーション＋3 校正標準 同時生成（計 15 独立 GDS ファイル）**:
  - **校正標準（3 ファイル — Side A/B 整合 Open/Short ＋ 教科書 Ch.19 準拠 Thru 検証）**:
    - `teg_7pad/teg7p_cal_open_short.gds`（West A = `OPEN_A`, East B = `SHORT_B`）
    - `teg_7pad/teg7p_cal_shortA_openB.gds`（West A = `SHORT_A`, East B = `OPEN_B` — Pad 0 `VSS` 距離を左右整合）
    - `teg_7pad/teg7p_cal_thru.gds`（West A = `THRU_A`, East B = `THRU_B` — Open-Short 後の $S_{11}, S_{22}\to 0, S_{21}\to 1$ 精度検証用）
  - `teg_7pad/no_guard/`（ガードリング無し版・4 ファイル：`*_nogr.gds`）
  - `teg_7pad/with_guard_open/`（M1〜M5 **開ループ** ガードリング版・4 ファイル：`*_gr_open.gds`、**LC-VCO 本番推奨**）
  - `teg_7pad/with_guard_closed/`（M1〜M5 **閉ループ** ガードリング版・4 ファイル：`*_gr_closed.gds`、渦電流影響・磁気遮蔽比較用）
- **ダミー充填対策（`Metal1_BLK`〜`Metal5_BLK` ＆ 拡張 `IND_MK (151/5)`）**:
  - コイルだけでなく `40 µm` ガードリング離隔領域・`M4` 給電線・校正標準全体まで `IND_MK` と `Metal1..5_BLK` で覆い、チップ統合時の `Dummy COMP` / `Dummy Poly2` / `Dummy Metal` 混入を完全防止。

### 0.2 独立 GDS ファイル一覧および検証結果（全 15 GDS 接続性 PASS・公式 KLayout DRC 0 violations）

> **2026-12-13 更新（監査・教科書準拠追加検証）**:
> 1. 対称インダクタのクロスオーバ不整合修正 ([VERIFY_20261212.md](VERIFY_20261212.md)) を再確認した上で、`M4` トロンボーン給電線長を微調整し、3 ターン 7-Pad TEG（`L1..L3, L6..L8`）のパッド〜`CT` 間 DC 左右差を **±0.3〜0.5%**（修正前 ±1.0〜1.3%）まで低減しました（4 ターン `L5` は 11K +1.0% / 30K +2.3%）。
> 2. `IND_MK (151/5)` を全セル＋ガード離隔＋給電線まで拡張し、さらに Side A/B 整合 `ShortA/OpenB` と `Thru` 校正標準を追加した **全 15 独立 GDS** で接続性 PASS・公式 DRC (`5LM/30K` & `5LM/11K` + `MSLOT.1`) **全件 0 violations** を確認済みです。
> 3. CMOS RF 教科書セオリーに基づく 3 ポート EM (`P1, P2, CT`) 対称性検証と GF180MCU `ngspice` LC-VCO 回路検証（デバイス特性・I-limited/V-limited・4-bit MIM SC バンク＋AMOS バラクタ・全 5 PVT コーナー・電源プッシング）の結果は [`VERIFY_20261213_GEMINI.md`](VERIFY_20261213_GEMINI.md) および [`vco_sim/`](vco_sim/) にまとめています。

| 区分 | 独立 GDS ファイル | 外形 [µm] | West 側 (A: Pad1,2,3) | East 側 (B: Pad4,5,6) | 接続性 | DRC (`5LM/30K`) | DRC (`5LM/11K`) |
|---|---|---:|---|---|---|---|---|
| **校正標準 1** | [`teg_7pad/teg7p_cal_open_short.gds`](teg_7pad/teg7p_cal_open_short.gds) | `696 × 187` | **`OA`** (`M4` Open Side A) | **`SB`** (`M4` Short Side B→`VSS`) | **PASS** | **0 violations** | **0 violations** |
| **校正標準 2** | [`teg_7pad/teg7p_cal_shortA_openB.gds`](teg_7pad/teg7p_cal_shortA_openB.gds) | `696 × 187` | **`SA`** (`M4` Short Side A→`VSS`) | **`OB`** (`M4` Open Side B) | **PASS** | **0 violations** | **0 violations** |
| **校正標準 3** | [`teg_7pad/teg7p_cal_thru.gds`](teg_7pad/teg7p_cal_thru.gds) | `696 × 173` | **`TA`** (`M4` Thru Side A) | **`TB`** (`M4` Thru Side B) | **PASS** | **0 violations** | **0 violations** |
| **ガード無し** | [`teg_7pad/no_guard/teg7p_pair1_L1_L2_nogr.gds`](teg_7pad/no_guard/teg7p_pair1_L1_L2_nogr.gds) | `731 × 511` | **`L1`** (`oct` 3T W10 D120 + `CT`) | **`L2`** (`oct` 3T W12 D140 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **ガード無し** | [`teg_7pad/no_guard/teg7p_pair2_L3_L4_nogr.gds`](teg_7pad/no_guard/teg7p_pair2_L3_L4_nogr.gds) | `730 × 543` | **`L3`** (`oct` 3T W14 D160 + `CT`) | **`L4`** (`oct` 2T W14 D160 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **ガード無し** | [`teg_7pad/no_guard/teg7p_pair3_L5_L6_nogr.gds`](teg_7pad/no_guard/teg7p_pair3_L5_L6_nogr.gds) | `730 × 509` | **`L5`** (`oct` 4T W10 D120 + `CT`) | **`L6`** (`oct` 3T W10 D150 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **ガード無し** | [`teg_7pad/no_guard/teg7p_pair4_L7_L8_nogr.gds`](teg_7pad/no_guard/teg7p_pair4_L7_L8_nogr.gds) | `705 × 483` | **`L7`** (`sq` 3T W14 D100 + `CT`) | **`L8`** (`sq` 3T W10 D100 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 開ガード (推奨)** | [`teg_7pad/with_guard_open/teg7p_pair1_L1_L2_gr_open.gds`](teg_7pad/with_guard_open/teg7p_pair1_L1_L2_gr_open.gds) | `732 × 511` | **`L1`** (`oct` 3T W10 D120 + `CT`) | **`L2`** (`oct` 3T W12 D140 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 開ガード (推奨)** | [`teg_7pad/with_guard_open/teg7p_pair2_L3_L4_gr_open.gds`](teg_7pad/with_guard_open/teg7p_pair2_L3_L4_gr_open.gds) | `763 × 543` | **`L3`** (`oct` 3T W14 D160 + `CT`) | **`L4`** (`oct` 2T W14 D160 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 開ガード (推奨)** | [`teg_7pad/with_guard_open/teg7p_pair3_L5_L6_gr_open.gds`](teg_7pad/with_guard_open/teg7p_pair3_L5_L6_gr_open.gds) | `744 × 509` | **`L5`** (`oct` 4T W10 D120 + `CT`) | **`L6`** (`oct` 3T W10 D150 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 開ガード (推奨)** | [`teg_7pad/with_guard_open/teg7p_pair4_L7_L8_gr_open.gds`](teg_7pad/with_guard_open/teg7p_pair4_L7_L8_gr_open.gds) | `708 × 483` | **`L7`** (`sq` 3T W14 D100 + `CT`) | **`L8`** (`sq` 3T W10 D100 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 閉ガード** | [`teg_7pad/with_guard_closed/teg7p_pair1_L1_L2_gr_closed.gds`](teg_7pad/with_guard_closed/teg7p_pair1_L1_L2_gr_closed.gds) | `732 × 511` | **`L1`** (`oct` 3T W10 D120 + `CT`) | **`L2`** (`oct` 3T W12 D140 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 閉ガード** | [`teg_7pad/with_guard_closed/teg7p_pair2_L3_L4_gr_closed.gds`](teg_7pad/with_guard_closed/teg7p_pair2_L3_L4_gr_closed.gds) | `763 × 543` | **`L3`** (`oct` 3T W14 D160 + `CT`) | **`L4`** (`oct` 2T W14 D160 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 閉ガード** | [`teg_7pad/with_guard_closed/teg7p_pair3_L5_L6_gr_closed.gds`](teg_7pad/with_guard_closed/teg7p_pair3_L5_L6_gr_closed.gds) | `744 × 509` | **`L5`** (`oct` 4T W10 D120 + `CT`) | **`L6`** (`oct` 3T W10 D150 + `CT`) | **PASS** | **0 violations** | **0 violations** |
| **M1〜M5 閉ガード** | [`teg_7pad/with_guard_closed/teg7p_pair4_L7_L8_gr_closed.gds`](teg_7pad/with_guard_closed/teg7p_pair4_L7_L8_gr_closed.gds) | `708 × 483` | **`L7`** (`sq` 3T W14 D100 + `CT`) | **`L8`** (`sq` 3T W10 D100 + `CT`) | **PASS** | **0 violations** | **0 violations** |

### 0.3 M1〜M5 フルスタック開放ガードリング離隔距離の OpenEMS 3D EM 検証（`L3`, `M4` 給電, `gf180mcuD 11kÅ`）

最有力候補 `L3`（`oct 3T W14 D160`, `M4` 引き出し）に対し、`sim_openems.py`（`M1`〜`M5`＋`Via1`〜`Via4` 全層モデル、`--mesh-cell 2.0 µm`）で M1〜M5 ガードリング距離依存性を検証しました。

| 条件（`M4` 給電統一） | $L_{\text{diff}}$ @1.58G [nH] | $L_{\text{diff}}$ @3.13G [nH] | $R_{\text{diff}}$ @3.13G [Ω] | **$Q_{\text{diff}}$ @3.13G** | **$R_p = Q\omega L$ [Ω]** | $Q_{\text{peak}}$ | $f_{\text{SRF}}$ [GHz] |
|---|---:|---:|---:|---:|---:|---:|---:|
| ガードリング無し（`study_L3_nogr_m4`） | 2.818 | 2.917 | 9.32 | **6.15** | 353 | 7.19 | 12.17 |
| M1〜M5 開ループガード `gap = 25 µm` | 2.825 | 2.929 | 9.15 | **6.29** | 362 | 7.10 | 11.91 |
| **M1〜M5 開ループガード `gap = 40 µm`（LC-VCO 推奨）** | **2.849** | **2.948** (+1.1%) | **9.22** | **6.28** (劣化なし) | **364** | **6.95** | **11.90** |
| **M1〜M5 閉ループガード `gap = 40 µm`（比較用）** | **2.635** | **2.742** (**−6.0%**) | **9.68** (+3.9%) | **5.57** (**−11.3% vs 開**) | **300** (**−17.6%**) | **6.81** | **12.21** |

- 理論どおり、同一離隔 `gap = 40 µm` でも **閉ループ** にすると M1〜M5 低抵抗リング内の周回渦電流により **$L$ が −6〜7%、$Q$ が −11.3%、タンク並列抵抗 $R_p = Q\omega L$ が −17.6% 低下** することを OpenEMS 3D EM で定量確認しました。
- 一方 **開ループ（`gap = 40 µm`）** は $L / Q$ 劣化ゼロで M1〜M5 シールドを確保できるため、**次期 LC-VCO 本番には `with_guard_open/`（開ループ）を推奨**、TEG 上で `no_guard/`・`with_guard_open/`・`with_guard_closed/` の 3 条件を比較実測できます。
- また、`L8`（`sq 3T W10 D100`, `D_out = 172 µm`）は `11kÅ` 2-port EM で `L_diff = 2.004 nH`, `R = 8.22 Ω`, `Q_diff = 4.79 @ 3.13 GHz` (`Q_peak = 7.31`, `f_SRF = 16.80 GHz`) を確認済みです。

![横 7 パッド独立 GDS 一覧（ガード無し vs インダクタ部のみ M1〜M5 ガード付き）](teg_7pad/teg_7pad_overview.png)

---

## (参考) 旧 West–East GSG 10 セル統合版（`teg/`）

- **対象プロセス**: GF180MCU 5 層メタル（`gf180mcuD` `5LM/11K` 実装ターゲット、`5LM/30K` 厚膜オプションとも完全 DRC 互換）
- **最上位 GDS**: [`teg/ind_teg_top.gds`](teg/ind_teg_top.gds)（10 セル統合、**`1012.0 × 2219.0 µm`**）
- **チップ搭載互換性**: `rev5_hybrid` `slot 0p5x1` の南側空きコア領域（`1052 × 2333 µm`）へそのまま収まる寸法で設計
- **公式 KLayout DRC**: **`5LM/30K` = 0 violations / `5LM/11K` = 0 violations**（`MSLOT.1` 含む）
- **電気的接続性**: 全 10 セル（`OP / SH / TH / L1..L7`）マルチレイヤ接続性検証 **10/10 PASS**

---

## 1. ディレクトリ・生成ファイル一覧

| ファイル / ディレクトリ | 役割 |
|---|---|
| [`gen_teg.py`](gen_teg.py) | 10 セル TEG 一括自動生成＋マルチレイヤ接続性検証＋`MSLOT.1` セルフチェック |
| [`run_teg_em.py`](run_teg_em.py) | 全 7 DUT の OpenEMS 3D FDTD 一括 2-port シミュレーション＆Mohan 整合チェッカー |
| [`deembed_teg.py`](deembed_teg.py) | VNA 実測 `.s2p` 向け Koolen Open-Short ディエンベディング＆$L/R/Q/f_{\text{SRF}}$ 抽出ツール |
| [`plot_teg.py`](plot_teg.py) | フロアプラン・拡大レイアウト・OpenEMS 比較グラフ自動描画スクリプト |
| [`teg/ind_teg_top.gds`](teg/ind_teg_top.gds) | 10 セル統合 TEG 最上位 GDS（`1012.0 × 2219.0 µm`） |
| [`teg/ind_teg_top_manifest.json`](teg/ind_teg_top_manifest.json) | 全 10 セルのプローブ座標・寸法・接続性・設計パラメータ一覧 JSON |
| [`teg/cells/`](teg/cells/) | 個別 TEG セル GDS（`teg_cal_open/short/thru.gds`, `teg_dut1..7_*.gds`） |
| [`teg/bare/`](teg/bare/) | OpenEMS 用単体インダクタ GDS/JSON、2-port `.s2p`、SPICE $\pi$ モデル（`_pi.spice`）、EM 結果 |
| [`teg/ind_teg_em_summary.json`](teg/ind_teg_em_summary.json) | 全 7 DUT の OpenEMS 3D FDTD（`gf180mcuD 11kÅ`）抽出数値サマリ |

---

## 2. TEG 構成とパラメータ選定の考え方（なぜ 7 DUT + 3 校正標準か）

単一形状のインダクタだけを載せると、実測した $L(f), Q(f), f_{\text{SRF}}$ がシミュレーションとずれた際に「メタルシート抵抗 $R_{\text{sh}}$」「Si 基板導電率 $\sigma_{\text{sub}}$」「層間膜容量 $C_{\text{ox}}$」「ターン間容量 $C_p$」のどれが原因かを分離できません。

本 TEG では、**3.143 GHz LC-VCO タンクの実用インダクタンス領域（$1.3\text{–}4.0\text{ nH}$）を網羅しつつ、互いに直交する制御比較ペア**を組むことで、1 回の試作で **実機最有力候補の直接選定** と **OpenEMS / SPICE モデルの全物理パラメータ一意同定** を同時に実現しています。

### 2.1 全 10 セル配置・仕様一覧

全 DUT は **対称差動（Danesh/Long 交互クロスオーバ）＋センタータップ（`CT`）＋開放型 P-sub ガードリング（`open`）** 構成で、次期 LC-VCO にそのまま流用できる同一コア形状です。

| ID | 配置 `(col,row)` | セル名 | 形状 / 構成 | $N$ | $W / S / D_{\text{in}}$ [µm] | $D_{\text{out}}$ [µm] | Mohan 推定 $L$ [nH] | 西 `S1` 座標 [µm] | 東 `S2` 座標 [µm] | 役割・比較軸 |
|---|---|---|---|---:|---|---:|---:|---|---|---|
| **`OP`** | `(0, 0)` | `teg_cal_open` | Open 校正標準 | — | — | — | — | `(36, 136)` | `(456, 136)` | パッド・給電線並列寄生 $Y_{\text{open}}$ 除去 |
| **`SH`** | `(1, 0)` | `teg_cal_short` | Short 校正標準 | — | — | — | — | `(556, 136)` | `(976, 136)` | 給電線直列寄生 $Z_{\text{short}}$ 除去 |
| **`TH`** | `(0, 1)` | `teg_cal_thru` | Thru 検証標準 | — | $W=10$ 直結 | — | — | `(36, 586)` | `(456, 586)` | VNA 校正・コンタクト抵抗・M5 $R_{\text{sh}}$ 直接検証 |
| **`L1`** | `(1, 1)` | `teg_dut1_oct_3t_w10_d120` | 八角・対称 + CT | 3 | `10 / 3 / 120` | 192 | 2.18 | `(556, 586)` | `(976, 586)` | **基準リファレンス**（既検証 `vco_oct_sym_3t` 同一形状） |
| **`L2`** | `(0, 2)` | `teg_dut2_oct_3t_w12_d140` | 八角・対称 + CT | 3 | `12 / 3 / 140` | 224 | 2.54 | `(36, 1036)` | `(456, 1036)` | **3.14 GHz バランス最有力**（$C_{\text{tank}} \approx 1.0\text{ pF}$） |
| **`L3`** | `(1, 2)` | `teg_dut3_oct_3t_w14_d160` | 八角・対称 + CT | 3 | `14 / 3 / 160` | 256 | 2.90 | `(556, 1036)` | `(976, 1036)` | **`11kÅ` 高 $Q$ 最有力候補**（広幅 $W=14\text{ µm}$ で $R_p$ 最大化） |
| **`L4`** | `(0, 3)` | `teg_dut4_oct_2t_w14_d160` | 八角・対称 + CT | 2 | `14 / 3 / 160` | 222 | 1.36 | `(36, 1486)` | `(456, 1486)` | **ターン数比較 ($N=2$ vs `L3` $N=3$)**・高 $f_{\text{SRF}}$ / 大振幅 VCO 向け |
| **`L5`** | `(1, 3)` | `teg_dut5_oct_4t_w10_d120` | 八角・対称 + CT | 4 | `10 / 3 / 120` | 218 | 3.79 | `(556, 1486)` | `(976, 1486)` | **ターン数比較 ($N=4$ vs `L1` $N=3$)**・低消費電力 3.14G / 直接 1.57G 向け |
| **`L6`** | `(0, 4)` | `teg_dut6_oct_3t_w10_d150` | 八角・対称 + CT | 3 | `10 / 3 / 150` | 222 | 2.79 | `(36, 1936)` | `(456, 1936)` | **配線幅分離 (`L3` $W=14$ vs `L6` $W=10$、同 $L\approx 2.8\text{ nH}$)**・内径比較 (vs `L1`) |
| **`L7`** | `(1, 4)` | `teg_dut7_sq_3t_w14_d100` | 正方・対称 + CT | 3 | `14 / 3 / 100` | 196 | 2.05 | `(556, 1936)` | `(976, 1936)` | **八角 vs 正方比較（`L1` と同面積 195 µm・同 $L\approx 2.0\text{ nH}$ で広幅 $W=14$ 評価）** |

### 2.2 制御比較ペアで分離できる物理パラメータ

1. **`L1` vs `L5`（$N=3$ vs $4$、同 $W=10, D_{\text{in}}=120$）** および **`L3` vs `L4`（$N=3$ vs $2$、同 $W=14, D_{\text{in}}=160$）**:
   磁気結合 $L \propto N^2$ とターン間容量 $C_p$・クロスオーバ抵抗の寄与を精密に分離。
2. **`L3` vs `L6`（同 $L \approx 2.8\text{ nH}$ で $W=14$ vs $10\text{ µm}$）**:
   同インダクタンスでの金属抵抗 $R_{\text{sh}}$ と酸化膜容量 $C_{\text{ox}}$・渦電流のトレードオフを直接実測。
3. **`L1` vs `L6`（同 $N=3, W=10$ で $D_{\text{in}}=120$ vs $150\text{ µm}$）**:
   コイル面積増大に伴う Si 基板渦電流（$\sigma_{\text{sub}}$）スケーリングを分離。
4. **`L1`（八角 $W=10, D_{\text{out}}=192$）vs `L7`（正方 $W=14, D_{\text{out}}=196$）**:
   小面積制約下では正方形状のほうがクロスオーバ平辺が広く $W=14\text{ µm}$ を収容できるため、薄肉 `11kÅ` プロセスで正方広幅と八角標準のどちらが高 $Q$ かをシリコン上で直接決着可能。

---

## 3. RF プローブパッド・グラウンドフレーム設計

- **プローブ規格**: 標準 **2 ポート West–East `100 µm` ピッチ GSG** マイクロプローブ対応（FormFactor ACP / Z-Probe / Picoprobe 等）。
- **固定プローブ間隔＆一様ステッピング**:
  - West–East プローブ中心間隔: 全 10 セル共通 **`420 µm`**（一度プローブ間隔を合わせれば再調整不要）
  - 配列ステップ: 列間隔 **`ΔX = 520 µm`**、行間隔 **`ΔY = 450 µm`**（2 列 × 5 行）
  - 各パッド寸法: `Metal5` **`56 × 56 µm`**、`Pad (37/0)` パッシベーション開口 **`50 × 50 µm`**（片側 `3.0 µm` 囲いで `MSLOT5.1` 免除条件を満たす）
- **低寄生・高アイソレーション `S` パッド構造**:
  - 信号パッド（`S1 / S2`）は `Metal5`＋`Pad` 開口のみとし、直下に **接地スリット `Metal1` シールド**（幅 `16 µm` × 3 本、`< 30 µm` で `MSLOT1.1` 準拠）を配置。
  - パッド直下の損失性 Si 基板結合を遮断し、パッド容量を純粋かつ低損失な $C_{\text{ox}} \approx 28\text{ fF}$ に固定することで Open-Short ディエンベディング精度を最大化。
- **開放型 U 字グラウンドフレーム（渦電流ループ防止）**:
  - `G_WN – G_WS – (南側 M1〜M5 共通グラウンドバス) – G_ES – G_EN` の **北側開放 U 字構造** を採用し、コイル外周に 1 ターン閉ループ短絡電流が誘導されることによる $L / Q$ 劣化を完全に防止。
  - 給電線（`y = 0` 直線 `Metal5` 幅 `10 µm`）直下 `24 µm` の位置にローカル・グラウンドシェルフを設け、`CAL_SHORT` の短絡スタブ長を最短 `24 µm`（インダクタンス `< 8 pH`）に抑制。
- **共通リファレンス面**:
  - 全 7 DUT のコイル下端を `y = +24 µm` に統一し、`P1 / P2` ポートが `x = ±3 µm, y = 0` の完全同一座標で給電線へ合流するため、**1 組の `CAL_OPEN` / `CAL_SHORT` で全 7 DUT を高精度にディエンベディング可能**。
- **顕微鏡視認用 ID マーキング**:
  - 各セル左上に DRC 準拠のマンハッタン `Metal5`（線幅 `2.6 µm`）で **`OP / SH / TH / L1..L7`** を刻印済み。

### 3.1 フロアプランおよび詳細レイアウト

![10 セル TEG フロアプラン](teg/ind_teg_top_floorplan.png)

![校正標準および代表 DUT 拡大レイアウト](teg/ind_teg_top_details.png)

---

## 4. DRC・接続性検証結果

| 検証項目 | 対象 | 結果 |
|---|---|---|
| 公式 GF180MCU KLayout DRC (`5LM/30K` + `MSLOT.1`) | `teg/ind_teg_top.gds`（全 10 セル統合） | **PASS (0 violations)** |
| 公式 GF180MCU KLayout DRC (`5LM/11K` / `gf180mcuD` + `MSLOT.1`) | `teg/ind_teg_top.gds`（全 10 セル統合） | **PASS (0 violations)** |
| マルチレイヤ接続性検証（`M1`〜`M5` / `Via1`〜`Via4`） | 全 10 セル個別 GDS | **10/10 PASS**（`OP`: 全分離、`SH`: 全短絡、`TH`/`L1..L7`: `S1-S2` 導通・`GND` 絶縁・全 M1 シールド＆ガードリング接地確認） |
| `slot 0p5x1` 南側空きコア収容性（`1052 × 2333 µm`） | `teg/ind_teg_top.gds` | **PASS**（`1012.0 × 2219.0 µm`、X 余裕 `40 µm` / Y 余裕 `114 µm`） |

---

## 5. OpenEMS 3D FDTD 電磁界シミュレーション予測結果（`gf180mcuD 11kÅ`）

実際の `wafer.space` プロセス条件である **`gf180mcuD` `11kÅ`（`Metal5 = 1.0 µm` モデル、基板導電率 $\sigma_{\text{sub}} = 10\text{ S/m}$）** にて、全 7 DUT の単体コア（`teg/bare/bare_dut*.json`）に対し、ターン間隔 `3.0 µm` での斜辺ステアケース短絡を防ぐ `--mesh-cell 2.0 µm` 条件で **フル 2 ポート OpenEMS 3D FDTD（`0.5–20 GHz`）** を実施し、Touchstone `.s2p` と SPICE $\pi$ モデル（`_pi.spice`）を全件抽出しました。

| ID | 形状・寸法 ($N / W / D_{\text{in}}$) | $D_{\text{out}}$ [µm] | Mohan $L$ [nH] | $L_{\text{diff}}$ @1.60G [nH] | $L_{\text{diff}}$ @3.13G [nH] | $R_{\text{diff}}$ @3.13G [Ω] | $Q_{\text{diff}}$ @1.60G | **$Q_{\text{diff}}$ @3.13G** | **$R_p = Q\omega L$ @3.13G [Ω]** | $Q_{\text{peak}}$ @ $f$ [GHz] | $f_{\text{SRF}}$ [GHz] | $C_{\text{tank}}$ @3.143G [pF] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **`L1`** | `oct` 3T / W10 / D120 | 192 | 2.176 | 2.076 | 2.120 | 7.96 | 2.94 | 5.23 | 218 | 8.14 @ 7.71 | 16.69 | 1.21 |
| **`L2`** | `oct` 3T / W12 / D140 | 224 | 2.538 | 2.417 | 2.488 | 8.17 | 3.53 | **5.98** | 293 | 7.94 @ 6.27 | 14.13 | 1.03 |
| **`L3`** | `oct` 3T / W14 / D160 | 256 | 2.901 | 2.767 | **2.885** | 8.67 | **3.99** | **6.54** | **371** | 7.86 @ 5.25 | 12.05 | 0.89 |
| **`L4`** | `oct` 2T / W14 / D160 | 222 | 1.362 | 1.285 | 1.290 | 4.60 | 3.15 | 5.51 | 140 | **9.38** @ 9.40 | `> 20` | 1.99 |
| **`L5`** | `oct` 4T / W10 / D120 | 218 | 3.786 | 3.681 | 3.968 | 13.70 | 3.51 | 5.69 | **444** | 6.38 @ 4.57 | 9.48 | 0.65 |
| **`L6`** | `oct` 3T / W10 / D150 | 222 | 2.789 | 2.654 | 2.741 | 9.73 | 3.18 | 5.54 | 299 | 7.56 @ 6.35 | 13.87 | 0.94 |
| **`L7`** | `sq` 3T / W14 / D100 | 196 | 2.047 | 1.939 | 1.973 | 6.99 | 3.37 | **5.55** | 215 | 7.50 @ 6.77 | 15.58 | 1.30 |

![全 7 DUT OpenEMS 3D FDTD 比較（gf180mcuD 11kA）](teg/ind_teg_top_em_11k.png)

### 5.1 次期 LC-VCO 設計に向けた主な知見（OpenEMS `11kÅ` 結果より）

1. **`L3`（`oct 3T W=14 Din=160`）が 3.143 GHz LC-VCO の最有力候補**:
   - `11kÅ` 薄肉メタル環境で **3.13 GHz における最高 $Q_{\text{diff}} = 6.54$**（基準 `L1` 比 +25%）かつ並列タンク共振抵抗 **$R_p = 371\ \Omega$**（`L1` 比 +70%）を達成。必要タンク容量は $0.89\text{ pF}$ で、クロス結合対＋4-bit MIM バンク＋バラクタ＋÷2 負荷とちょうど整合し、$f_{\text{SRF}} = 12.05\text{ GHz}$ も十分な余裕があります。
2. **`L2`（`oct 3T W=12 Din=140`）は面積と性能のベストバランス**:
   - `L3` より一回り小型（`224 µm`）ながら $Q = 5.98$、$R_p = 293\ \Omega$、$C_{\text{tank}} = 1.03\text{ pF}$、$f_{\text{SRF}} = 14.13\text{ GHz}$。
3. **`L5`（`oct 4T W=10 Din=120`）は最小消費電流 LC-VCO / 1.571 GHz 直接発振にも対応**:
   - 3.13 GHz で最大 $R_p = 444\ \Omega$（$C_{\text{tank}} = 0.65\text{ pF}$）、1.571 GHz 直接発振でも $L = 3.68\text{ nH}$・$C_{\text{tank}} = 2.79\text{ pF}$ として動作可能。
4. **小面積（`~195 µm`）では正方広幅 `L7` が八角標準 `L1` を上回る**:
   - `11kÅ` プロセスでは導体抵抗が支配的なため、同面積・同 $L$ 条件で $W=14\text{ µm}$ を確保できる正方 `L7` のほうが 1.6〜3.15 GHz で `L1`（八角 $W=10\text{ µm}$）より高 $Q$（`5.55` vs `5.23` @ 3.13 GHz）になることが予測されました。実測で直接検証できます。

> **注**: `30kÅ (3.0 µm)` 厚膜オプションでの予測特性を取得したい場合は、`run_teg_em.py --metal-options 30k --mesh-cell 2.0` を実行するだけで全 7 DUT の 30kÅ `.s2p` / `_pi.spice` / 比較グラフが自動生成されます。

---

## 6. オンウェハ実測および Open-Short ディエンベディング手順

### 6.1 測定手順
1. **プローブ校正**: `100 µm` ピッチ GSG プローブ（West / East 対向、間隔 `420 µm`）を ISS 校正基板にて SOLT / LRRM でプローブ先端校正（推奨掃引 `0.1–20 GHz`、IFBW `<= 1 kHz`）。
2. **校正標準の実測**: 最初に `[OP]` (`teg_cal_open`) → `[SH]` (`teg_cal_short`) → `[TH]` (`teg_cal_thru`) の 2 ポート $S$ パラメータを `.s2p` 形式で保存。
   - `[TH]` で $S_{21}$ の挿入損失と位相が滑らかであること・プローブ接触抵抗が安定していることを確認。
3. **DUT 実測**: 同じプローブ間隔のまま `(ΔX=520 µm, ΔY=450 µm)` で `[L1]`〜`[L7]` へステッピングし、各 2 ポート `.s2p` を取得。

### 6.2 Open-Short ディエンベディング実行例（`deembed_teg.py`）

Koolen の 2 ステップ Open-Short 法により、GSG パッド容量 $Y_{\text{open}}$ および給電線直列インピーダンス $Z_{\text{short}}$ を除去し、純粋なインダクタ単体の $S$ パラメータと差動 $L / R / Q / f_{\text{SRF}}$ を抽出します。

$$Y_{\text{DUT}} = \left[ \left(Y_{\text{meas}} - Y_{\text{open}}\right)^{-1} - \left(Y_{\text{short}} - Y_{\text{open}}\right)^{-1} \right]^{-1}$$

```bash
PY="$HOME/tools/openEMS/venv/bin/python3"
# 1. THRU 標準のディエンベディング精度検証（教科書 Ch.19: S11/S22 < -20 dB, |S21| ~ 0 dB, 位相 ~ 0 deg を確認）
$PY /home/noritsuna/GPS/inductor/deembed_teg.py \
  --thru  meas_TA.s2p \
  --open  meas_OA.s2p \
  --short meas_SA.s2p \
  --f-target 3.143

# 2. DUT（例: Side A の L3）を同じ Side A の Open/Short でディエンベディング
$PY /home/noritsuna/GPS/inductor/deembed_teg.py \
  --dut   meas_L3.s2p \
  --open  meas_OA.s2p \
  --short meas_SA.s2p \
  --f-target 3.143 \
  --out-prefix meas_L3_deembed
```

> **ディエンベディング精度の事前検証**: 特異行列を回避する厳密 $S$ 行列表現へ改良済み。合成 7-Pad＋M4 給電線寄生（$C_{\text{pad}} = 95\text{ fF}$, $R_{\text{sub}} = 350\ \Omega$, $C_{\text{cpl}} = 4\text{ fF}$, $Z_{\text{feed}} = 1.2 + j\omega\cdot 0.18\text{ nH}$）上で、`THRU` は $S_{11}=S_{22}=-240\text{ dB}, S_{21}=0.0000\text{ dB} / 0.000^\circ$、`DUT`（$L=2.88\text{ nH}, R=8.5\ \Omega$）はマシン精度で完全復元することを確認済みです。

---

## 7. 再生成コマンド

```bash
PY="$HOME/tools/openEMS/venv/bin/python3"

# 1. 10 セル TEG GDS + マニフェスト JSON + 接続性検証
$PY /home/noritsuna/GPS/inductor/gen_teg.py

# 2. 公式 GF180MCU KLayout DRC (5LM/30K & 5LM/11K + MSLOT.1)
$PY /home/noritsuna/GPS/inductor/drc_check.py \
  /home/noritsuna/GPS/inductor/teg/ind_teg_top.gds --metal-top 30K,11K

# 3. 全 7 DUT OpenEMS 3D EM 一括抽出（11kÅ / 30kÅ）
$PY /home/noritsuna/GPS/inductor/run_teg_em.py --metal-options 11k --mesh-cell 2.0

# 4. フロアプラン・詳細図・EM 比較プロット描画
$PY /home/noritsuna/GPS/inductor/plot_teg.py
```
