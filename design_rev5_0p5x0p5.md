# GNSS AFE rev.5（`slot 0p5x0p5` 次期抜本設計案）詳細設計書

- **対象プロセス / スロット**: GlobalFoundries GF180MCU (`gf180mcuD`, 3.3 V デバイス、`nfet_03v3` / `pfet_03v3` / `ppolyf_u_1k` / `cap_mim_2f0_m4m5_noshield` / `pnp_05p00x05p00` / `DNWELL`)、Wafer.Space **`slot 0p5x0p5`**（`DIE_AREA = 1936 × 2531 µm`, `CORE_AREA = 1052 × 1647 µm`, 固定 56 パッドフレーム）
- **位置づけ**: 提出準備済みの `slot 0p5x1` 版（rev.4b + `megabytebeat`, SHA-256 `7baecb31...`）とは完全に分離し、`0p5x0p5` スロットを**次期シャトル向け抜本刷新リビジョン（rev.5）**として位置づける詳細設計仕様
- **対象規格・用途**: 民生・教育・基礎研究向け GPS L1 C/A + Galileo E1 アナログフロントエンド IC（1575.42 MHz, 複素 Low-IF +4.092 MHz, $f_s = 16.368\text{ MS/s}$ I/Q 2-bit 出力、MAX2769 相当）
- **理論的根拠**: NotebookLM「CMOS」資料群（Razavi『アナログCMOS集積回路の設計（基礎/応用/演習）』、R. Jacob Baker『CMOS Circuit Design, Layout, and Simulation (3rd Ed.)』、Weste & Harris『CMOS VLSI回路設計』、『RF集積回路の設計法』、『アナログRF_CMOS集積回路設計（基礎/応用）』、『PWM電源コントローラの開発に学ぶCMOSアナログIC回路の実務設計』、『LSI設計者のためのCMOSアナログ回路入門』、『PLL回路の設計と応用』、『5.LSI設計入門』）および `gf180mcuD.tech` PDK 実ルール
- **2026-11-29 追記 (現行版との違い)**: 実装は `slot 0p5x1` (縦長ハーフスロットの北端配置) に移り、回路も本書の記述から変わっています。変更点は本書末尾の **12 節**、検証結果は [doc/rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md) と [RESULT.md](RESULT.md) の 0 節を見てください。1〜11 節は `slot 0p5x0p5` 版の設計・実装時点の記述のままです。

---

## 1. アーキテクチャ刷新の概要（rev.4b からの抜本変更点）

rev.4b の再監査で明らかになった構造的制約（4 段縦積みミキサ `MG1/MG2` の全コーナー三極管脱落、実数 LPF によるイメージ帯透過、長距離電圧バイアス分配の IR ドロップ起因 9% CP ミスマッチ、NMOS バッファの低電圧崩壊、異サイズソリッド MIM のフリンジ比ずれ、`ISOSUB` 仮想マーカのみの基板分離、ドメイン間 ESD 保護欠如）をすべて根本解消するため、以下のアーキテクチャへ刷新します。

```mermaid
flowchart LR
    ANT["RFIN (50Ω SE, M5 GSG)"] --> LNA["lna_nc_r5<br/>NC Balun LNA<br/>(DNW_LNA, +13.5 dB)"]
    LNA --> RFGM["rf_gm<br/>Complementary Class-AB<br/>RF Transconductor"]
    RFGM -->|"AC 4pF"| PMIX["pmix_iq<br/>25% Sub-Harmonic<br/>Passive I/Q Mixer<br/>(DNW_MIX, DC=0)"]
    PMIX -->|"I± (Virtual GND)"| TIAI["tia_if (I)<br/>Rf=1kΩ // Cf=8pF<br/>(+16 dB)"]
    PMIX -->|"Q± (Virtual GND)"| TIAQ["tia_if (Q)<br/>Rf=1kΩ // Cf=8pF<br/>(+16 dB)"]
    TIAI --> CBPF["cbpf_iq<br/>4th-Order Complex<br/>Polyphase Gm-C BPF<br/>(+4.092 MHz, IRR>30dB)<br/>(DNW_IF)"]
    TIAQ --> CBPF
    CBPF --> VGAI["vga_r5 (I) + DCOC<br/>3x Prog + 1x Fix"]
    CBPF --> VGAQ["vga_r5 (Q) + DCOC<br/>3x Prog + 1x Fix"]
    VGAI --> ADCI["adc2b_r5 (I)<br/>Preamp + SA Latch"]
    VGAQ --> ADCQ["adc2b_r5 (Q)<br/>Preamp + SA Latch"]
    ADCI -->|"CDM R+Clamp"| DIG["chip_core_r5<br/>SPI + Auto-AGC<br/>(VDD/VSS)"]
    ADCQ -->|"CDM R+Clamp"| DIG

    REFIN["REFIN 16.368 MHz<br/>(VDDV ESD)"] --> REFBUF["refbuf_r5<br/>Diff Limiting Amp<br/>(DNW_VCO)"]
    REFBUF --> PFD["pfd + cp_r5<br/>Wide-Swing Cascode<br/>+ R2R Buffer"]
    PFD --> LF["loop_filter_r5<br/>3rd-Order Passive"]
    LF --> VCO["vco_maneatis4<br/>4-Stage Symmetric Load<br/>+ Replica Bias<br/>785.664 MHz (DNW_VCO)"]
    VCO -->|"8-Phase Equal Bus"| PMIX
    VCO --> DIV["div48_r5 (Static TG)<br/>16.368 MHz"]
    DIV --> PFD
    DIV --> ADCI
    DIV --> ADCQ
    REFBUF --> GMM["gm_master_r5<br/>Parasitic-Insensitive SC<br/>Unit MIM Auto-Tune"]
    GMM -->|"VTN"| CBPF
    BGR["bgr_bias<br/>Vertical PNP 1:8<br/>8-ch Current Dist"] -.->|"I_REF = 50uA x 8"| LNA
    BGR -.->|"I_REF"| VCO
    BGR -.->|"I_REF"| PFD
```

### rev.4b vs rev.5 目標仕様比較表

| 項目 | rev.4b（現行・`0p5x1` 凍結） | rev.5（本設計・`0p5x0p5`） | 改善の根拠 |
|---|---|---|---|
| **ミキサ方式** | 4 段縦積みアクティブ・サブハーモニック・ギルバート（`MG1/2` 全コーナー三極管） | **相補 RF $G_m$ ＋ 25 % デューティ非重複パッシブ・サブハーモニックミキサ ＋ 仮想接地 TIA** | ヘッドルーム余裕 +1.5 V、スイッチ 1/f 雑音ゼロ、I/Q 負荷分離、$IIP_3$ +10〜15 dB |
| **IF フィルタ** | 実数 4 次 Butterworth $G_m$-C LPF（イメージ抑圧 0 dB） | **複素 4 次 Butterworth ポリフェーズ $G_m$-C BPF（中心 +4.092 MHz, BW 1.6–6.6 MHz）** | オンチップ **IRR 30–35 dB**、12.28 MHz 折り返し阻止 > 40 dB |
| **自動調整 SC** | 寄生容量感応 2 スイッチ SC ＋ 異サイズ単一 MIM プレート | **寄生容量非感応 4 スイッチ差動 SC ＋ 1/2 ダミースイッチ ＋ 5×5 µm 単位セル MIM アレイ** | フリンジ比完全一致、寄生容量非依存、PVT 中心周波数・帯域誤差 < ±3 % |
| **$G_m$ セル / CMFB** | 無縮退差動対（FF $V_{ov}=0.20\text{ V}$）＋ Nauta クロス負荷 | **線形 MOS ソース縮退差動対 ＋ 独立 2 差動対 CMFB（位相補償付）** | 大信号直線性 3× 向上、ランダムミスマッチ負性抵抗発振を構造的に根絶 |
| **VCO** | 擬似差動 4 段インバータリング（起動回路必要、pushing 45 MHz/V） | **Maneatis 対称負荷 4 段完全差動リング VCO ＋ レプリカバイアス（785.664 MHz）** | 同相ラッチ皆無（起動回路不要）、**Supply Pushing < 5 MHz/V**（~10× 改善） |
| **チャージポンプ / バッファ** | 非カスコード電流源 ＋ NMOS 入力 5T OTA（1.4 V 以下で崩壊） | **広スイングカスコード電流源 ＋ Rail-to-Rail 相補入力バッファ ＋ 1/2 ダミースイッチ** | コンプライアンス `0.45–2.80 V`、UP/DOWN 誤差 < 0.5 %、スプリアス < −55 dBc |
| **バイアス源・分配** | 定 $g_m$（非カスコード）＋ 長距離 `NB`/`PB` 電圧分配 | **寄生縦型 PNP (`1:8`) BGR 基準電流源 ＋ 8 系統 `50 µA` 電流分配＋局所ミラー** | IR ドロップ起因の 9% CP ミスマッチ・20% バイアス誤差を **< 0.3 %** に根絶 |
| **基板ノイズ分離** | `ISOSUB` 仮想マーカ + `lna_nc` のみ二重ガードリング | **4 系統独立 `DNWELL`（トリプルウェル）＋ 連続二重ガードバンド ＋ 雑音源二重ガードリング** | 実シリコン p 基板からの DC/低周波ノイズ結合を物理遮断 |
| **ESD / パッド帰属** | `VSSA`↔`VSS` 開放、ドメイン跨ぎ 20 本無保護、`REFIN` デジタル ESD | **`VSSA`↔`VSS` 逆並列 ESD ダイオード ＋ 全 22 信号 CDM 抵抗＆クランプ ＋ 北辺アナログ ESD 統一** | HBM/CDM 破壊・パワーシーケンス逆流・`REFIN` 電源ノイズ結合を完全解消 |
| **EM / 信頼性** | 85 °C 基準クリア、110 °C 超過 118 箇所、`sa_comp`/`dff_st` 3.99 V | **全エッジ `< 1.0 mA/µm`（110 °C EM 基準）＋ `sa_comp` プリアンプ ＋ 過電圧 `< 3.63 V`** | 高温・長期信頼性マージン確保 |
| **デジタル部** | 手動 SPI AGC、`cs_n` SDC 抜け | **`cs_n` SDC 追加 ＋ SPI 選択式オンチップ簡易自動 AGC（`AGC_EN`）** | 飛翔中レベル急変への高速追従（62.5 µs 周期）、全パス STA サインオフ |

---

## 2. システムリンクバジェットおよび周波数計画

外部アクティブアンテナ（LNA 20 dB, NF 1.5 dB）＋ SAW フィルタ（損失 2.0 dB）を前提とし、チップ単体性能を以下の通り配分します。

