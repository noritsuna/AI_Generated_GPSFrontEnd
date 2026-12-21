"""wafer.space run-2 0p5x1 mezzanine の 70 ピンコネクタ (HC-PBB40C-70DP) のピン割り当て。

出典: wafer-space/chip-on-board-wire-bonded-pcbs run-2/0p5x1-cob/mezzanine-0p5x1.kicad_pcb
GND は共通化せず、ピン番号付きの個別ネット (GND_10 など) にする。
"""

_MEZZ = {
    1: "bidir_1", 2: "bidir_0", 3: "in_3", 4: "in_2", 5: "in_1", 6: "in_0",
    7: "rst_n", 8: "clk", 9: "VDD_IO_3", 10: "GND", 11: "VDD_CORE_1",
    12: "bidir_43", 13: "bidir_42", 14: "bidir_41", 15: "bidir_40",
    16: "bidir_39", 17: "bidir_38", 18: "GND", 19: "PWR_AUX_1",
    20: "bidir_37", 21: "bidir_36", 22: "bidir_35", 23: "bidir_34",
    24: "VDD_IO_2", 25: "GND", 26: "bidir_33", 27: "bidir_32", 28: "bidir_31",
    29: "bidir_30", 30: "bidir_29", 31: "bidir_28", 32: "bidir_27",
    33: "bidir_26", 34: "bidir_25", 35: "bidir_24",
    36: "bidir_23", 37: "bidir_22", 38: "an_5", 39: "an_4", 40: "an_3",
    41: "an_2", 42: "an_1", 43: "an_0", 44: "VDD_IO_1", 45: "GND",
    46: "VDD_CORE_0", 47: "bidir_21", 48: "bidir_20", 49: "bidir_19",
    50: "bidir_18", 51: "bidir_17", 52: "bidir_16", 53: "GND",
    54: "PWR_AUX_0", 55: "bidir_15", 56: "bidir_14", 57: "bidir_13",
    58: "bidir_12", 59: "bidir_11", 60: "bidir_10", 61: "GND",
    62: "VDD_IO_0", 63: "bidir_9", 64: "bidir_8", 65: "bidir_7",
    66: "bidir_6", 67: "bidir_5", 68: "bidir_4", 69: "bidir_3", 70: "bidir_2",
}


def mezz_pin_of(recept_pin: int) -> int:
    """レセプタクル (J1, 表面 F.Cu) のピン番号 -> 嵌合するメザニン側プラグ (裏面 B.Cu) のピン番号。

    メザニン側のオスコネクタ (70DP) は裏面実装のため、ダイ面を上にして真上から
    レセプタクル (70DS, 表面実装) へ挿すとピン配列が鏡像反転する。
    wafer.space 公式 run-1/motherboards と同じ向き (メザニン 1 番ピンを J1 左上 = 70 番ピン側)
    で嵌合させると、全 70 ピンが recept_pin + mezz_pin == 71 の関係になる。
    """
    return 71 - recept_pin


def signal_mezz(mezz_pin: int) -> str:
    """メザニン側プラグのピン番号 -> 個別ネット名 (GND はメザニンピン番号付き)。"""
    s = _MEZZ[mezz_pin]
    return f"GND_{mezz_pin}" if s == "GND" else s


# J1 レセプタクルのパッド番号 (1..70) -> 対応するメザニンピン番号 / ネット名
MEZZ_OF_RECEPT = {r: mezz_pin_of(r) for r in range(1, 71)}
SIGNALS = {r: signal_mezz(MEZZ_OF_RECEPT[r]) for r in range(1, 71)}
assert len(set(SIGNALS.values())) == 70


def header_of(recept_pin: int):
    """J1 レセプタクルパッド番号 -> (ヘッダ参照, ヘッダ上の列番号 1..35)。各列は 2 ピン (2c-1, 2c)。
    J2 (下側): J1 パッド 1..35 (= メザニン 70..36)、J3 (上側): J1 パッド 36..70 (= メザニン 35..1)。
    """
    return ("J2", recept_pin) if recept_pin <= 35 else ("J3", recept_pin - 35)


# 部品情報 (BOM / DigiKey / JLCPCB)。LCSC 欄が空の部品は JLCPCB で実装しない (ヘッダは手はんだ)。
#J1 は HCTL 品が DigiKey に無いため Hirose DF40 系を記載。
PARTS = {
    "J1": {"Manufacturer": "Hirose Electric", "MPN": "DF40HC(3.0)-70DS-0.4V(51)",
           "DigiKey": "", "LCSC": "C597944",
           "Alt": "HCTL HC-PBB40C-70DS-0.4V-3.0-02 (LCSC; same part as wafer.space footprint)"},
    "J2": {"Manufacturer": "Sullins Connector Solutions", "MPN": "PRPC035DAAN-RC",
           "DigiKey": "S2011EC-35-ND", "LCSC": "",
           "Alt": "hand-solder; or cut a 2x40 header, e.g. Nextron Z-213-8011-0021-001 (LCSC C113739)"},
    "J3": {"Manufacturer": "Sullins Connector Solutions", "MPN": "PRPC035DAAN-RC",
           "DigiKey": "S2011EC-35-ND", "LCSC": "",
           "Alt": "hand-solder; or cut a 2x40 header, e.g. Nextron Z-213-8011-0021-001 (LCSC C113739)"},
}
