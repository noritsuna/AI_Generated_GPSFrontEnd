// RTL test of chip_core (v2): SPI word and readback, AGC, VCO band selection, RC calibration.
// The analog macro is a behavioural model:  MAG duty from the gain codes and the input level `sig0`,
// VC_HI / VC_LO from a table control voltage against band (`vt`), CAL_OUT = 1 while the replica code is below `ideal`.
// run: scripts/v2/rtl_sim.sh
`timescale 1ns/1ps
module tb;
  reg clk = 0, rst_n = 1;
  reg [3:0] inp = 4'b0010;      // input[1] = CS_N high
  wire [37:0] bout;
  wire [3:0] ana;
  integer err = 0;
  chip_core #(.NUM_INPUT_PADS(4), .NUM_BIDIR_PADS(38), .NUM_ANALOG_PADS(4), .TRK_W(3)) dut (
    .clk(clk), .rst_n(rst_n), .input_in(inp), .input_pu(), .input_pd(),
    .bidir_in(38'b0), .bidir_out(bout), .bidir_oe(), .bidir_cs(), .bidir_sl(), .bidir_ie(), .bidir_pu(), .bidir_pd(),
    .analog(ana), .rfin());
  reg [23:0] rb;
  task frame(input [23:0] w); integer k; begin
    inp[1] = 0; #200;
    for (k = 23; k >= 0; k = k - 1) begin inp[0] = w[k]; #50 clk = 1; rb[k] = bout[5]; #50 clk = 0; end
    #50 inp[1] = 1; #100;
  end endtask
  task ticks(input integer n); begin repeat (n) @(posedge dut.tick); @(negedge dut.fs); end endtask
  task chk(input [255:0] what, input integer got, input integer exp); begin
    if (got !== exp) begin err = err + 1; $display("  FAIL %0s: %0d, expected %0d", what, got, exp); end
    else $display("  ok   %0s = %0d", what, got);
  end endtask
  task show(input [255:0] what); begin
    $display("%0s: band %0d icp %b inwin %b | gain index %0d codes %b%b %b%b %b%b MAG duty %0.1f %% agc_ok %b | rc code %0d done %b",
      what, dut.b_use, dut.icp_use, dut.inwin, dut.gi, dut.g_use[1], dut.g_use[0], dut.g_use[3], dut.g_use[2], dut.g_use[5], dut.g_use[4],
      100.0 * dut.i_afe.duty, dut.agc_ok, dut.rc_use, dut.rc_done);
  end endtask
  integer n, c0;
  initial begin
    // ---- reset, TT: band 0 is in the window, RC code 6 is 4 below the ideal one of this "chip"
    dut.i_afe.sig0 = 0.18; dut.i_afe.ideal = 10;
    dut.i_afe.vt[0] = 2.20; dut.i_afe.vt[1] = 1.95; dut.i_afe.vt[2] = 1.50; dut.i_afe.vt[3] = 1.45;
    inp[1] = 0; #10 inp[1] = 1;        // one edge of CS_N so that the simulator sees the reset of the readback counter
    #50 rst_n = 0; #100 rst_n = 1;
    $display("after reset: ctl %06h, gain codes %b, band %0d, rc %0d", dut.ctl, dut.g_use, dut.b_use, dut.rc_use);
    chk("ctl after reset", dut.ctl, 24'h008000); chk("rc code after reset", dut.rc_use, 6);
    @(posedge dut.tick); c0 = 0; @(posedge dut.fs); #1;
    while (!dut.tick) begin c0 = c0 + 1; @(posedge dut.fs); #1; end
    chk("clock periods per tick", c0 + 1, 16383);
    ticks(30); show("TT, 31 ticks");
    chk("band", dut.b_use, 0); chk("in window", dut.inwin, 1); chk("rc code", dut.rc_use, 10); chk("rc done", dut.rc_done, 1);
    chk("agc settled", dut.agc_ok, 1);
    if (dut.i_afe.duty < 0.195 || dut.i_afe.duty > 0.469) begin err = err + 1; $display("  FAIL duty outside the window"); end
    frame(24'h008000);
    $display("  readback %06h", rb);
    chk("readback", rb, {1'b1, 1'b1, 1'b1, 4'd10 ^ 4'd6, 1'b0, 8'h80, 2'd0, dut.g_use});
    // ---- signal 12 dB stronger / 20 dB weaker
    dut.i_afe.sig0 = 0.72; ticks(12); show("input + 12 dB");
    chk("agc settled", dut.agc_ok, 1);
    if (dut.i_afe.duty < 0.195 || dut.i_afe.duty > 0.469) begin err = err + 1; $display("  FAIL duty outside the window"); end
    dut.i_afe.sig0 = 0.072; ticks(12); show("input - 20 dB");
    chk("agc settled", dut.agc_ok, 1);
    if (dut.i_afe.duty < 0.195 || dut.i_afe.duty > 0.469) begin err = err + 1; $display("  FAIL duty outside the window"); end
    dut.i_afe.sig0 = 0.001; ticks(12); show("no signal"); chk("gain index at the top", dut.gi, 9);
    dut.i_afe.sig0 = 50; ticks(12); show("overload"); chk("gain index at the bottom", dut.gi, 0);
    dut.i_afe.sig0 = 0.18;
    // ---- slow chip: band 0 and 1 are above the window
    dut.i_afe.vt[0] = 3.20; dut.i_afe.vt[1] = 2.80; dut.i_afe.vt[2] = 2.10; dut.i_afe.vt[3] = 2.00;
    ticks(8); show("SS"); chk("band", dut.b_use, 2); chk("icp", dut.icp_use, 0); chk("in window", dut.inwin, 1);
    // ---- slow, hot, low supply: even band 3 is above the window -> ICP2
    dut.i_afe.vt[2] = 2.65; dut.i_afe.vt[3] = 2.46;
    ticks(8); show("SS hot"); chk("band", dut.b_use, 3); chk("icp", dut.icp_use, 1); chk("in window", dut.inwin, 0);
    // ---- fast chip: bands 3..1 are below the window
    dut.i_afe.vt[0] = 1.20; dut.i_afe.vt[1] = 0.80; dut.i_afe.vt[2] = 0.60; dut.i_afe.vt[3] = 0.50;
    ticks(12); show("FF"); chk("band", dut.b_use, 0); chk("icp", dut.icp_use, 0); chk("in window", dut.inwin, 1);
    // ---- RC tracking: the ideal code moves by one (temperature); 4 pairs of measurements, one pair every 8 ticks
    ticks(10);
    dut.i_afe.ideal = 11; ticks(48); show("ideal code 11"); chk("rc code", dut.rc_use, 11);
    dut.i_afe.ideal = 9;  ticks(48); show("ideal code 9, 48 ticks"); chk("rc code", dut.rc_use, 10);
    ticks(40); show("ideal code 9, 88 ticks"); chk("rc code", dut.rc_use, 9);
    n = dut.i_afe.nmeas; ticks(64);
    $display("  measurements in 64 ticks of tracking: %0d (expected 16), timing errors of CAL_EN / CAL_CK: %0d", dut.i_afe.nmeas - n, dut.i_afe.terr);
    chk("measurements in 64 ticks", dut.i_afe.nmeas - n, 16); chk("timing errors", dut.i_afe.terr, 0);
    // ---- manual: gain 2/1/3, band 2, ICP2, capacitor code 3 (field 3 ^ 6 = 5), AFC 0x5A
    frame({3'b111, 4'd5, 1'b1, 8'h5A, 2'd2, 6'b11_01_10});
    ticks(3); show("manual");
    chk("gain codes", dut.g_use, 6'b11_01_10); chk("band", dut.b_use, 2); chk("icp", dut.icp_use, 1); chk("rc code", dut.rc_use, 3);
    chk("AFC", {dut.i_afe.AFC7, dut.i_afe.AFC6, dut.i_afe.AFC5, dut.i_afe.AFC4, dut.i_afe.AFC3, dut.i_afe.AFC2, dut.i_afe.AFC1, dut.i_afe.AFC0}, 8'h5A);
    n = dut.i_afe.nmeas; ticks(20); chk("measurements while manual", dut.i_afe.nmeas - n, 0);
    frame(24'h008000);
    $display("  readback %06h", rb);
    chk("readback (manual values)", rb & 24'h1FFFFF, {3'b000, 4'd5, 1'b1, 8'h5A, 2'd2, 6'b11_01_10});
    // ---- only the gain manual
    frame({3'b010, 4'd0, 1'b0, 8'h80, 2'd0, 6'b00_00_00});
    ticks(30); show("gain manual, rest automatic");
    chk("gain codes", dut.g_use, 0); chk("band", dut.b_use, 0); chk("rc code", dut.rc_use, 9); chk("rc done", dut.rc_done, 1);
    // ---- pads
    chk("pads = macro outputs", {bout[0], bout[1], bout[2], bout[3]}, {dut.i_afe.I_SIGN, dut.i_afe.I_MAG, dut.i_afe.Q_SIGN, dut.i_afe.Q_MAG});
    if (err) $display("FAILED: %0d errors", err); else $display("ALL OK");
    $finish;
  end
endmodule

module gnss_afe_analog(inout RFIN, REFIN, input IG1A,IG1B,IG2A,IG2B,IG3A,IG3B,B0,B1,AFC0,AFC1,AFC2,AFC3,AFC4,AFC5,AFC6,AFC7,ICP2,
  RCT0,RCT1,RCT2,RCT3,CAL_EN,CAL_CK,CALT0,CALT1,CALT2,CALT3,
  output reg I_SIGN,I_MAG,Q_SIGN,Q_MAG, output reg CLKOUT, output reg CAL_OUT, VC_HI, VC_LO, inout AFCOUT, VCTRL);
  real sig0, vt[0:3], g, sd, duty, v, ten, tlow;
  integer ideal, seed = 7, xi, xq, nmag = 0, ncyc = 0, nmeas = 0, terr = 0;
  function real gdb(input [1:0] c); gdb = (c == 0) ? 0.0 : (c == 1) ? 3.6 : (c == 2) ? 7.2 : 8.4; endfunction
  initial begin CLKOUT = 0; CAL_OUT = 0; VC_HI = 0; VC_LO = 0; I_SIGN = 0; I_MAG = 0; Q_SIGN = 0; Q_MAG = 0; ten = 0; tlow = 0; duty = 0; end
  always #30.547 CLKOUT = ~CLKOUT;                 // 16.368 MHz
  always @(posedge CLKOUT) begin
    g = gdb({IG1B, IG1A}) + gdb({IG2B, IG2A}) + gdb({IG3B, IG3A});
    sd = sig0 * $pow(10.0, g / 20.0) * 1000.0;     // threshold of MAG = 1000
    xi = $dist_normal(seed, 0, 1000); xq = $dist_normal(seed, 0, 1000);
    #3 I_SIGN = xi > 0; Q_SIGN = xq > 0;
    I_MAG = (xi > 0 ? xi : -xi) * sd > 1.0e6; Q_MAG = (xq > 0 ? xq : -xq) * sd > 1.0e6;
    nmag = nmag + I_MAG + Q_MAG; ncyc = ncyc + 2;
    if (ncyc == 16000) begin duty = 1.0 * nmag / ncyc; nmag = 0; ncyc = 0; end
    v = vt[{B1, B0}];                              // the PLL settles well within a tick
    if (v > 2.35) VC_HI = 1; else if (v < 2.305) VC_HI = 0;
    if (v < 0.90) VC_LO = 1; else if (v > 0.945) VC_LO = 0;
  end
  always @(posedge CAL_EN) begin ten = $realtime; if ($realtime - tlow < 1000.0) terr = terr + 1; end      // reset of the replica: at least 1 us
  always @(negedge CAL_EN) tlow = $realtime;
  always @(posedge CAL_CK) begin
    nmeas = nmeas + 1;
    if (!CAL_EN || $realtime - ten < 8 * 61.094 - 1.0 || $realtime - ten > 8 * 61.094 + 1.0) terr = terr + 1;   // 8 reference periods
    #2 CAL_OUT = {CALT3, CALT2, CALT1, CALT0} < ideal;
  end
  always @(CALT0 or CALT1 or CALT2 or CALT3) if (CAL_EN) terr = terr + 1;                                 // the code must not move during a measurement
endmodule