| 段 | ブロック | 利得 (TT) | 雑音指数 / 入力換算雑音 | 帯域 / 特徴 | 消費電流 (3.3 V) |
|---|---|---:|---|---|---:|
| 1 | `lna_nc_r5` | +13.5 dB | NF = 2.0 dB（PEX + M5 GSG） | 50 Ω SE 入力、差動出力、$S_{11} < -15\text{ dB}$ | 15.5 mA (`VDDA`) |
| 2 | `rf_gm` ＋ `pmix_iq` | (電流変換) | スイッチ 1/f 雑音ゼロ | 相補 $G_m = 15\text{ mS}$、25% 非重複 8 相サブハーモニック | 6.0 mA (`VDDA`) |
| 3 | `tia_if`（I + Q） | +15.9 dB（段 2+3 合計） | $e_{n,in} \le 4.5\text{ nV}/\sqrt{\text{Hz}}$ | $R_f = 1.0\text{ k}\Omega \parallel C_f = 8.0\text{ pF}$（$f_p = 19.9\text{ MHz}$） | 4.8 mA (`VDDA`) |
| 4 | `cbpf_iq`（4 次複素 BPF） | 0.0 dB | $e_{n,in} \approx 18\text{ nV}/\sqrt{\text{Hz}}$ | $f_0 = +4.092\text{ MHz}$, BW $1.59\text{–}6.59\text{ MHz}$, **IRR 30–35 dB** | 3.6 mA (`VDDA`) |
| 5 | `vga_r5`（3 可変 + 1 固定 + DCOC） | +24 〜 +58 dB（64 ステップ） | $e_{n,in} \approx 12\text{ nV}/\sqrt{\text{Hz}}$ | 全 MOS 抵抗レス、DCOC $f_{hp} \approx 200\text{ kHz}$ | 6.4 mA (`VDDA`) |
| 6 | `adc2b_r5`（I + Q） | — | $3\sigma$ オフセット < 12 mV | プリアンプ付 StrongARM、閾値 $\pm 155\text{ mV}$（$1\sigma$ 最適） | 1.3 mA (`VDDA`) |
| 7 | `vco_maneatis4` + `vco_replica` + `lo_buf8` | — | $L(1\text{ MHz}) \le -109\text{ dBc/Hz}$ | $f_{VCO} = 785.664\text{ MHz}$、pushing < 5 MHz/V | 7.5 mA (`VDDV`) |
| 8 | `pll_core_r5` + `refbuf_r5` + `vmon_buf_r5` | — | 基準スプリアス < −55 dBc | $f_{BW} \approx 1.1\text{ MHz}$, PM $\approx 58^\circ$, 積分 PN < 1.1° rms | 2.0 mA (`VDDA`/`VDDV`) |
| 9 | `gm_master_r5` + `bgr_bias` + `afc_dac_r5` | — | 温度ドリフト < ±3 % | SC 自動調整 + 8 系統電流分配 + 単調 8-bit R-2R | 1.5 mA (`VDDA`) |
| **合計** | **アナログマクロ全体** | **最大 +87.4 dB** | **チップ NF ≈ 3.4 dB / システム NF ≈ 1.55 dB** | **公称 AGC 動作点: +53〜+57 dB 総合利得** | **約 48.6 mA (160 mW)** |

- **I/Q 極性の統一**: rev.4b ではアナログ出力が $-4.092\text{ MHz}$ で `chip_core.sv` にて `~q_sign` 反転していましたが、rev.5 では `pmix_iq` の Q 出力結線で極性を揃え、**`tia_if` 出力時点で $I + jQ$ の所望波が $+4.092\text{ MHz}$**（イメージ波が $-4.092\text{ MHz}$）となるよう統一します。これにより複素 BPF が $+4.092\text{ MHz}$ をそのまま通過させ、デジタル側での `Q_SIGN` 反転も不要となります。

---

## 3. 各アナログ・RF ブロックの詳細回路設計とサイジング

すべての MOS は GF180MCU 3.3 V デバイス（`nfet_03v3`, `pfet_03v3`, $L_{\min} = 0.28\ \mu\text{m}$）、抵抗は `ppolyf_u_1k`（$1\text{ k}\Omega/\square$）、容量は `cap_mim_2f0_m4m5_noshield`（$2.0\text{ fF}/\mu\text{m}^2$ + フリンジ $0.238\text{ fF}/\mu\text{m}$）、PNP は `pnp_05p00x05p00` を使用します。

### 3.1 雑音キャンセル LNA ＋ 相補 RF トランスコンダクタ (`lna_nc_r5`, `rf_gm`)

#### (1) `lna_nc_r5`（CG-CS バラン LNA、`DNW_LNA` 収容）
rev.4b の実績ある雑音キャンセル比（$g_{m2} R_2 = R_1 / R_S$）を維持しつつ、**電流分配バイアス化**と **DNWELL 収容**を行います。
- **入力整合・主増幅**: `M1`（CG, `nfet_03v3` `W=120u, L=0.28u, nf=24`, $I_{D1}=3.1\text{ mA}$）、`RS`（$300\ \Omega$, `W=10u, L=3u`）、`R1`（$200\ \Omega$, `W=10u, L=2u`）。
- **雑音キャンセル CS 段**: `M2`（`nfet_03v3` `W=320u, L=0.28u, nf=64`, $I_{D2}=12.4\text{ mA}$）、`R2`（$72\ \Omega$, `W=30u, L=2.17u`, 64 コンタクト）、`CC2`（4.0 pF, M4 ボトムを `RFIN` 側）、`RB2`（10 kΩ）。
- **局所電流ミラーバイアス**: `bgr_bias` からの `IREF_LNA = 50 µA` を局所ダイオード `MP_LOC`（`32u/2u, nf=4`）で受け、レプリカ `M1R` (`12u/0.28u`, $300\ \mu\text{A}$) / `M2R` (`8u/0.28u`, $250\ \mu\text{A}$) へ給電。
- **DNWELL 効果**: `M1` のバルク（孤立 P-well）を `VSSA_RF`（ソース側近傍）に固定することで基板ノイズのバックゲート変調（$g_{mb1}$ 経路）を遮断。

#### (2) `rf_gm`（相補 Class-AB RF トランスコンダクタ、`DNW_LNA` 収容）
rev.4b の 4 段縦積みギルバート $G_m$ 段（$V_{ds} = 60\text{–}80\text{ mV}$ 三極管脱落）を廃止し、**電源 3.3 V で 2 段のみの相補インバータ型（電流再利用）差動 $G_m$ セル**でパッシブミキサを電流駆動します。
- **回路構成**:
  - LNA 差動出力 `lna_p / lna_n` を `CC_GM`（各 4.0 pF, M4 ボトムを LNA 側）で AC 結合し、PMOS ゲート・NMOS ゲートへそれぞれ DC バイアス抵抗 `RB_GM`（20 kΩ）で独立給電。
  - 各片側（P/N 対称）：
    - `MN_GM`: `nfet_03v3`, $W = 48\ \mu\text{m}, L = 0.35\ \mu\text{m}, nf = 12$（$I_D = 3.0\text{ mA}$, $g_{mn} \approx 16\text{ mS}$, $V_{ov} \approx 0.30\text{ V}$）
    - `MP_GM`: `pfet_03v3`, $W = 128\ \mu\text{m}, L = 0.35\ \mu\text{m}, nf = 32$（$I_D = 3.0\text{ mA}$, $g_{mp} \approx 11\text{ mS}$, $V_{ov} \approx 0.38\text{ V}$）
    - 合計実効相互コンダクタンス: $g_{m,\text{eff}} = (g_{mn} + g_{mp})/2$?（差動入力 $v_{in}/2$ に対し片側電流 $(g_{mn}+g_{mp}) v_{in}/2$、差動電流 $i_{RF,\text{diff}} = (g_{mn}+g_{mp}) v_{in}$ → **$g_{m,\text{eff}} = 27\text{ mS}$**、電流 $I_D = 2.0\text{ mA}$/枝に絞れば **$g_{m,\text{eff}} \approx 18\text{ mS}$**、合計 4 mA で省電力かつ高線形！）
    - **動作点余裕**: 出力同相電圧 $V_{CM,\text{gm}} = 1.65\text{ V}$ を高抵抗抵抗分割（$20\text{ k}\Omega$）＋ CMFB アンプで `MP_GM` バイアスへ帰還制御。NMOS・PMOS とも **$V_{ds} = 1.65\text{ V} \gg V_{dsat} \approx 0.35\text{ V}$（マージン > 1.2 V）** を全コーナー（TT/SS/FF/SF/FS）で保証。
    - **出力抵抗**: $L = 0.35\ \mu\text{m}$ 採用により $R_{out,\text{gm}} = r_{on} \parallel r_{op} \approx 1.4\text{ k}\Omega \gg R_{SW} + Z_{in,TIA} (\approx 120\ \Omega)$、電流伝達効率 $> 92\%$。
    - **歪みキャンセル効果**: NMOS と PMOS の 2 次歪みが相補的に相殺され、高 $V_{ov}$ 動作と相まって $IIP_3 > +8\text{ dBm}$（`rf_gm` 単体）を達成。

---

### 3.2 25% デューティ非重複サブハーモニック・パッシブミキサ ＋ 仮想接地 TIA (`pmix_iq`, `tia_if`)

#### (1) `pmix_iq`（DC 電流ゼロ・25% 非重複 4 相サブハーモニック・パッシブミキサ、`DNW_MIX` 収容）
GF180MCU `0.28 µm` の SS 85 °C コーナーでは $159\text{ ps}$（1.571 GHz の 25% パルス幅）を多段 CMOS 論理ゲートで生成・伝搬させるとパルス消滅リスクがあります。そこで、**785.664 MHz（パルス幅 $636\text{ ps}$、50% デューティ）の 8 相 LO（45° 刻み $\phi_0 \dots \phi_7$）で 2 直列パッシブ NMOS スイッチを直接駆動**し、チャネルの論理積によって **1571.328 MHz の厳密な 25% 非重複 4 相スイッチング**をゼロ DC 電流で実現します。

- **スイッチング論理と位相割当**（$\phi_k = 1$ on $[45k^\circ,\, 45k^\circ+180^\circ)$ at $785.664\text{ MHz}$）：
  | 出力相（$f_{LO}=1571.328\text{ MHz}$） | 2 直列スイッチ対（2 並列） | 導通区間（$f_{VCO}$ 位相） | $f_{LO}$ 位相 / デューティ |
  |---|---|---|---|
  | `S_I+` | $(\phi_0 \land \phi_5) \lor (\phi_4 \land \phi_1)$ | $[0^\circ,45^\circ) \cup [180^\circ,225^\circ)$ | $0^\circ$ / **25 %** |
  | `S_Q+` | $(\phi_1 \land \phi_6) \lor (\phi_5 \land \phi_2)$ | $[45^\circ,90^\circ) \cup [225^\circ,270^\circ)$ | $90^\circ$ / **25 %** |
  | `S_I-` | $(\phi_2 \land \phi_7) \lor (\phi_6 \land \phi_3)$ | $[90^\circ,135^\circ) \cup [270^\circ,315^\circ)$ | $180^\circ$ / **25 %** |
  | `S_Q-` | $(\phi_3 \land \phi_0) \lor (\phi_7 \land \phi_4)$ | $[135^\circ,180^\circ) \cup [315^\circ,360^\circ)$ | $270^\circ$ / **25 %** |
- **ダブルバランス接続**:
  - `rf_gm` 出力（`AC` 結合容量 `CC_MIX = 4.0 pF` 経由の `rfp_m`, `rfn_m`）に対し：
    - `rfp_m` → (`S_I+`→`I+`, `S_Q+`→`Q+`, `S_I-`→`I-`, `S_Q-`→`Q-`)
    - `rfn_m` → (`S_I+`→`I-`, `S_Q+`→`Q-`, `S_I-`→`I+`, `S_Q-`→`Q+`)
  - 常に I または Q のどちらか 1 相のみが排他導通するため、**I 側 TIA と Q 側 TIA の間が完全に絶縁され、変換利得が 50% 駆動比 +3.0 dB 向上**（$i_{IF,\text{diff}} = \frac{\sqrt{2}}{\pi} i_{RF,\text{diff}} \approx 0.450\, i_{RF,\text{diff}}$、`『RF集積回路の設計法』` 式 3-41〜3-53）。
