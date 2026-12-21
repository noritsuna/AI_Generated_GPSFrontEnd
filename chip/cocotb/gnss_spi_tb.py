# SPDX-FileCopyrightText: © 2026 GNSS AFE Authors
# SPDX-License-Identifier: Apache-2.0
"""SPI control register and automatic adjustment test of chip_top, RTL or gate level (GL=1, the powered
netlist of the last LibreLane run copied to ../final). The analog macro is replaced by gnss_afe_analog_model.v:
free-running CLKOUT, I_SIGN / I_MAG / Q_SIGN / Q_MAG = AFC0..3, VC_HI / VC_LO = AFC5 / AFC6, CAL_OUT = 1 for
replica codes below 9. The control inputs are read at the macro instance.
Checks: reset values, 24-bit mode-0 frames (MSB first, copied on CS_N rising), manual values (bits 21..23 = 1)
at the macro pins and in the readback, no update while CS_N stays low, the pads (Q_SIGN not inverted, CLKOUT
running), SDO not driven while CS_N is high, then the automatic part: AGC up / down from the MAG bits, VCO band
and ICP2 from VC_HI / VC_LO, the RC search (code 9) and the status bits of the readback.
usage: python3 gnss_spi_tb.py   (env: GL=1 for gate level, SLOT=0p5x0p5)"""
import os
import random
from pathlib import Path

import cocotb
from cocotb.triggers import Timer
from cocotb_tools.runner import get_runner

gl = os.getenv("GL", False)
PNL = Path(__file__).resolve().parent / ".." / os.getenv("FINAL", "final") / "pnl/chip_top.pnl.v"   # FINAL=final_v2: the v2 run (final/ still holds the v1 tape-out)
pdk_root = os.getenv("PDK_ROOT", Path(__file__).resolve().parent / "../gf180mcu")
pdk = os.getenv("PDK", "gf180mcuD")
scl = os.getenv("SCL", "gf180mcu_fd_sc_mcu7t5v0")
pad = os.getenv("PAD", "gf180mcu_fd_io")
sram = os.getenv("SRAM", "gf180mcu_fd_ip_sram")
slot = os.getenv("SLOT", "0p5x0p5")

NAMES = (["IG1A", "IG1B", "IG2A", "IG2B", "IG3A", "IG3B", "B0", "B1"] + ["AFC%d" % i for i in range(8)] + ["ICP2"]
         + ["RCT%d" % i for i in range(4)])
RCX = 6 << 17      # the capacitor code field of the SPI word is the code XOR 6
MAN = 7 << 21      # manual switches: RC, AGC, VCO
T = 100            # ns per SCLK half period (5 MHz)
TICK = 1000900     # ns, step of the automatic adjustments


class GlMacro:
    """the macro instance of the flattened GL netlist: cocotb does not find the pins of an instance with an escaped name
    (\\i_chip_core.i_afe ), so the nets at its pins are read from the netlist file and looked up as nets of chip_top"""
    def __init__(self, dut):
        import re
        t = open(PNL).read(); t = t[t.index(" gnss_afe_analog \\i_chip_core.i_afe "):]; t = t[:t.index(";")]
        self.dut = dut; self.net = dict(re.findall(r"\.(\w+)\(\s*(\\?[^\s)]+)\s*\)", t))

    def __getattr__(self, pin):
        name = self.net[pin]
        for n in (name + " ", name, name.lstrip("\\")):
            try:
                return self.dut._id(n, extended=False)
            except (AttributeError, KeyError):
                continue
        raise AttributeError(pin)


def macro(dut):
    """the analog macro instance (RTL hierarchy), or its pins in the flattened GL netlist"""
    if gl:
        return GlMacro(dut)
    for path in (("i_chip_core", "i_afe"), ("i_afe",)):
        h = dut
        try:
            for p in path:
                h = getattr(h, p)
            return h
        except AttributeError:
            continue
    raise AttributeError("analog macro instance not found")


def ctl(dut):
    """the 21 control inputs of the macro as bits 0..20 of the SPI word"""
    m = macro(dut)
    return sum(int(getattr(m, n).value) << i for i, n in enumerate(NAMES)) ^ RCX