- **トランジスタサイジングと電圧ストレス**:
  - 各パッシブ NMOS スイッチ: `nfet_03v3`, **$W = 12\ \mu\text{m}, L = 0.28\ \mu\text{m}, nf = 4$**（共有拡散レイアウトにより `rfp_m`/`rfn_m` の総寄生容量 $\le 110\text{ fF}$）。
  - ソース/ドレイン DC 電位 = TIA 仮想接地 $V_{CM,\text{TIA}} = 1.15\text{ V}$、LO 駆動振幅 `0 .. 3.0 V`（または `0 .. VDDV`）。
  - オン時 $V_{GS} \approx 2.15\text{ V}$（$R_{on} \approx 45\ \Omega$/個、2 直列 $R_{SW} \approx 90\ \Omega$）、オフ時 $V_{GS} = -1.15\text{ V}$（完全遮断）。全端子間電圧 $\le 2.2\text{ V} \ll 3.63\text{ V}$ 定格。
  - 全 8 相（$\phi_0 \dots \phi_7$）が駆動するスイッチ数は完全に同一（各相 4 素子：上側 2 + 下側 2）であり、VCO 負荷が構造的に完全対称。

#### (2) `tia_if`（完全差動仮想接地トランスインピーダンスアンプ、I/Q 各 1 基）
- **トポロジ**: 2 段完全差動オペアンプ（広幅 NMOS 差動入力段 + 折り返し/アクティブ負荷 + クラス AB/ソース接地出力段 + ミラー補償 $C_c = 1.2\text{ pF}$ + ゼロ点補償抵抗 $R_z = 400\ \Omega$ + 連続時間 CMFB で出力 $V_{CM} = 1.15\text{ V}$ 固定）。
- **帰還ネットワークと RF バイパス**:
  - 帰還抵抗 $R_f = \mathbf{1.0\text{ k}\Omega}$（`ppolyf_u_1k` $W=4\ \mu\text{m}, L=4\ \mu\text{m}$ 単位セグメントインターディジテーション＋両端ダミー）
  - 帰還容量 $C_f = \mathbf{8.0\text{ pF}}$（`5×5 µm` 単位 MIM アレイ、ボトムプレートを低インピーダンスな TIA 出力側へ接続）→ 1 次ローパス極 $f_{p,\text{TIA}} = \frac{1}{2\pi R_f C_f} = \mathbf{19.9\text{ MHz}}$。
  - 仮想接地入力端（`I+`/`I-`, `Q+`/`Q-`）に RF バイパス容量 $C_{bp} = 4.0\text{ pF}$ を差動（または対地）配置し、高周波 RF リーク・$2 f_{LO}$ 成分および帯域外ブロッカを短絡（N-path フィルタ効果）。
- **主要サイジング（片チャネル合計 2.4 mA）**:
  - 入力差動対 `M1, M2`: `nfet_03v3`, $W=160\ \mu\text{m}, L=0.50\ \mu\text{m}, nf=32$, $I_{\text{tail}} = 1.6\text{ mA}$（$g_{m1} \approx 11\text{ mS}$, $e_{n,in} \approx 3.8\text{ nV}/\sqrt{\text{Hz}}$）
  - 出力段 `M3, M4`: `pfet_03v3`, $W=96\ \mu\text{m}, L=0.35\ \mu\text{m}, nf=24$, $I_{\text{out}} = 0.4\text{ mA}$/側（負荷駆動余裕確保）
  - 開ループ DC 利得 $A_0 \ge 58\text{ dB}$, $GBW \ge 260\text{ MHz}$, PM $\ge 62^\circ$。
  - 4.092 MHz での入力仮想接地インピーダンス: $Z_{in,\text{TIA}} \approx \frac{R_f}{1 + |A(j\omega_{IF})|} \approx \frac{1000}{64} \approx \mathbf{15.6\ \Omega}$。
- **変換利得検証（`rf_gm` + `pmix_iq` + `tia_if`）**:
  $$G_{\text{mix+TIA}} = \frac{\sqrt{2}}{\pi} \cdot g_{m,\text{eff}} \cdot R_f \cdot \frac{R_{out,\text{gm}}}{R_{out,\text{gm}} + R_{SW} + Z_{in,\text{TIA}}} = 0.450 \times 18\text{ mS} \times 1.0\text{ k}\Omega \times 0.93 = 7.53\ (+\mathbf{17.5\text{ dB}})$$
  LNA（+13.5 dB）込みで RF ポート → TIA 出力の総合変換利得は **+31.0 dB**（$g_{m,\text{eff}}$ のバイアス電流で +28〜+31 dB に精密設定可能）。

---

### 3.3 複素ポリフェーズ $G_m$-C BPF (`cbpf_iq`) ＋ 寄生非感応 SC 自動調整 (`gm_master_r5`)

#### (1) 実数 4 次 Butterworth 原型からの複素シフト設計（$s \to s - j\omega_0$）
- 中心周波数: $f_0 = +4.092\text{ MHz}$（$\omega_0 = 25.71\text{ Mrad/s}$）
- 両側 $-3\text{ dB}$ 帯域幅: $2 f_c = 5.0\text{ MHz}$（$f_c = 2.50\text{ MHz}$ → 通過帯域 **$1.592\text{–}6.592\text{ MHz}$**）
- イメージ周波数（$-4.092\text{ MHz}$）および折り返し周波数（$+12.276\text{ MHz}$）での理論阻止量: **41.2 dB**（実装上 I/Q 整合 $\Delta A \le 0.2\text{ dB}, \Delta\phi \le 1.0^\circ$ により **IRR = 30–35 dB**）。
- **複素積分器ノード方程式**（『アナログRF_CMOS集積回路設計ー応用編ー』式 1.70–1.71, 14.3 節）：
  $$C_k \frac{dV_{I,k}}{dt} = i_{I,k} - G_{m,\text{shift},k} V_{Q,k}, \qquad C_k \frac{dV_{Q,k}}{dt} = i_{Q,k} + G_{m,\text{shift},k} V_{I,k}, \qquad \omega_0 = \frac{G_{m,\text{shift},k}}{C_k}$$
- **単位セル定数設計**（すべての容量を **`5 × 5 µm` 単位 MIM セル $C_u \approx 54.8\text{ fF}$（フリンジ込）** の整数個、すべての $G_m$ を **単位セル $G_{m0} \approx 53.8\ \mu\text{S}$（または $1/4$ サブユニット $G_{mu} = 13.45\ \mu\text{S}$）** の整数倍で構成）：

  | ブロック / ノード | 差動容量（逆並列単位 MIM 個数） | 単相換算容量 | 積分/ダンピング $G_m$ | 複素シフト交差 $G_{m,\text{shift}}$ | 実現値 |
  |---|---|---|---|---|---|
  | `gm_master_r5` $C_{\mathrm{ref}}$ | 15 単位（トリム 12 / 15 / 18 単位） | $15\,C_u$ | レプリカ $G_{m0}$ ($4 f_{REF} C_{\mathrm{ref}}$) | — | $G_{m0} = 4 f_{REF}\cdot 15 C_u$ |
  | 複素 Biquad 1 — ノード 1a | $18\,C_u$（9 + 9 逆並列） | $36\,C_u$ | $1.00\,G_{m0}$ | $1.00\,G_{m0}$（理論 $0.943$ → 調整可: $15/16$ 単位） | $Q_1 = 0.557$, $f_{c1} = 2.42\text{ MHz}$ |
  | 複素 Biquad 1 — ノード 1b | $58\,C_u$（29 + 29 逆並列） | $116\,C_u$ | $1.00\,G_{m0}$ | $3.00\,G_{m0}$（理論 $3.038$） | $f_{0,1} = +4.09\text{ MHz}$ |
  | 複素 Biquad 2 — ノード 2a | $24\,C_u$（12 + 12 逆並列） | $48\,C_u$ | $1.00\,G_{m0}$ | $1.25\,G_{m0}$（$5 \times G_{mu}$） | $Q_2 = 1.291$, $f_{c2} = 2.52\text{ MHz}$ |
  | 複素 Biquad 2 — ノード 2b | $40\,C_u$（20 + 20 逆並列） | $80\,C_u$ | $1.00\,G_{m0}$ | $2.00\,G_{m0}$（$8 \times G_{mu}$） | $f_{0,2} = +4.09\text{ MHz}$ |

  ※ $G_{m0} / C_k$ 比は容量の絶対精度およびフリンジ係数が分子・分母で**完全に相殺**され、水晶周波数 $f_{REF} = 16.368\text{ MHz}$ と単位セル個数比のみで決定されます。

#### (2) 高線形・発振耐性 `gm_unit_r5`（線形 MOS ソース縮退 ＋ 独立 CMFB）
- **高線形化（抵抗レス維持）**: 入力差動対 `M1, M2`（`nfet_03v3`, $W=8\ \mu\text{m}, L=1.0\ \mu\text{m}, nf=2$）のソースを 2 分割テール電流源（各 $I_t/2$、制御ゲート `VTN`）へ接続し、両ソース間に**線形領域動作の縮退 NMOS 対 `MD1, MD2`**（ゲートを `INP`/`INN` でクロス駆動、$W=2\ \mu\text{m}, L=2.0\ \mu\text{m}$、`『RF集積回路の設計法』` 図 6-15 構成）を挿入。FF コーナーでも線形入力範囲 $> \pm 500\text{ mV}_{\text{diff}}$（IM3 < −55 dBc @ 200 mVpp）を確保。
- **安全な独立 CMFB（負性抵抗リスクの根絶）**: rev.4b の Nauta クロス負荷を廃止し、出力負荷を純粋な PMOS 電流源 `MP1, MP2`（`16u/2u, nf=4`）とし、**2 対の差動検出ペアによる独立連続時間 CMFB**（`『アナログRF_CMOS集積回路設計ー応用編ー』` 図 14.17、低 $W/L$ `2u/2u` で高線形検出、出力に補償容量 150 fF）で `MP1, MP2` ゲートを制御。差動コンダクタンスは常に正の $g_{ds,n} + g_{ds,p} > 0$ となり、モンテカルロミスマッチによる負性抵抗発振が原理的に発生しません。

#### (3) 寄生容量非感応 SC マスター自動調整 (`gm_master_r5`)
- **4 スイッチ寄生非感応差動 SC 抵抗**:
  - `C_ref`（15 単位 MIM、トリム `BWW`/`BWN` で $\pm 3$ 単位切替）の**両端（トップ／ボトム）をそれぞれ CMOS トランスミッションゲート 2 対で切替**：
    - $\phi_1$ 時: `C_ref` を `sp`–`sn` 間に接続して $Q = C_{\mathrm{ref}}(V_{sp} - V_{sn})$ を充電
    - $\phi_2$ 時: `C_ref` の両端を `vcm` に放電（対地寄生容量 $C_{p,\text{top}}, C_{p,\text{bot}}$ は常に低インピーダンス源または `vcm` に短絡されるため、等価コンダクタンス $G_{\text{eq}} = f_{REF} C_{\mathrm{ref}}$ に寄生容量が一切乗らない！）
  - 各 TG スイッチの直後に **1/2 サイズ（ソース・ドレイン短絡）ダミー MOS スイッチ**を逆相クロック駆動で配置し、チャージインジェクションとクロックフィードスルーを相殺（`『RF集積回路の設計法』` 図 6-36）。
  - 制御電圧 `VTN` 出力に 2 段 RC-LPF（または 30 pF 積分容量 `CINT`）を設け、16.368 MHz スイッチングリップルを `< 0.2 mVpp` に抑制。

#### (4) 抵抗レス VGA ＋ アクティブ DCOC (`vga_r5`)
- TIA が +16 dB を担うため、VGA 段数を rev.4b の 5 段から **4 段（可変 3 段 + 固定 1 段、合計 24–58 dB）** に削減（電力・面積を 20 % 削減）。
- 各段は rev.4b の実績ある全 MOS 抵抗レス並列 PMOS 負荷切替（DC 動作点・消費電流が全コード一定）を継承しつつ、**段間 5 pF MIM 容量 8 個を廃止し、VGA4 出力 → VGA1 入力へ低周波 $G_m$-C 積分帰還（$f_{hp} \approx 200\text{ kHz}$）のアクティブ DCOC ループ**を導入。面積を約 $40,000\ \mu\text{m}^2$ 節約し、ADC 入力 DC オフセットを `< 5 mV` に抑圧します。

---

### 3.4 Maneatis 対称負荷 4 段差動リング VCO ＋ レプリカバイアス (`vco_maneatis4`)

`DNW_VCO`（独立 `VDDV` ドメイン）内に収容し、**$f_{VCO} = 785.664\text{ MHz}$**（8 相 45° 刻み）で発振させます。

- **遅延セル (`maneatis_cell`, 4 段リング・第 4 段クロス接続)**:
  - **NMOS 差動入力対** `MN1, MN2`: `nfet_03v3`, $W = 24\ \mu\text{m}, L = 0.28\ \mu\text{m}, nf = 6$（コモンセントロイド）。
  - **対称 PMOS 負荷（左右各枝）**: ダイオード接続 `MP_D` $\parallel$ バイアス制御 `MP_B`、同一サイズ `pfet_03v3`, $W = 16\ \mu\text{m}, L = 0.28\ \mu\text{m}, nf = 4$（ソース・バルク = `VDDV`）。
  - **テール電流源** `MTAIL`: `nfet_03v3`, $W = 64\ \mu\text{m}, L = 0.56\ \mu\text{m}, nf = 16$（バイアスゲート `vbn_vco`）。
  - **2-bit 粗調バンド切替 (`B0`, `B1`)**: `MTAIL` に並列のバイナリ電流枝（`+30%`, `+60%`）＋対称負荷 PMOS 並列枝（同じ比でスケーリングして振幅 $V_{swing} = 0.90\text{ V}$ を全バンドで一定維持）をスイッチ切替。
  - **発振条件検証（TT 785.664 MHz）**: $I_{SS} = 1.2\text{ mA}$/段（4 段計 4.8 mA）、$V_{swing} = 0.90\text{ V}$（`2.40–3.30 V`）、$R_{\text{load}} \approx 750\ \Omega$、総容量 $C_L \approx 270\text{ fF}$ にて $f_{osc} = \frac{1}{2\pi R_{\text{load}} C_L} \approx 786\text{ MHz}$。小信号利得 $A_0 = g_{m,n} R_{\text{load}} \approx 3.4 \gg \sqrt{2} = 1.414$（SS 85 °C でも $> 2.3$ で確実に自励起動。rev.4b の同相ラッチ・起動キック回路が完全不要）。
- **レプリカバイアス回路 (`vco_replica`)**:
  - 遅延セルのハーフ・レプリカ（`MP_D` $\parallel$ `MP_B` + オン状態 `MN_rep` + `MTAIL_rep`）の出力 `v_rep` を、`VDDV` 基準の制御電圧 `vbp`（`VCTRL`）と一致させるよう、高利得 PMOS 入力差動アンプ（補償容量 2 pF, PM $> 65^\circ$）が `vbn_vco` を負帰還制御。
  - **動的電源ノイズ除去**: ループフィルタ容量（`C1`, `C2`）を `VDDV` 基準で接続する（または `VDDV` トラッキングバイアス）ことで、`VDDV` に高周波リップル $\Delta V$ が乗っても `MP_B` の $V_{SG}$ と出力振幅が連動追従し、**Supply Pushing `< 5 MHz/V`**（rev.4b 比約 10 倍低減）を実現（Baker 19 章、Razavi 14 章）。
- **8 相 LO バッファ (`lo_buf8`)**:
  - 4 基の同一構造・自己バイアス差動-CMOS 変換バッファで、Maneatis の `2.40–3.30 V` 小振幅差動波を急峻な 50% デューティ `0..VDDV` 8 相クロック（$\phi_0 \dots \phi_7$）へ変換。全 8 相の負荷容量を完全同一化し、1 相のみ専用小バッファで `div48_r5` へ分岐。

---

### 3.5 PLL コア (`pll_core_r5`)・差動 `refbuf_r5`・BGR 電流分配 (`bgr_bias`)

#### (1) 差動リミッティング型基準バッファ (`refbuf_r5`, `VDDV` / `DNW_VCO`)
- `REFIN` パッド（`VDDV/VSSA` ESD 帰属へ移設）を 2.0 pF MIM（M4 ボトムを `REFIN` 側）で差動リミッティングアンプの一方入力へ AC 結合し、他方入力を 10 pF 容量で局所 `VCM_REF` へ AC 接地。
- 自己バイアス差動入力対（`MN: 16u/0.5u`, `MP: 32u/0.5u`, テール `200 µA`）→ 対称 CMOS スライサ（デューティ 50% ± 0.5%）。PSRR $> 35\text{ dB}$ により電源リップルのエッジジッタ変換（PLL ×96 増幅）を大幅抑圧。

#### (2) 広スイングカスコード電流ステアリング CP ＋ Rail-to-Rail バッファ (`cp_r5`, `vmon_buf_r5`)
- **電流源**: `bgr_bias` からの `IREF_CP = 50 µA` を局所受けし、**広スイングカスコード電流源**（`MPC/MPCC`: `64u/1.5u`, `MNC/MNCC`: `32u/1.5u`, $V_{ov} \approx 0.22\text{ V}$、バイアス素子 $(W/L)_{MWS} = \frac{1}{5}(W/L)$、Baker 20.2.2 節）で $I_{CP} = 100\ \mu\text{A}$（`ICP2=1` で $200\ \mu\text{A}$）を生成。コンプライアンス **`0.45 V .. VDD - 0.50 V`** 全域で UP/DOWN 電流ミスマッチ **< 0.5 %**。
- **スイッチ＋ダミーキャンセル**: ステアリングスイッチ `MPS/MPD` (`6u/0.28u`), `MNS/MND` (`2u/0.28u`) の出力端に **1/2 サイズダミー MOS**（逆相駆動）を付加してチャージインジェクションを相殺。
- **Rail-to-Rail 相補入力ユニティゲインバッファ**（`vd` バッファおよび `vmon_buf_r5` 共通セル）:
  - 並列 NMOS 差動対（`12u/1u`）＋ PMOS 差動対（`32u/1u`）をフォールデッドカスコード段へ合成（定 $g_m$ 制御付、Razavi 9.7 節 / Baker 24.2 節）。全コーナーで **`0.25 V .. VDD - 0.25 V`** まで `< 2 mV` 誤差で追従し、rev.4b の 1.4 V 低圧崩壊を完全解消。

#### (3) 寄生縦型 PNP バンドギャップ基準電流源 ＋ 8 系統電流分配 (`bgr_bias`)
- **コア回路**（Razavi 11 章、『LSI設計者のためのCMOSアナログ回路入門』7 章）:
  - GF180MCU PDK ネイティブ縦型 PNP **`pnp_05p00x05p00`** を **$1 : 8$ 比**（中央 $Q_1$ × 1、外周 $Q_2$ × 8 の 3×3 コモンセントロイド配置）で使用。
  - オペアンプ帰還（PMOS 入力 2 段・チョッパ不要の低オフセット大面積差動対 `40u/2u`）により $V_{E1} = V_{E2}$ を強制。
  - $\Delta V_{BE} = V_T \ln(8) = 53.9\text{ mV}$ を $R_1 = 2.16\text{ k}\Omega$ に印加 → $I_{PTAT} = 25.0\ \mu\text{A}$。
  - $V_{BE1} \approx 0.72\text{ V}$ を $R_2 = 28.8\text{ k}\Omega$（$R_1$ と同一単位 `ppolyf_u_1k` セグメントで構成、$R_2/R_1 = 13.33$）に印加 → $I_{CTAT} = 25.0\ \mu\text{A}$。
  - $I_{REF} = I_{PTAT} + I_{CTAT} = \mathbf{50.0\ \mu\text{A}}$（−20〜+85 °C 変動 `< ±2.5 %`）。
  - 自動遮断型スタートアップ回路を内蔵。
- **8 系統カスコード電流分配網**:
  - 広スイングカスコード PMOS バンク（$L = 2.0\ \mu\text{m}$）から 8 本の独立した $50\ \mu\text{A}$ 電流配線（`iref_lna`, `iref_gm`, `iref_tia`, `iref_cbpf`, `iref_vga`, `iref_vco`, `iref_cp`, `iref_aux`）を各ブロックへ配線。
  - 各ブロックの至近距離に局所ダイオード接続 NMOS/PMOS を配置するため、**40 mV の電源/GND IR ドロップが存在しても電流誤差 < 0.3 %**（Razavi 18.2.3 節）。

#### (4) 静的分周器 (`div48_r5`), ADC (`adc2b_r5`), AFC DAC (`afc_dac_r5`), デジタルコア (`chip_core_r5`)
- **`div48_r5`**: 静的 TG DFF (`dff_st`) を継承し、内部スレーブノード `sl` を駆動する局所クロックインバータ `XCK1/XCK2` の駆動力を適切化（$L=0.35\ \mu\text{m}$）して FF 3.63 V 時の `|Vgd|` 容量突き上げ（旧 3.942 V）を **`< 3.55 V`** に抑制。
- **`adc2b_r5`**: 3 個の StrongARM 比較器の前段に**低利得差動プリアンプ**（$A_v \approx 3\times$, $I_{\text{tail}} = 60\ \mu\text{A}$, 抵抗負荷）を挿入し、入力・閾値ラダーへのキックバックを 20 dB 以上遮断すると同時に $3\sigma$ オフセットを 1/3 低減。NOR SR ラッチ内部ノード `n1` に弱クランプを付加し 3.993 V 突き上げを解消。
- **`afc_dac_r5`**: すべて同一の単位抵抗 `1R`（`W=2u, L=20u`）で構成（`2R` = `1R`×2 直列）し、両端ダミー付。上位 4 bit のドライバ幅を重み付け（`b7: 4×, b6: 2×, b5..0: 1×`）して FF コーナー DNL を `< 0.25 LSB` に改善。
- **`chip_core_r5`（RTL & SDC）**:
  - `chip_top.sdc` に **`create_clock -name cs_n_clk -period 200 [get_pins inputs[1].pad/Y]`**（および非同期グループ設定）を追加し、`sr → ctl` 転送を 9 コーナー完全 STA 検証。
  - 予約ビット `reg[19]` を **`AGC_EN`**（既定 0 = 従来互換手動 SPI）、`reg[21:20]` を AGC 時定数選択に割当。`AGC_EN = 1` 時は 1024 サンプル窓（62.5 µs）で `(I_MAG | Q_MAG)` の 1 カウントを監視し、`[256, 384]`（25–37.5%）外なら 6-bit ゲインを 1 ステップ自動追従（移動体受信時の急激な姿勢・マルチパス減衰に対応）。

---

## 4. 物理レイアウト・DNWELL・ESD・フロアプラン詳細設計（`slot 0p5x0p5`）

### 4.1 GF180MCU `DNWELL`（トリプルウェル）設計ルールと 4 島構成

`gf180mcuD.tech` から抽出した実ルールに基づき、以下の設計基準を `scripts/layout/devices.py` の新オプション `dnwell=True` へ実装します。