async def frame(dut, word, bits=24, raise_cs=True):
    """mode 0: SDI set while SCLK is low, sampled on the rising edge; MSB first"""
    dut.input_PAD.value = 0b00           # CS_N (bit 1) low, SDI 0
    await Timer(T, "ns")
    rd = 0
    for k in reversed(range(bits)):
        b = (word >> k) & 1
        dut.input_PAD.value = b          # CS_N = 0
        await Timer(T, "ns")
        rd = (rd << 1) | int(dut.bidir_PAD.value[5])     # SDO, sampled at the rising edge
        dut.clk_PAD.value = 1
        await Timer(T, "ns")
        dut.clk_PAD.value = 0
    await Timer(T, "ns")
    if raise_cs:
        dut.input_PAD.value = 0b10
        await Timer(2 * T, "ns")
    return rd


def pads(dut):
    v = dut.bidir_PAD.value
    return [int(v[i]) for i in range(5)]        # I_SIGN I_MAG Q_SIGN(pad) Q_MAG CLKOUT


async def clkout_edges(dut, ns=2000):
    n = 0; last = int(dut.bidir_PAD.value[4])
    for _ in range(ns // 5):
        await Timer(5, "ns")
        v = int(dut.bidir_PAD.value[4])
        n += v != last; last = v
    return n


async def reset(dut):
    dut.rst_n_PAD.value = 0
    await Timer(500, "ns")
    assert ctl(dut) == 0x08003, "reset value %06x" % ctl(dut)      # gain index 3, AFC mid scale, capacitor code 6
    dut.rst_n_PAD.value = 1
    await Timer(200, "ns")


@cocotb.test()
async def test_spi(dut):
    if gl:
        for n in ("VDD", "VDDA", "VDDV", "DVDD"):
            if hasattr(dut, n):
                getattr(dut, n).value = 1
        for n in ("VSS", "DVSS"):
            if hasattr(dut, n):
                getattr(dut, n).value = 0
    dut.clk_PAD.value = 0
    dut.input_PAD.value = 0b10
    dut.analog_PAD.value = 0
    await reset(dut)
    n = await clkout_edges(dut)
    assert 63 <= n <= 67, "CLKOUT pad: %d edges in 2 us" % n

    # manual values and the pad wiring: I_SIGN = AFC0, I_MAG = AFC1, Q_SIGN = AFC2 (not inverted), Q_MAG = AFC3
    for a in range(16):
        await frame(dut, MAN | (a << 8))
        assert ctl(dut) == a << 8, "ctl %06x" % ctl(dut)
        e = [(a >> k) & 1 for k in range(4)]
        assert pads(dut)[:4] == e, "AFC %02x: pads %s, expected %s" % (a, pads(dut)[:4], e)

    # random words with the three manual switches on: bits 0..20 land at the macro and come back in the readback
    rnd = random.Random(1)
    for _ in range(40):
        w = rnd.getrandbits(21)
        before = ctl(dut)
        rd = await frame(dut, MAN | w)
        assert rd & 0x1FFFFF == before, "readback %06x, expected %06x" % (rd, before)
        assert rd >> 21 & 2 == 0, "AGC reported settled in manual mode"
        assert ctl(dut) == w, "word %06x -> macro %06x" % (w, ctl(dut))
    assert str(dut.bidir_PAD.value[5]).lower() not in ("1", "x"), "SDO driven while CS_N is high"

    # a longer frame reads 0 after the 24 bits; a short one restarts at the MSB next time
    w = ctl(dut)
    rd = await frame(dut, MAN | w, bits=32)
    assert rd & 0x1FFFFFFF == w << 8, "32-bit readback %08x" % rd
    rd = await frame(dut, (MAN | w) >> 12, bits=12)
    assert rd & 0x1FF == w >> 12, "12-bit readback %03x" % rd

    # no update before CS_N rises, then the last 24 bits count
    await frame(dut, MAN | 0x00ABCD)
    rd = await frame(dut, MAN | 0x012345, raise_cs=False)
    assert rd & 0x1FFFFF == 0x0ABCD, "readback %06x" % rd
    assert ctl(dut) == 0x0ABCD
    dut.input_PAD.value = 0b10
    await Timer(2 * T, "ns")
    assert ctl(dut) == 0x12345

    # automatic part after a reset: MAG bits 0 -> the gain climbs to index 9 (codes 333), the control voltage is in
    # the window -> band 0, and the RC search stops at code 9 (field 9 XOR 6 = 15)
    await reset(dut)
    await Timer(22 * TICK, "ns")
    rd = await frame(dut, 0x008000)
    assert rd == 0xFE803F, "automatic values after reset: readback %06x" % rd
    assert ctl(dut) == 0x1E803F, "macro inputs %06x" % ctl(dut)
    # MAG bits 1 and VC_HI: gain down to index 0, band up to 3, then ICP2
    await frame(dut, 0x002A00)
    await Timer(14 * TICK, "ns")
    rd = await frame(dut, 0x002A00)
    assert rd == 0x7F2AC0, "MAG high, VC_HI: readback %06x" % rd
    assert ctl(dut) == 0x1F2AC0, "macro inputs %06x" % ctl(dut)
    # MAG bits 0 and VC_LO: gain up again, band down to 0, ICP2 off
    await frame(dut, 0x004000)
    await Timer(14 * TICK, "ns")
    rd = await frame(dut, 0x004000)
    assert rd == 0x7E403F, "MAG low, VC_LO: readback %06x" % rd
    # manual capacitor code while the rest stays automatic; back to automatic the search runs again
    await frame(dut, 0x204000 | (3 ^ 6) << 17)
    assert ctl(dut) >> 17 == 3 ^ 6 and ctl(dut) & 0xFF == 0x3F, "macro inputs %06x" % ctl(dut)
    await Timer(3 * TICK, "ns")
    rd = await frame(dut, 0x008000)
    assert rd >> 17 == 0b0100000 | (3 ^ 6), "manual RC code: readback %06x" % rd
    await Timer(22 * TICK, "ns")
    rd = await frame(dut, 0x008000)
    assert rd == 0xFE803F, "automatic again: readback %06x" % rd

    # reset in operation
    await reset(dut)
    dut._log.info("SPI and automatic adjustment test passed (%s)" % ("gate level" if gl else "RTL"))


def runner():
    proj = Path(__file__).resolve().parent
    defines = {f"SLOT_{slot.upper()}": True, f"PDK_{pdk.replace('-', '_')}": True, f"SCL_{scl}": True,
               f"PAD_{pad}": True, f"SRAM_{sram}": True}
    sources = []
    if gl:
        sources.append(Path(pdk_root) / pdk / "libs.ref" / scl / "verilog" / f"{scl}.v")
        sources.append(Path(pdk_root) / pdk / "libs.ref" / scl / "verilog" / "primitives.v")
        sources.append(proj / ".." / os.getenv("FINAL", "final") / "pnl/chip_top.pnl.v")   # FINAL=final_v2: the v2 run (final/ still holds the v1 tape-out)
        defines.update({"FUNCTIONAL": True, "USE_POWER_PINS": True})
    else:
        sources += [proj / "../src/chip_top.sv", proj / "../src/chip_core.sv"]
    sources += [proj / "gnss_afe_analog_model.v",
                Path(pdk_root) / pdk / f"libs.ref/{pad}/verilog/{pad}.v",
                Path(pdk_root) / pdk / f"libs.ref/{sram}/verilog/{sram}__sram512x8m8wm1.v"]
    sources += [proj / f"../ip/{ip}/vh/{ip}.v" for ip in ("gf180mcu_gnss_io", "gf180mcu_ws_ip__logo", "gf180mcu_ws_ip__marker",
                "gf180mcu_ws_ip__qrcode_id", "gf180mcu_ws_ip__shuttle_id", "gf180mcu_ws_ip__project_id")
                if (proj / f"../ip/{ip}/vh/{ip}.v").exists()]
    r = get_runner(os.getenv("SIM", "icarus"))
    r.build(sources=sources, hdl_toplevel="chip_top", defines=defines, always=True,
            includes=[proj / "../src/"], build_dir="sim_build_spi" + ("_gl" if gl else ""), waves=False)
    r.test(hdl_toplevel="chip_top", test_module="gnss_spi_tb", build_dir="sim_build_spi" + ("_gl" if gl else ""))


if __name__ == "__main__":
    runner()