| GF180MCU ルール | 内容 | 最小値（`gf180mcuD.tech`） | rev.5 採用値（マージン込） |
|---|---|---:|---:|
| `DN.1` | `DNWELL` (GDS `12/0`) 最小幅 | 1.70 µm | $\ge 6.0\ \mu\text{m}$ |
| `DN.2a` | `DNWELL` 同士の間隔 | 2.50 µm | $\ge 4.0\ \mu\text{m}$ |
| `LPW.1` / `LPW.2b` | `DNWELL` 内 `LVPWELL` (`204/0`) 最小幅 / 間隔 | 0.60 / 0.86 µm | $\ge 2.0 / 1.5\ \mu\text{m}$ |
| `LPW.3` | `DNWELL` による `LVPWELL` 囲み量 | **2.50 µm** | **3.00 µm** |
| `NW.3` | `DNWELL` から無関係な `NWELL` までの間隔 | **3.10 µm** | **3.50 µm** |
| `LPW.11` | `DNWELL` から外部 `PWELL` までの間隔 | 1.50 µm | 2.00 µm |
| `DF.5` / `nsd-DNW` | `LVPWELL` 内 P+ タップ囲み / `DNWELL` 内 N+ タップ囲み | 0.12 / 0.62 µm | 0.25 / 0.80 µm |

```text
[DNWELL 断面構造（NMOS 1 島）]
  p+ tap (VSSA_sub) |  n+ ring (VDDA/VDDV) |  p+ ring (VSSA_iso)  |  NMOS (nfet_03v3)  |  p+ ring  |  n+ ring  | p+ tap
  ==================+======================+======================+====================+===========+===========+=======
     P-Substrate    |    NWELL collar      |     Isolated LVPWELL (204/0)              | NWELL col |  P-Sub
                    +----------------------+-------------------------------------------+-----------+
                    |                      DNWELL buried n-layer (12/0)                            |
                    +------------------------------------------------------------------------------+
                                           Bulk P-Substrate (VSS / VSSA)
```

- **4 系統独立 `DNWELL` 島**:
  1. **`DNW_LNA`**: `lna_nc_r5` + `rf_gm`（外周 N-ring → `VDDA`、内部孤立 P-well → `VSSA`）
  2. **`DNW_MIX`**: `pmix_iq` + `tia_if` 入力段（外周 N-ring → `VDDA`、内部孤立 P-well → `VSSA`）
  3. **`DNW_VCO`**: `vco_maneatis4` + `vco_replica` + `refbuf_r5`（外周 N-ring → **`VDDV`**、内部孤立 P-well → `VSSA`）
  4. **`DNW_IF`**: `cbpf_iq` + `gm_master_r5` + `bgr_bias`（外周 N-ring → `VDDA`、内部孤立 P-well → `VSSA`）
- **雑音源の包囲と境界ガードバンド**:
  - `adc2b_r5`（StrongARM 比較器）および `div48_r5`（785→16 MHz 分周器）の全セルに二重ガードリング（`RING2_CELLS`）を適用。
  - `gnss_afe_analog_r5` 南端（デジタルコア `chip_core_r5` に面する全幅 `1020 µm`）に幅 8 µm の**連続二重ガードバンド**（内側 `p+` → `VSSA`、外側 `NWELL/n+` → `VDDA`）を設置。

### 4.2 ドメイン間 ESD 保護と北辺 11 パッドのクリーン再編成（56 パッド互換）

`slot 0p5x0p5` の Wafer.Space 固定 56 パッド座標（北 11 / 南 11 / 東 17 / 西 17）を 0.1 µm 精度で維持したまま、**北辺の `REFIN`/`AFCOUT`/`VCTRL` からデジタル `DVDD/DVSS` ESD 帰属を排除**します。

- **北辺 11 パッド配置案（西 → 東、`brk_w`/`brk_e` でデジタルリングと完全分離）**:
  - `[brk_w: fill10_noPWR + B2B_ESD]` | **`REFIN` (`VDDV`)** | **`VCTRL` (`VDDV`)** | **`VDDV`** | `[fill10_noVDD]` | **`AFCOUT` (`VDDA`)** | **`VSSA`** | **`VDDA`** | **`VSSA`** | **`RFIN` (`VDDA`, GSG)** | **`VSSA`** | `VSSA_ESD`（または西辺既存 `dvss`/`dvdd` を活用し、旧北辺のデジタル `DVSS`/`DVDD` 2 本は東辺/西辺の空き `nc` 位置へ移設、あるいは北辺西端 2 本に `DVSS`/`DVDD` を残して `brk_w` をその東側に置く 9 パッドアナログブロック構成：`DVSS`, `DVDD`, `brk_w`, `REFIN(VDDV)`, `VCTRL(VDDV)`, `VDDV`, `brk_vdd`, `AFCOUT(VDDA)`, `VSSA`, `VDDA`, `VSSA`, `RFIN`, `VSSA` — 計 11 パッドに収めるため `VSSA` 2 本＋`VDDA` 1 本＋`RF` 1 本の G-S-G を維持：`[DVSS, DVDD, brk_w, REFIN(VDDV), VCTRL(VDDV), VDDV, brk_vdd, AFCOUT(VDDA), VDDA, VSSA, RFIN, VSSA, brk_e]` = 11 パッド！）。
  - ※ 上記 11 パッド構成なら、**デジタル電源パッド数を一切減らさずに `REFIN`・`VCTRL` を `VDDV/VSSA`、`AFCOUT` を `VDDA/VSSA` へ完全帰属**でき、かつ `RFIN` は両側 `VSSA` の G-S-G を維持できます！
- **逆並列 ESD ダイオード (`fill20_esd_b2b`)**:
  - `brk_w` および `brk_e` の直下に、GF180MCU ネイティブ `diode_nd2ps_03v3` / `diode_pd2nw_03v3` を用いた **逆並列 ESD クランプ（各極性 2 直列または 1 段大型ダイオード、総幅 80 µm、金属配線幅 $\ge 6\ \mu\text{m}$）** を `VSSA`–`VSS` 間に配置。通常時の `< 100 mV` グラウンドノイズは完全遮断しつつ、HBM/CDM サージ時は 1 V 前後で安全に放電。
- **ドメイン跨ぎ全 22 信号の CDM 保護**:
  - すべての `VDD/VSS` ↔ `VDDA/VDDV/VSSA` 信号の受信側入口に **直列 `ppolyf_u_1k` 抵抗（500 Ω〜1 kΩ）＋ 受信ドメイン電源/GND への二次クランプダイオード**を統一挿入（`IG1A..3B`, `AFC0..7`, `ICP2`, `BWK`, `BWN`, `B0`, `B1`, `I_SIGN`, `I_MAG`, `Q_SIGN`, `Q_MAG`, `CLKOUT` の全 22 本）。

### 4.3 精密レイアウト・配線・110 °C EM 仕様

1. **単位セル MIM アレイ統一**: `lib.py` の `MERGE` テーブルから `cbpf_iq`, `gm_master_r5`, `tia_if` (`Cf`), `loop_filter_r5` を除外し、すべて **`5 × 5 µm` 単位セルアレイ＋外周 1 列ダミー MIM** で生成（面積比・フリンジ比完全一致）。
2. **LOD / STI 応力対策（ダミーアクティブフィンガ）**: `devices.py` の `mos_rows()` を拡張し、`dummy_active=True` 指定セル（`lna_nc_r5`, `rf_gm`, `tia_if`, `gm_unit_r5`, `vco_maneatis4`, `cp_r5`, `bgr_bias`）の拡散層両端に**実拡散層付きのダミーフィンガ 1 本ずつ**（ゲート＝ソース＝バルク接続）を追加。さらに `res_array()` のポリダミー適用条件から `W <= 4000` 制限を撤廃し、`adc2b_r5` ラダー（`W=10 µm`）や `tia_if` 帰還抵抗（`W=4 µm`）にも両端ダミーを配置。
3. **Metal5 コプレーナ GSG `RFIN` 引き込み**: `analog_straps.py` の `RF` ストラップを Metal2 から **Metal5（幅 8 µm、両側 3 µm 間隔で `VSSA` シールド、直下 M1–M4 配線禁止）** に変更。
4. **構造的対称 8 相 LO バス**: `vco_maneatis4`（Row 3）の 8 相出力ピッチを `pmix_iq`（Row 4）の 8 相入力ピッチと構造的に一致させ、全 8 本を等長・等幅（2 トラック M3）・`VSSA` シールド付で垂直直結（配線抵抗差 `< 3 Ω`、容量差 `< 1 fF` とし `LO_TRIM` 撤廃）。
5. **110 °C EM 基準（`< 1.0 mA/µm`）対応電源メッシュ**: `module.py` の `RAIL_H` を `4.0 µm → 6.0 µm` へ拡幅し、`power_mesh.py` の M5 ストライプピッチを `40 µm → 30 µm` に密化。`ir_drop.py` にて全エッジ **`< 0.90 mA/µm`**、全ビア **`< 0.20 mA/via`**（110 °C 連続定格クリア）をサインオフ基準に設定。

### 4.4 `slot 0p5x0p5` フロアプラン（`gnss_afe_analog_r5`: `1020 × 1540 µm`）

`CORE_AREA = [442, 442, 1494, 2089]`（`1052 × 1647 µm`）に対し、アナログマクロを北寄せ `[458, 529]`（上端 `2069 µm`、北パッドストラップ空間 `20 µm` 確保、南側デジタルコア帯 `87 µm` × `1052 µm` で SPI + Auto-AGC 500 セルを余裕収容）に配置します。

```text
+================================================================================+  y = 2069 um
|  NORTH PADS: DVSS | DVDD | brk | REFIN | VCTRL | VDDV | brk | AFCOUT | VDDA | VSSA | RF(M5) | VSSA |
+================================================================================+
| Row 4 (VDDA, ~290 um): [XDEC_A] | [XLNA_R5 + XRFGM (DNW_LNA)] | [XPMIX + XTIA_I/Q (DNW_MIX)] |
+----------------------------------- 対称等長 8 相 LO バス ----------------------+
| Row 3 (VDDV, ~270 um): [XDECV] | [XREFBUF (DNW_VCO)] | [XVCO_MANEATIS4 + REPLICA (DNW_VCO)] | [XVMON] |
+----------------------------------- 電源/信号離隔チャネル ----------------------+
| Row 2 (VDDA, ~280 um): [XPLL_R5 (PFD + CP_R5 + LF_R5 + DIV48_R5[Ring2])] | [XBGR_BIAS (DNW_IF)] |
+----------------------------------- 8 系統電流分配バス -------------------------+
| Row 1 (VDDA, ~430 um): [XVGA_I] | [XCBPF_IQ + XGM_MASTER_R5 (DNW_IF, 対称配置)] | [XVGA_Q] |
+--------------------------------------------------------------------------------+
| Row 0 (VDDA, ~220 um): [XADC_I (Ring2)] | [XADC_Q (Ring2)] | [XAFC_DAC_R5] | [XCKO] |
+======================== 連続二重ガードバンド (8 um, VSSA + VDDA) ===============+  y = 529 um
| Digital Core Strip (87 x 1052 um, VDD/VSS): SPI + Auto-AGC + CDM 保護入口      |  y = 442 um
+================================================================================+
```

- **`XBGR_BIAS` の中央配置（Row 2）**: rev.4b の最南端配置を改め、マクロ中央へ配置＋電流分配化することで配線の放射長と温度勾配を最小化。
- **`XCBPF_IQ` を中央に挟み `XVGA_I` / `XVGA_Q` を左右対称配置**: I/Q 熱勾配・配線長を完全対称化し、IRR > 30 dB を維持。

---

## 5. 段階的実装・検証計画（`0p5x0p5` rev.5）

`0p5x1`（rev.4b + `megabytebeat`）の現行ソース・GDS には一切触れず、専用ブランチまたは独立ディレクトリ（例：`rev5/` または `scripts/rev5/`）で以下の順に開発・検証することを推奨します。

1. **Stage 1 — 新規アナログコア回路図（`gen_cells_r5.py`）＆ ブロック単体 SPICE（TT/SS/FF + **SF/FS** 5 コーナー）**:
   - `bgr_bias`（−20〜85 °C 温度掃引、起動ランプ、PSRR）
   - `vco_maneatis4` + `vco_replica` + `lo_buf8`（帯域 0..3 チューニング、pushing < 5 MHz/V、8 相直交誤差、位相雑音 `trnoise`）
   - `lna_nc_r5` + `rf_gm` + `pmix_iq` + `tia_if`（変換利得、NF、全素子飽和マージン > 0.2 V、2 トーン $IIP_3$・ブロッカ $P_{1\text{dB}}$）
   - `cbpf_iq` + `gm_master_r5` + `vga_r5`（$+4.092\text{ MHz}$ 通過特性、$-4.092\text{ MHz}$ IRR > 30 dB、**50 回モンテカルロミスマッチ解析**で発振・Q 暴走ゼロ確認）
   - `cp_r5` + `vmon_buf_r5` + `refbuf_r5` + `adc2b_r5` + `afc_dac_r5`（全コンプライアンス範囲、`stress` 全 FET `< 3.63 V`）
2. **Stage 2 — 拡張レイアウトジェネレータ（DNWELL・ダミーアクティブ・単位 MIM）＆ ブロック PEX**:
   - `devices.py` へ `dnwell=True`、`dummy_active=True`、B2B ESD ダイオードセル、単位 MIM 強制オプションを追加。
   - 全ブロック Magic DRC 0 / KLayout DRC 0 / Netgen LVS OK 確認後、ブロック PEX＋閉ループ PLL スプリアス・RF→IF→ADC 総合 PEX を実施。
3. **Stage 3 — `slot 0p5x0p5` フルチップ LibreLane 統合・検証・サインオフ**:
   - 北辺 11 パッド再編成（`REFIN`/`VCTRL`/`AFCOUT` アナログ ESD 化）＋ `fill20_esd_b2b` ＋ Metal5 GSG `RFIN` ＋ `chip_core_r5`（Auto-AGC + `cs_n` SDC）。
   - `ir_drop.py`（110 °C EM `< 1.0 mA/µm` 全エッジクリア）、フルチップ混載 `ngspice`（`Rser = 0 Ω`）、cocotb RTL/GL、Wafer.Space 公式 `gf180mcu-precheck --slot 0p5x0p5` 16/16 PASS。

---

## 9. Stage 1 回路図・5コーナー (`TT/SS/FF/SF/FS`) + モンテカルロ検証結果（実測値）

全 **46 セル** の回路図（`.sch` / `.sym`）を [rev5/xschem/](file:///home/noritsuna/GPS/rev5/xschem/) に生成し、`xschem` トップネットリスト生成 0 エラー、および `ngspice` による全ブロック 5 コーナー・モンテカルロ検証を完了しました（既存 `0p5x1` 設計は一切未変更）。

| ブロック | 主要検証項目 | 5 コーナー / モンテカルロ実測値 | rev.4b 比較・改善点 |
|---|---|---|---|
| **`bgr_bias`** | コールドスタート / 温度特性 / IR耐性 | `VBG = 1.214〜1.233 V` (`-20〜85 °C` TC = **`74.5 ppm/°C`**), `va/vb` 誤差 `0.4〜0.5 mV`, +40 mV GND バウンス時 8ch 電流誤差 **`0.00%`** | ΔVth 依存・IR ドロップ誤差を根本解消 |
| **`r2r_buf` + `cp_r5`** | ワイドスイング・カスコード UP/DN 整合 | `vd` 追従誤差 `2 mV` (`0.6〜2.5 V`), `I_UP = 100.0 µA`, UP/DN ミスマッチ **`+0.01〜+0.05%`** (`TT/SS/FF/SF/FS`) | rev.4b の `9%` から **約 200 倍改善**、`1.4 V` 未満崩壊も解消 |
| **`refbuf_r5`** | 50 mVpp VDD リプル下 16.368 MHz 出力 | 全 5 コーナーでフルスイング CMOS 出力、デューティ `50.8〜55.6%` | 差動リミッタ＋AC 結合セルフバイアスで PSRR・SS 耐性大幅改善 |
| **`vco_maneatis4`** | 4バンド同調・8相誤差・電源プッシング | `320〜1187 MHz` (`SS 85 °C B=3` で **`947.5 MHz`**, 785.664 MHz に対し +21% マージン), 位相誤差 `0.9〜1.8°`, プッシング **`+9.1〜+18.9 MHz/V`** | rev.4b (~280 MHz/V) から **15〜30 倍改善** |
| **`div48_r5`** | SS 85 °C 速度 / FF 3.63 V ストレス | `SS 850 MHz` 正常分周 (`17.708 MHz`), `FF 3.63 V` ピーク `3.82 V` | rev.4b (`4.19 V`) から `-0.37 V` 低減 |
| **`pll_core_r5` 閉ループ** | `TT/SS/FF` クローズドループ引き込み | `VBP` 収束: `TT = 1.451 V`, `SS = 1.251 V`, `FF = 1.470 V`（Maneatis 負極性ロック確認） | 2 段ダイオード `VBN` クランプで異常電圧からの自己復帰を保証 |
| **RF FE (`lna_nc_r5` + `rf_gm` + `pmix_iq` + `tia_if`)** | 5コーナー DC 動作点・25% サブハーモニック変換 | `rf_gm` 出力 DC = 正確に `VDD/2` (`1.57〜1.73 V`), `tia_if` 仮想接地 = 全 5 コーナー **`1.15 / 1.15 V`**, `CG(+4.092 MHz) = 18.1〜23.8 dB`, **`IQ_IRR = 50.3〜74.7 dB`**, 振幅差 `≤ 0.05 dB`, 位相差 **`-89.9〜-90.0°`** | 3 段縦積みトリオード崩壊を完全根絶、正 IF (`+4.092 MHz`) 出力を直接実現 |
| **`gm_master_r5` + `cbpf_biquad1/2`** | SC 自動同調・4次複素ポリフェーズ BPF・MC 25回 | `VTN = 0.787〜1.086 V` (リプル `0.55〜1.12 mVpp`), 5コーナー全点で **`IRR(-4.092 MHz) = 41.1〜41.3 dB`**, **エイリアス抑圧 (`+12.28 MHz`) = `41.9〜42.6 dB`**, MC 25回 (`sw_stat_mismatch=1`) で **`IRR = 40.6 ± 2.1 dB` (最小 `36.6 dB`)**, **Q ピーキング最大 `0.26 dB` (不安定 0 件)** | 負性抵抗クロスカップル廃止＋寄生不感 4SW SC で不安定リスクを完全排除 |
| **`vga_chain_r5`** | 4段無抵抗 VGA + Active DCOC | `22.3〜56.4 dB` (最大利得 5 コーナーばらつき **`53.9〜56.4 dB` = ±1.25 dB**), Active DCOC 抑圧 (`1 kHz`) **`62.7〜67.2 dB`** | 巨大段間容量を削減しつつ SF/FS 利得ばらつきを大幅縮小 |
| **`adc2b_r5`** | 4値動作・NAND SR ラッチ | `TT/SS/FF` すべて `SIGN/MAG` フルスイング 4 値遷移、`FF 3.63 V` ピーク `3.79 V` | rev.4b NOR SR (`3.99 V`) から `-0.20 V` 低減、プリアンプでキックバック遮断 |
| **`afc_dac_r5`** | 単位抵抗 R-2R 256コード INL/DNL | `TT/SS/FF`: `max|DNL| = 0.167〜0.206 LSB`, `max|INL| = 0.116〜0.137 LSB`, 全コーナー単調性 **YES** | rev.4b FF (`0.95 LSB`) から **5.7 倍改善** |

---

## 10. ハイブリッド rev.5（`rev5_hybrid/`）Phase 1〜3 実装・レイアウト・RC PEX・トップマクロ検証結果

Claude `v2e/v2f` の実寸幾何（`ad/as/pd/ps = 0.53 / 0.445 µm`）・Python 自動レイアウトエンジン・サインオフ基盤（`power_mesh2.py`, `mslot_check.py`, `ir_drop.py`, `top_wires.py`, 固定 56-pad 北辺 `EDGE_PINS`）と rev.5 抜本アナログ設計を統合したハイブリッド実装を `rev5_hybrid/` に構築し、Phase 1（実寸回路図）〜 Phase 3（トップアナログマクロ GDS/LEF/SPICE・DRC/LVS・IR/EM・ブロック別フル RC PEX）まで完了しました。詳細は [doc/rev5_hybrid_report.md](doc/rev5_hybrid_report.md) および [RESULT.md](RESULT.md) を参照してください。

### 10.1 設計書（第 3〜4 節）からの実装時アップデート
1. **`vc_win_r5` 追加（計 47 セル）**: Maneatis 負極性 `VBP` 用のヒステリシス窓比較器（`HI ≈ 0.95/1.05 V`, `LO ≈ 2.01/1.94 V`）を追加し、自動バンド選択用の `VC_HI` / `VC_LO` を完備。
2. **`vco_maneatis4` コア増強＋折り返し `1-4-2-3` フラット化**: 実 `ad/as` および RC PEX 寄生容量に対し `MTAIL=128u/0.56u, MN=32u/0.28u, MP=8.4u/0.28u`・厳密 5×5 µm 単位 MIM `CB0/CB1`・`lo_diff2se` 入力 `5u/0.28u` へ最適化。PEX 実測で **TT B=2 `790.9 MHz`（pushing `+8.0 MHz/V`）**、**SS 85 °C B=3 `VBP=0.90 V` `864.2 MHz`（+10.0% マージン）** を達成。
3. **`adc2b_r5` ラダーの 24 単位抵抗化**: 12 本の非均等抵抗を **24 本の同一 `2 µm × 4 µm` 単位抵抗** へ変更。
4. **`tia_if` `RZ_P/N` の `HRES.3` 準拠**: `W=2u, L=0.8u → W=4u, L=1.6u`（`L >= 1 µm`）へ変更し DRC=0 達成。
5. **5 独立 `DNWELL` 島の実装**: `DNW_LNA`, `DNW_RFGM`, `DNW_TIA`, `DNW_VCO`, `DNW_IF` の 5 島を `wrap_dnwell()` で自動生成し、`DN.1/DN.2a/LPW.3/NW.5/DF.5` を全件クリア。
6. **`gm_unit_r5` / `gm_sub_r5` SS 飽和余裕強化**: SS 85 °C 高 `VTN` 時の `MT1/MT2` 三極管脱落に起因する I↔Q 同相正帰還ラッチを根絶するため、`MT1/2` (`12u→20u`)・`M1/2` (`4u→12u`)・`MC1/2` (`2u/2u→4u/1u`) および `gm_sub_r5`（厳密 1/4 整合）を拡幅。
7. **RF フロントエンド PEX 最適化 (`rf_gm` / `lna_nc_r5` / `pmix_iq` / `tia_if`)**: `rf_gm` へ West→East 信号流フロアプラン＋3T 広幅配線（`INP/INN/OUTP/OUTN` の `71〜111 Ω` 寄生 R を完全消滅）、AC 結合 MIM 最適化（`CN/CP: 35u→25u`, `CMIX/COP/CON: 45u→32u`）、`pmix_iq` 4 相完全対称フロアプラン＋`module.py` N/S ポート電源スパイン離隔を導入。
8. **VCO・LO バッファ抜本強化 (`lo_diff2se` / `maneatis_cell` / `vco_maneatis4`)**: 実 VCO 駆動 6 ブロック連結 PEX にて発覚した旧 `lo_diff2se` の `29.9%` デューティ欠陥を、5T-OTA 負荷整合＋`bp↔bn` / `cp↔cn` **クロスカップル・デューティ/180°位相同期インバータ**（4 行対称配置 `87.0×92.6 µm`）で根治。あわせて `maneatis_cell` の `CB0B/CB1B` プレート極性を M5 トップ統一し、`vco_maneatis4` を 2×2 クアッド対称配置＋`XDT_P0..P7` 北端整列（`P0..P7` 寄生 R `153 Ω → <15 Ω`）へ刷新。

### 10.2 Phase 2B / Phase 3 実測サマリ（全ブロック最適化・連結 PEX 検証後）
- **ブロック・システム連結 RC PEX（`ngspice` on Magic `.pex.spice`）**:
  - `bgr_bias`: TT `VBG=1.2304 V, I_LNA=I_CP=46.71 µA`（誤差 `0.00%`）、`-20〜85 °C` **TC = `43.7 ppm/°C`**、SS `1.2383 V`, FF `1.2274 V`
  - `r2r_buf` + `cp_r5`: `r2r` 誤差 `10.2〜15.8 mV`、`cp_r5` `@1.65 V` UP/DN 整合 **`TT +0.57% / SS -0.25% / FF +0.61%`**（SS 全域 `< 0.5%`）
  - `refbuf_r5` + `div48_r5`: `refbuf_r5`（50 mVpp VDD リプル）全コーナー **`duty=50.6〜50.7%`**；`div48_r5` SS 85 °C & FF 3.63 V 850 MHz 厳密 **`17.708 MHz`**
  - **`vco_maneatis4` (2×2 クアッド + 50%-duty `lo_diff2se`)**: TT B=2 `761.0 MHz` (`duty=47.1%`, pushing `+10.7 MHz/V`, `max|err|=3.26°`)、SS 85 °C B=3 `VBP=0.90 V` **`850.5 MHz` (+8.3% 余裕, `duty=48.0%`)**、FF B=0 `703.0 MHz` (`max|err|=2.20°`)
  - **閉ループ PLL フル RC PEX (`refbuf_r5 + pll_core_r5 + vco_maneatis4`)**: TT 完全コールドスタート (`3.30 V`) から **`5 µs` 未満で `VBP=1.331 V`（`f_VCO=783.1 MHz` / `f_FS=16.40 MHz`）へ安定ロック収束**
  - **実 VCO 駆動 6 ブロック連結 RF FE PEX (`vco + lna + rf_gm + pmix + 2×tia`)**: TT **`CG=+14.91 dB, ph(Q-I)=-90.24°, IQ_IRR=23.0 dB`**（複素 BPF 込み総合 **> `62.8 dB`**）
  - **RF FE 5 ブロック連結 PEX (理想 LO)**: TT `LNA_G=12.1 dB, S11=-14.1 dB, CG=+15.78 dB, IQ_IRR=67.2 dB, ph=-90.0°`；SS `CG=+13.31 dB, IRR=57.2 dB, ph=-89.9°`；FF `CG=+17.65 dB, IRR=53.2 dB, ph=-89.8°`
  - **`gm_master_r5` + `cbpf_biquad1+2` PEX**: TT `VTN=0.9025 V, IRR=39.8 dB, Alias=38.3 dB`；SS 公称 `VTN=0.9620 V, IRR=41.1 dB, Alias=40.7 dB`（SS 広帯域 18u でも `VTN=0.9921 V, IRR=35.9 dB` 無崩壊!）；FF `VTN=0.8322 V, IRR=39.1 dB, Alias=37.0 dB`（全点 0 ピーキング）
  - `vga_chain_r5`: TT `54.2 dB`, SS `54.1 dB`, FF `53.9 dB`（**PEX 後最大利得コーナー幅 `0.3 dB`**）、DCOC@1kHz `61.7〜65.9 dB`
  - `adc2b_r5` / `afc_dac_r5`: ADC 全 3 コーナー（FF 3.63 V 含む）4 値 PASS；DAC 256 コード `max|DNL| ≤ 0.206 LSB`, `max|INL| ≤ 0.136 LSB`, 単調性 YES
- **トップアナログマクロ (`gnss_afe_analog_r5`) サインオフ**:
  - GDS (`1038.6 × 1969.5 µm`), LEF, SPICE 出力完了
  - Magic DRC: 実エラー **0 件**（PDK `pnp_05p00x05p00` `nbase` 既知偽陽性 54 ボックスのみ）
  - Netgen LVS: **`Final result: Circuits match uniquely.`**（全 47 セル・34 ピン完全一致）
  - `MSLOT.1`: `M2=0, M3=0, M4=0, M5=0` (**PASS**)
  - トップ配線結合 (`top_wires.json`): 最大 `0.15 fF`（`vbp ↔ clocks < 0.1 fF`）
  - 静的 IR-drop & EM (`ir_drop.py`): Phase 3 時点で `VDDA` `44.03 mV` / `VSS` `14.11 mV` / `VDDV` `30.08 mV`。

---

## 11. Phase 4（`slot 0p5x0p5` マクロ縮小・LibreLane フルチップ統合・Wafer.Space Precheck 全通過）

Phase 3 完了後に残っていた 2 課題（マクロ外形縮小および `VDDV` 上端電源ネック解消）を解決し、独立チップ統合ディレクトリ `rev5_hybrid/chip/`（既存 `chip/final/`・`chip/final_v2*` は完全保全）にて **LibreLane フルチップ PnR・DRC・LVS・Antenna・Density・XOR・STA・ゲートレベル cocotb・公式 Wafer.Space Precheck（`--slot 0p5x0p5`）まで全工程エラー 0 で完了**しました。

### 11.1 Phase 4 実装・修正サマリ
1. **6 段コンパクト化（`1038.6 × 1969.5 µm` → `1013.30 × 1498.65 µm`）**:
   - `gm_unit_r5`/`gm_sub_r5` 2 行化＋`cbpf_biquad1/2` 4 行化（`476.7×210.8 / 209.8 µm`）→ `if_complex_r5` `981.5×455.8 µm`（`-90 µm`）
   - `decap`（38.4 pF）4 段縦積み（`124.0×189.2 µm`）を Row 1 へ統合し 1 行削減（`-62 µm`）
   - `loop_filter_r5` 1 行化（`478.5×113.1 µm`）＋`cp_r5` 3 行化＋`r2r_buf` 扁平化 → `pll_core_r5` `697.9×262.7 µm`
   - `sa_comp_r5` 3 行対称化 → `adc2b_r5` `264.8×188.5 µm`、`tia_if` MIM 分離 4 行化 → `249.7×196.6 µm`
   - 縮小後 3 コーナー RC PEX 回帰検証で性能劣化なしを確認（`CBPF IRR = 40.0 / 41.8 / 39.2 dB`、`RF FE CG = +15.64 / +13.21 / +17.02 dB`、`ADC/DAC` 全 PASS）。
2. **`power_mesh2.py` 同時改善**:
   - `VDDV` パッド直下（`x=420〜560 µm`）へ M5 ストライプ追加＋`bar_vddv` 拡幅、かつ `x < 360 µm`（`XLNA`/`XRFGM`）の `k=8` を `VDDA` 専用に保全 → **`VDDA` max drop `29.07 mV`・`VDDV` max drop `16.94 mV` (via4 `0.135 mA`)・`VSS` max drop `21.64 mV` (via4 `0.139 mA`)**。
3. **チップトップ RTL 適合 (`rev5_hybrid/chip/src/chip_core.sv`, `gnss_afe_analog_r5.v`)**:
   - 旧 RC キャリブレーション FSM を削除し、連続 SC 自動同調帯域トリム `BWK = ~(ctl[17] & ~ctl[18])`・`BWN = ctl[18] & ~ctl[17]`（リセット `00` = 公称 15u `BWK=1, BWN=0`）を配線。自動 AGC・自動 VCO バンド/ICP2・`u_vc_lo_in` `inv_8` アンテナ保護・24-bit SPI リードバックを継承し、RTL (`4.70 s`) / Gate-Level (`8.51 s`) cocotb テスト全 PASS。
4. **KLayout DRC 0 / Antenna 0 達成 (`export_macro.py` & `gm_master_r5.mag`)**:
   - `gm_master_r5` 内 `BWK` M3 配線への M4 アンテナジャンパー挿入により `ANT.16_i_ANT.4`（4 → **0**）。
   - 全 6 箇所の `DNWELL` 外周 `+2.80〜+3.30 µm` へ連続 `PCOMP` P 基板ガードリングを追加し、`DN.3`（5 → **0**）および `DPF.1`（83 → **0**）を同時解消。
   - `gnss_bgr_bias_PNP` のコレクタ `Pplus` 囲い補正（`0.16 µm`）および外周 VSS ガードリングとのフィールド酸化膜ギャップマージにより、`PP.5dii`（36 → **0**）・`PP.2`（33 → **0**）を完全解消。

### 11.2 最終サインオフ結果（2026-11-28 最終監査 8 項目反映 ＋ Magic `8.3.709` PEX ＋ PDK `2fdf40d5` / Template `1.6.1` / Precheck `1.8.1`）
- **最終監査 8 項目修正（P0 / P1-1〜P1-3 / P2-2〜P2-4 / P2-6；P2-1 / P2-5 は対象外）**:
  - **P0 (`tia_if`)**: PMOS 入力 1 段目＋RC 補償 1 段目 CMFB（`PM 56.7°〜58.9°`）＋ダイオードクランプ・リードゼロ 2 段目 CMFB（`PM 61.9°〜73.6°`）へ刷新し、全 5 コーナー＋Magic `8.3.709` RC PEX でコールドスタートデッドロック/発振 0（`Z_in = 28.6/30.0/27.8 Ω`）。
  - **P1-1 (`vco_maneatis4`)**: OFF 状態 DC バイアススイッチ（8 個/セル＋`VDC`）で浮遊ノードを根絶しつつ、Magic `8.3.709` PEX に合わせ `MP=14u/MN=32u/MTAIL=192u`＋`S1_t..S4_t: 3T NONECK` へ再最適化 → **RC PEX `SS 85 °C B=3 VBP=1.0 V = 888.6 MHz (+13.1% 余裕)`**、`FF B=0 = 516.4 MHz`。
  - **P1-2 (トップ `SEP`)**: `fs <-> IF`、`i_win <-> vmon/VCTRL`、`i_gm <-> i_vco` すべて `< 0.5 fF`。
  - **P1-3 (パッド ESD 分離)**: 7-pad `afe_rf_pad`（`VCTRL`→`VDDV`）＋2-pad `afe_aux_pad`（`REFIN`→`VDDV`, `AFCOUT`→`VDDA`）＋4 リングブレーク＋`REFIN` M2→`Via2_2X2`→M3 専用ブリッジで 56 COB 座標 `0.000 µm` 誤差のまま `DVDD` から分離。
  - **P2-2 / P2-3 / P2-4 / P2-6**: `gm_sub_r5` `1u/2u` 4 直列整合（CBPF IRR `40.6 dB`）、`pmix_iq`/`refbuf_r5` `DNWELL` 追加（計 **8 独立 `DNWELL` 島**）、`chip_top.sdc` `cs_n_clk`/`fs_clk` 制約＋`u_sdo_oe_inv` (`inv_8`)、`bgr_bias` ダミー抵抗 4 本＋`power_mesh2` `PROTECT` 改善（`VDDA` M4 EM `2.39 → 1.64 mA/µm`）＋`Metal*_BLK` ノッチ整形（**LibreLane `Magic.DRC = 0`**）。
  - **Magic `8.3.709` 連結 PEX による `div48_r5` / `pll_core_r5` 速度修正**: `inv_ck (4u/8u, L=0.28u)`＋前段 TG 拡幅＋高速 `cdm_clamp_hf (100 Ω)` により **Magic `8.3.709` PEX で `SS 85 °C 1000 MHz OK` (+27.3%) / `TT 1200 MHz OK` / `FF 3.63 V 1100 MHz OK`**。閉ループ PLL 3 ブロック PEX コールドスタート `< 5 µs` ロック（**`f_VCO = 785.55 MHz` 誤差 `-0.02%` / `f_FS = 16.419 MHz`**）、実 VCO 駆動 6 ブロック RF FE PEX **`CG(+4.51 MHz) = +11.41 dB` / `ph(Q-I) = -90.77°` / `IQ_IRR = 38.9 dB`**（`duty = 48.0%`）を実証。
- **LibreLane (`RUN_2026-11-28_06-47-36` → `rev5_hybrid/chip/final_r5/`, `LIBRELANE_EXIT=0`)**:
  - `KLayout.DRC = 0`, **`Magic.DRC = 0`**, `KLayout.Antenna = 0`, `KLayout.Density = 0`（M1 `41.39%`〜M5 `72.63%`、RF/VCO 4 ブロック上ダミーメタル全層 0 枚）, `KLayout.XOR = 0`, `Routing DRC = 0`, **`Netgen.LVS = 0` (`Circuits match uniquely.`)**
  - **Post-PnR STA（全 9 コーナー）**: Setup 違反 `0`（最悪 **`+4.401 ns`**）、Hold 違反 `0`（最悪 **`+0.091 ns`**）、Max Slew 違反 `0`
  - **Gate-Level cocotb (`make sim-gl`)**: **PASS (`8.97 s`)**
  - **アナログマクロ配置 (`[472.1, 572.4]`, `FN`, LEF `1005.20 × 1489.20 µm`)**: `afe_rf_pad` (`VDDA` 6 / `VDDV` 6 / `VSS` 14 / `rf_PAD` 8 / `VCTRL` straight) ＋ `afe_aux_pad` (`VDDA` 2 / `VDDV` 1 / `AFCOUT` straight / `REFIN` M2→`Via2_2X2`→M3 ブリッジ)
- **公式 Wafer.Space Precheck `1.8.1` (`gf180mcu-precheck --slot 0p5x0p5 --cob --output chip_top.oas`)**:
  - **`PRECHECK_EXIT=0` — 全 17/17 ステージ完了 (`Precheck successfully completed.`)**（56-pad COB チェック PASS・`KLayout.DRC = 0 violations`・`Antenna = 0`・`Density = 0`・`ZeroAreaPolygons = 0`）
- **パッド＋ストラップ＋ワイヤ込み `RFIN` 整合 (`verify_rfin_pad_pex.py`, Magic `8.3.709` PEX) & ピンアウト表**:
  - PCB 2 素子 L 型整合（シャント `1.8 pF`＋直列 `3.6 nH`, `L_bw = 1.5 nH`）で **`S11 = -32.72 (TT) / -18.84 (SS) / -23.08 dB (FF)`**、`CG(+4.092 MHz) = +16.75 → +17.21 dB`、`ph(Q-I) = -90.39°`、**`IQ_IRR = 46.2 dB`**。全 56 パッド実座標・SPI レジスタマップは [doc/rev5_pinout_regmap.md](doc/rev5_pinout_regmap.md) に集約。
- **最終提出アーティファクト SHA-256**:
  - Precheck `1.8.1` 通過 OASIS（提出推奨、`1.3 MB`）: `rev5_hybrid/chip/precheck_r5/chip_top.oas` (`735c0b8008fa7707ba763332691b26e7fd966ec1166a4bd75738af5c3a882df9`)
  - Precheck `1.8.1` 通過 GDS (`98 MB`): `rev5_hybrid/chip/precheck_r5/runs/RUN_2026-11-28_07-04-46/final/gds/chip_top.gds` (`3b0b2bb2739f850209150035386f84ce7e436d7076ad8e8eaea1b158bd68f2f6`)
  - LibreLane 最終フルチップ GDS (`98 MB`): `rev5_hybrid/chip/final_r5/gds/chip_top.gds` (`97fe5da8ec5e052b471ea948cd703435322669e772d9bc2c8ac3b61a6626c7f3`)
  - アナログハードマクロ GDS (`46 MB`): `rev5_hybrid/layout/gds/gnss_afe_analog_r5.gds` (`5408d8012f34e48bfc7453271dc67d01cdc62342033f8dd60e883b4c644d28bb`)
  - フルチップ・レンダリング画像: [doc/rev5_hybrid_chip_0p5x0p5.png](doc/rev5_hybrid_chip_0p5x0p5.png)

---

## 12. `slot 0p5x1` 版での変更 (2026-11-28〜29)

本書 1〜11 節の設計を出発点に、レビュー ([doc/rev5_review_claude.md](doc/rev5_review_claude.md)) で見つかった問題への対策と、フレームの変更を行いました。
数値と検証の詳細は [doc/rev5_0p5x1_frame.md](doc/rev5_0p5x1_frame.md) にあります。

### 12.1 フレームとフロアプラン (4 節の差し替え)

| 項目 | `slot 0p5x0p5` 版 (4 節、11 節) | `slot 0p5x1` 版 |
|---|---|---|
| ダイ / パッド | `1936 × 2531 µm`、56 パッド (11 / 17 / 11 / 17) | `1936 × 5122 µm`、72 パッド (8 / 28 / 8 / 28) |
| 配置 | ダイ全体を使用 | 北端のみ (`y ≥ 2475 µm`。テストポート追加前は 2753 µm)。南側は別設計用に空ける |
| アナログマクロ | `1005.2 × 1489.2 µm`、位置 `[472.1, 572.4]` | `1014.6 × 2007.0 µm`、位置 `[461.9, 2645.6]` (テストポート追加前は `1004.9 × 1710.2 µm`、`[471.6, 2942.4]`) |
| 北辺のパッド | 11 個 (104 µm ピッチ): `REFIN AFCOUT DVSS DVDD VCTRL VDDV VSS VDDA VSS RF VSS` | 8 個 (138 µm ピッチ): `REFIN AFCOUT VDDV VSS (COB の電源位置: 切離し) VDDA RF VSS`。COB 基板の GND 位置には GND パッド、COB の電源位置は使わず切離し |
| デジタルのパッド | 南辺 | 西辺 (SPI・リセット・`VCTRL`・テスト用 3 個) の北から 14 個と、東辺 (I/Q 出力・`CLKOUT`・テスト用 4 個) の北から 14 個 (それぞれ DVDD 2 個・DVSS 1 個・切離した COB 電源位置 2 個を含む。テスト用は 2026-11-30 追加、`doc/rev5_testport.md`)。COB 電源位置で分かれたリングの各区間に電源供給用 fill (`fill10_supplyVDD`) を 1 個ずつ (東西各 2 個) |
| デジタル部 | マクロ下の帯 | マクロ下の帯と、マクロ両脇のスタンダードセル列 (側辺パッドの信号を通す) |
| コア領域 | `[442, 442]–[1494, 2089]` | `[410, 2532.16]–[1526, 4680]` (縦のコアリングを 25 → 10 µm 幅にして左右に 32 µm 広げた) |

### 12.2 回路の変更 (3 節の差し替え)

| ブロック | 本書の記述 | 現行 | 理由 |
|---|---|---|---|
| `tia_if` (3.2 節) | `Rf = 1 kΩ // Cf = 8 pF`、同相電圧 1.15 V | `Rf = 8 kΩ // Cf = 1.5 pF`、同相電圧 0.80 V | フィルタ前の利得不足 (チップ NF 約 34 dB)。同相電圧はミキサスイッチの導通時間を延ばすため |
| `if_pre_r5` (新規) | なし (TIA 出力を CBPF に直結) | TIA と CBPF の間に固定利得 2 段 (`vga_fix_r5` × 2、+27 dB) | CBPF の入力換算雑音 170 nV/√Hz が NF を決めていた |
| `cbpf_biquad1/2` (3.3 節) | 浮き容量のみ、全 Gm セルに同相帰還 | 各ノードに接地容量 24 単位を追加、同相帰還は 1 ノード 1 個 (`gm_unit_nc_r5`、`gm_sub_nc_r5` を新設) | 過渡解析でだけ現れる同相発振 (約 100 MHz、約 2 V pp) |
| `vga_chain_r5` (3.3 節 (4)) | 可変 3 段 + 固定 1 段、DCOC 差動対 `2/4 µm・12.5 µA` | 可変 3 段のみ (固定段は前置アンプへ移動)、DCOC 差動対 `16/1 µm・100 µA` | DCOC のループ利得が 0.9 しかなく、ばらつきで出力オフセット σ 148 mV |
| `bgr_bias` (3.5 節 (3)) | `VCM_BG = 1.15 V` | `0.80 V` (`RVCM` の長さ 48 → 33.4 µm) | 上記 `tia_if` の同相電圧 |
| `lo_diff2se` (3.4 節) | 対称な 3 段バッファ (デューティ 48〜50 % を狙う) | 最後の 2 段を非対称 (`inv_lo2n` 8/9 µm、`inv_lo3p` 4.5/16 µm) にしてデューティ 51〜58 %。分周器クロックは非対称にする前の段から `inv_ck` で取り出す (ポート `CKO`) | PEX ではデューティが 45〜49 % で、ミキサの導通窓 (公称 159 ps) が 82〜140 ps に縮んでいた |
| `vco_maneatis4` | P0〜P7 に取り出し用インバータ `inv_lo1` | 取り出し用インバータを廃止 (`lo_diff2se` の `CKO` を使用) | 上記 |

ミキサ (`pmix_iq`) は「25 % デューティ非重複」として設計されていますが、現行の LO では導通窓が公称を超え、I と Q の導通が 5〜60 ps 重なります。

### 12.3 目標仕様に対する現状 (PEX、TT / SS / FF)

| 項目 | 現状 | 備考 |
|---|---|---|
| 変換利得 (RF 入力 → TIA 出力、実 VCO 駆動) | +36.9 / +32.9 / +38.7 dB | `0p5x0p5` 版は +11.4 dB (TT) |
| 全系の最大利得 (RF 入力 → ADC 入力) | 103.5 / 99.5 / 105.2 dB | 必要値: アクティブアンテナ時 約 84 dB、パッシブアンテナ時 約 100 dB |
| チップ NF の見込み | 3.1〜4.5 / 4.6〜7.5 / 2.7〜3.4 dB | 概算。RF トランスコンダクタとミキサ自身の雑音は含まない |
| CBPF 中心周波数 (目標 4.092 MHz) | 4.27 / 3.90 / 4.70 MHz | 信号帯域 (±1.02 MHz) は −3 dB 帯域の内側 |
| イメージ除去 (IF 部 / RF 部の I/Q) | 42 / 46 / 39 dB、54 / 41 / 48 dB | |
