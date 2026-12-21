// SPDX-FileCopyrightText: © 2026 GNSS AFE Authors
// SPDX-License-Identifier: Apache-2.0
//
// GNSS AFE (GPS L1 C/A + Galileo E1) - digital core for the wafer.space gf180mcu template.
//
//   * SPI control word (standard cells): 24-bit frame, mode 0, MSB first; bit i of the frame lands in sr[i]
//     (sr[0] = last bit sent).  On the rising edge of CS_N the frame is copied to ctl.  Reset (rst_n pad): 24'h008000.
//       ctl[5:0]   IG1A IG1B IG2A IG2B IG3A IG3B   IF gain codes (used while ctl[22] = 1)
//       ctl[7:6]   B0 B1                           VCO band      (used while ctl[23] = 1)
//       ctl[15:8]  AFC0..7                         AFC DAC (reset: mid scale)
//       ctl[16]    ICP2                            charge pump x 2 (used while ctl[23] = 1)
//       ctl[20:17] capacitor code of the IF filter XOR 6 (0 = nominal; used while ctl[21] = 1)
//       ctl[21]    1 = filter capacitor code from ctl[20:17], 0 = RC calibration (automatic)
//       ctl[22]    1 = IF gain from ctl[5:0],                 0 = AGC (automatic)
//       ctl[23]    1 = VCO band / ICP2 from ctl[7:6], ctl[16], 0 = selected from the control voltage (automatic)
//     After reset everything is automatic.
//   * Automatic adjustments, clocked by the ADC clock of the macro (CLKOUT, 16.368 MHz), one step per tick
//     (16383 clock periods = 1.0009 ms, from a 14-bit LFSR so that the logic has no activity at a fixed fraction of fs):
//       AGC      counts the MAG bits of I and Q during a tick; below 19.5 % the gain index goes up one step, above
//                46.9 % down one step (target 33 %; the window of 5.1 dB is wider than the largest gain step).
//                Gain index 0..9 -> codes (G1, G2, G3) = 000 100 200 300 310 320 330 331 332 333.
//       VCO      VC_HI / VC_LO of the macro (control voltage above 0.712 VDD / below 0.27 VDD), the same in two
//                ticks in a row: HI -> next band, or ICP2 = 1 in band 3; LO -> band before.  ICP2 = 0 when not HI.
//       RC       8 ticks after the last band change: search of the smallest replica code whose comparison gives
//                CAL_OUT = 0 (one measurement per tick: CALT = code at the tick, CAL_EN 4 periods later, CAL_CK
//                8 periods after CAL_EN, both low again 4 periods later, result taken 2 after that).  Then every 2^TRK_W ticks the code in
//                use and the one below are measured; 4 equal results in a row move the code by one.
//   * SPI readback (SDO): while CS_N is low, SDO shifts out, MSB first, the values in use:
//       [5:0] gain codes, [7:6] band, [15:8] AFC, [16] ICP2, [20:17] capacitor code XOR 6,
//       [21] RC calibration done, [22] AGC settled (no step at the last tick), [23] VCO control voltage in the window.
//     The automatic values are held from 2 ADC clock periods after CS_N falls (keep CS_N low for 150 ns before the
//     first SCLK edge).  SDO changes on the falling edge of SCLK (sample it on the rising edge, mode 0) and is
//     high-Z (pad pull-down) while CS_N is high.
//   * gnss_afe_analog: the analog hard macro (LNA, mixers, VCO/PLL, IF chains, ADCs, AFC DAC, RC replica,
//     window comparators).
//
// Pad usage (the 56 pads stay at the bond positions of the slot template; chip_top.sv, slot yaml)
//   clk_PAD        SCLK
//   input_PAD[0]   SDI          input_PAD[1]  CS_N
//   bidir_PAD[0]   I_SIGN       bidir_PAD[1]  I_MAG
//   bidir_PAD[2]   Q_SIGN       bidir_PAD[3]  Q_MAG
//                  the outputs of the macro as they are: with the complex band-pass filter of v2 the
//                  GNSS signal is at +fIF in I + jQ (the image side is the one the filter rejects).
//   bidir_PAD[4]   CLKOUT (16.368 MHz)
//   bidir_PAD[5]   SDO (SPI readback, driven while CS_N is low)
//   rf_PAD         RFIN (50 ohm) in the analog pad block: VDDV | VSS VDDA VSS RF VSS (G-S-G)
//   analog_PAD[2]  VCTRL monitor (10 kohm on-chip series resistor)
//   analog_PAD[1]  AFCOUT (TCXO pull)     analog_PAD[0] REFIN (TCXO 16.368 MHz, AC coupled)
//   nc_PAD[28:0]   unused pads (analog pad cells without a core connection; chip_top.sv)

`default_nettype none

module chip_core #(
    parameter NUM_INPUT_PADS,
    parameter NUM_BIDIR_PADS,
    parameter NUM_ANALOG_PADS,
    parameter TRK_W = 8    // RC tracking: one pair of measurements every 2^TRK_W ticks
    )(
    `ifdef USE_POWER_PINS
    inout  wire VDD,
    inout  wire VSS,
    inout  wire VDDA,      // analog supply (VDDA pads)
    inout  wire VDDV,      // VCO supply (VDDV pad)
    `endif

    input  wire clk,       // SCLK
    input  wire rst_n,     // reset (active low)

    input  wire [NUM_INPUT_PADS-1:0] input_in,
    output wire [NUM_INPUT_PADS-1:0] input_pu,
    output wire [NUM_INPUT_PADS-1:0] input_pd,

    input  wire [NUM_BIDIR_PADS-1:0] bidir_in,
    output wire [NUM_BIDIR_PADS-1:0] bidir_out,
    output wire [NUM_BIDIR_PADS-1:0] bidir_oe,
    output wire [NUM_BIDIR_PADS-1:0] bidir_cs,
    output wire [NUM_BIDIR_PADS-1:0] bidir_sl,
    output wire [NUM_BIDIR_PADS-1:0] bidir_ie,
    output wire [NUM_BIDIR_PADS-1:0] bidir_pu,
    output wire [NUM_BIDIR_PADS-1:0] bidir_pd,

    inout  wire [NUM_ANALOG_PADS-1:0] analog,
    inout  wire rfin                       // RF input (analog pad block)
);

    // ------------------------------------------------------------ pads
    // inputs: CS_N pulled up so that an open pin keeps the registers latched
    assign input_pu = 2'b10;
    assign input_pd = 2'b00;

    // bidir[4:0] are outputs, bidir[5] is SDO (driven while CS_N is low)
    localparam NOUT = 5;
    wire sdo, sdo_oe;
    assign bidir_oe = {{(NUM_BIDIR_PADS-NOUT-1){1'b0}}, sdo_oe, {NOUT{1'b1}}};
    assign bidir_cs = '0;
    assign bidir_sl = {{(NUM_BIDIR_PADS-NOUT-1){1'b0}}, {(NOUT+1){1'b1}}};   // outputs with slow slew (less ground bounce)
    // SDO pad: input buffer off and pull-down always on (constants, so that only OE follows CS_N)
    assign bidir_ie = {{(NUM_BIDIR_PADS-NOUT-1){1'b1}}, {(NOUT+1){1'b0}}};
    assign bidir_pu = '0;
    assign bidir_pd = {{(NUM_BIDIR_PADS-NOUT){1'b1}}, {NOUT{1'b0}}};

    logic _unused;
    assign _unused = &{bidir_in};

    wire sdi  = input_in[0];
    wire cs_n = input_in[1];

    // ------------------------------------------------------------ SPI registers
    logic [23:0] sr;          // shift stages
    logic [23:0] ctl;         // control word (see the header)

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n)
            sr <= '0;
        else if (!cs_n)
            sr <= {sr[22:0], sdi};
    end

    always_ff @(posedge cs_n or negedge rst_n) begin
        if (!rst_n)
            ctl <= 24'h00_8000;   // AFC7 = 1, everything automatic
        else
            ctl <= sr;
    end

    wire man_rc  = ctl[21];
    wire man_agc = ctl[22];
    wire man_vco = ctl[23];

    // ------------------------------------------------------------ macro signals
    wire i_sign, i_mag, q_sign, q_mag, clkout;
    wire cal_out, vc_hi;
    // VC_LO runs 1.2 mm on Metal3 in the macro, and at the Metal3 step KLayout finds no diode on it, only the gate of the
    // first cell here (ANT.16_ii_ANT.4: ratio 2188 > 400 with a gate of 0.6 um2).  So the net ends at one large gate (inv_8,
    // kept by RSZ_DONT_TOUCH_* in config.yaml).  Antenna diode cells instantiated here did not work: with them repair_design
    // after global placement ends with signal 11 (OpenROAD 2026-02-17).
    wire vc_lo_m, vc_lo_n;
`ifdef SYNTHESIS
    (* keep *) gf180mcu_fd_sc_mcu7t5v0__inv_8 u_vc_lo_in (.I(vc_lo_m), .ZN(vc_lo_n));
`else
    assign vc_lo_n = ~vc_lo_m;
`endif
    wire vc_lo = ~vc_lo_n;
    wire fs = clkout;         // clock of the automatic adjustments

    // reset released synchronously to fs
    logic [1:0] frst;
    always_ff @(posedge fs or negedge rst_n) begin
        if (!rst_n) frst <= '0;
        else        frst <= {frst[0], 1'b1};
    end
    wire frst_n = frst[1];

    // synchronizers into the fs domain
    logic [6:0] sy0, sy1;
    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n) begin
            sy0 <= '0; sy1 <= '0;
        end else begin
            sy0 <= {cs_n, man_vco, man_agc, man_rc, cal_out, vc_lo, vc_hi};
            sy1 <= sy0;
        end
    end
    wire hi_s = sy1[0], lo_s = sy1[1], calo_s = sy1[2];
    wire man_rc_s = sy1[3], man_agc_s = sy1[4], man_vco_s = sy1[5], csn_s = sy1[6];

    // ------------------------------------------------------------ tick (16383 periods) and the phase after it
    logic [13:0] lfsr;        // x^14 + x^13 + x^12 + x^2 + 1
    logic [4:0]  ph;          // 1 .. 31 after a tick, then 0
    wire         tick = (lfsr == 14'h0001);

    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n) begin
            lfsr <= 14'h0002;
            ph   <= '0;
        end else begin
            lfsr <= {lfsr[12:0], lfsr[13] ^ lfsr[12] ^ lfsr[11] ^ lfsr[1]};
            if (tick)         ph <= 5'd1;
            else if (ph != 0) ph <= ph + 5'd1;
        end
    end

    // ------------------------------------------------------------ AGC
    localparam logic [15:0] AGC_UP = 16'd6400;     // 19.5 % of 2 x 16383
    localparam logic [15:0] AGC_DN = 16'd15360;    // 46.9 %
    logic [1:0]  mag_n;       // MAG bits taken in the middle of the ADC period
    logic [15:0] acc;
    logic [3:0]  gi;          // gain index 0 .. 9
    logic        agc_ok;

    always_ff @(negedge fs) mag_n <= {q_mag, i_mag};

    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n) begin
            acc <= '0; gi <= 4'd3; agc_ok <= 1'b0;
        end else if (tick) begin
            acc <= '0;
            if (man_agc_s)
                agc_ok <= 1'b0;
            else if (acc < AGC_UP && gi != 4'd9) begin
                gi <= gi + 4'd1; agc_ok <= 1'b0;
            end else if (acc > AGC_DN && gi != 4'd0) begin
                gi <= gi - 4'd1; agc_ok <= 1'b0;
            end else
                agc_ok <= 1'b1;
        end else
            acc <= acc + {14'd0, mag_n[0]} + {14'd0, mag_n[1]};
    end

    logic [5:0] g_auto;       // {IG3B, IG3A, IG2B, IG2A, IG1B, IG1A}
    always_comb begin
        case (gi)
            4'd0:    g_auto = 6'b00_00_00;
            4'd1:    g_auto = 6'b00_00_01;
            4'd2:    g_auto = 6'b00_00_10;
            4'd3:    g_auto = 6'b00_00_11;
            4'd4:    g_auto = 6'b00_01_11;
            4'd5:    g_auto = 6'b00_10_11;
            4'd6:    g_auto = 6'b00_11_11;
            4'd7:    g_auto = 6'b01_11_11;
            4'd8:    g_auto = 6'b10_11_11;
            default: g_auto = 6'b11_11_11;
        endcase
    end

    // ------------------------------------------------------------ VCO band and charge pump
    logic [1:0] band;
    logic       icp, hi_d, lo_d, inwin;
    logic [2:0] quiet;        // ticks since the last band change (stops at 7)
    wire        vco_ok = (quiet == 3'd7);

    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n) begin
            band <= '0; icp <= 1'b0; hi_d <= 1'b0; lo_d <= 1'b0; inwin <= 1'b0; quiet <= '0;
        end else if (tick) begin
            hi_d  <= hi_s;
            lo_d  <= lo_s;
            inwin <= ~(hi_s | lo_s | hi_d | lo_d);
            if (!vco_ok) quiet <= quiet + 3'd1;
            if (!man_vco_s) begin
                if (hi_s && hi_d) begin
                    hi_d <= 1'b0;                       // two new ticks before the next step
                    if (band != 2'd3) begin
                        band <= band + 2'd1; quiet <= '0;
                    end else
                        icp <= 1'b1;
                end else if (lo_s && lo_d) begin
                    lo_d <= 1'b0;
                    if (band != 2'd0) begin
                        band <= band - 2'd1; quiet <= '0;
                    end
                end
                if (!hi_s && !hi_d) icp <= 1'b0;
            end
        end
    end

    // ------------------------------------------------------------ RC calibration
    logic [3:0]       rc_code;      // capacitor code of the filter
    logic [3:0]       cal_t;        // capacitor code of the replica
    logic             cal_en, cal_ck, rc_done;
    logic             busy;         // a measurement is running in this tick
    logic             second;       // tracking: the measurement one code below
    logic             m_hi;         // tracking: result at the code in use
    logic [TRK_W-1:0] trk;
    logic [1:0]       want_l;       // last tracking result: 0 none, 1 up, 2 down
    logic [1:0]       rep;

    wire [1:0] want = m_hi ? 2'd1 : (rc_code != 4'd0 && !calo_s) ? 2'd2 : 2'd0;

    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n) begin
            rc_code <= 4'd6; cal_t <= '0; cal_en <= 1'b0; cal_ck <= 1'b0; rc_done <= 1'b0;
            busy <= 1'b0; second <= 1'b0; m_hi <= 1'b0; trk <= '0; want_l <= '0; rep <= '0;
        end else if (man_rc_s) begin
            cal_t <= '0; cal_en <= 1'b0; cal_ck <= 1'b0; rc_done <= 1'b0;      // the search starts again afterwards
            busy <= 1'b0; second <= 1'b0; trk <= '0; want_l <= '0; rep <= '0;
        end else if (tick) begin
            if (!rc_done) begin
                busy <= vco_ok;
            end else begin
                trk <= trk + 1'b1;
                if (trk == '0 && vco_ok) begin
                    busy <= 1'b1; second <= 1'b0; cal_t <= rc_code;
                end else if (second) begin
                    busy <= 1'b1; cal_t <= (rc_code != 4'd0) ? rc_code - 4'd1 : 4'd0;
                end
            end
        end else if (busy) begin
            if (ph == 5'd4)  cal_en <= 1'b1;
            if (ph == 5'd12) cal_ck <= 1'b1;
            if (ph == 5'd16) begin cal_en <= 1'b0; cal_ck <= 1'b0; end      // the comparator keeps its result
            if (ph == 5'd18) begin
                busy <= 1'b0;
                if (!rc_done) begin                       // search: the smallest code with CAL_OUT = 0
                    if (!calo_s || cal_t == 4'd15) begin
                        rc_code <= cal_t; rc_done <= 1'b1; trk <= '0;
                    end else
                        cal_t <= cal_t + 4'd1;
                end else if (!second) begin               // tracking, code in use
                    m_hi <= calo_s; second <= 1'b1;
                end else begin                            // tracking, one code below
                    second <= 1'b0;
                    if (want == 2'd0 || want != want_l) begin
                        want_l <= want; rep <= '0;
                    end else if (rep != 2'd2)
                        rep <= rep + 2'd1;
                    else begin
                        want_l <= '0; rep <= '0;
                        if (want == 2'd1 && rc_code != 4'd15) rc_code <= rc_code + 4'd1;
                        if (want == 2'd2)                     rc_code <= rc_code - 4'd1;
                    end
                end
            end
        end
    end

    // ------------------------------------------------------------ values in use
    wire [5:0] g_use   = man_agc ? ctl[5:0]   : g_auto;
    wire [1:0] b_use   = man_vco ? ctl[7:6]   : band;
    wire       icp_use = man_vco ? ctl[16]    : icp;
    wire [3:0] rc_use  = man_rc  ? (ctl[20:17] ^ 4'd6) : rc_code;

    // ------------------------------------------------------------ readback
    // the automatic values are copied while CS_N is high and held during a frame
    logic [15:0] snap;        // inwin, agc_ok, rc_done, rc_code, icp, band, g_auto
    always_ff @(posedge fs or negedge frst_n) begin
        if (!frst_n)
            snap <= {3'b000, 4'd6, 1'b0, 2'b00, 6'b00_00_11};
        else if (csn_s)
            snap <= {inwin, agc_ok, rc_done, rc_code, icp, band, g_auto};
    end

    wire [23:0] rd = {snap[15:13],
                      (man_rc  ? (ctl[20:17] ^ 4'd6) : snap[12:9]) ^ 4'd6,
                      man_vco ? ctl[16]  : snap[8],
                      ctl[15:8],
                      man_vco ? ctl[7:6] : snap[7:6],
                      man_agc ? ctl[5:0] : snap[5:0]};

    // bit counter cleared while CS_N is high, advanced on the falling edge of SCLK
    logic [4:0]  cnt;
    wire         cnt_rst_n = rst_n & ~cs_n;

    always_ff @(negedge clk or negedge cnt_rst_n) begin
        if (!cnt_rst_n)
            cnt <= '0;
        else if (cnt != 5'd24)
            cnt <= cnt + 5'd1;
    end

    assign sdo    = (cnt < 5'd24) ? rd[5'd23 - cnt] : 1'b0;
    assign sdo_oe = ~cs_n;

    // ------------------------------------------------------------ analog macro
    gnss_afe_analog i_afe (
        `ifdef USE_POWER_PINS
        .VDDA   (VDDA),
        .VDDV   (VDDV),
        .VSS    (VSS),
        `endif
        .RFIN   (rfin),
        .REFIN  (analog[0]),
        .IG1A   (g_use[0]), .IG1B (g_use[1]),
        .IG2A   (g_use[2]), .IG2B (g_use[3]),
        .IG3A   (g_use[4]), .IG3B (g_use[5]),
        .B0     (b_use[0]), .B1   (b_use[1]),
        .AFC0   (ctl[8]),  .AFC1 (ctl[9]),  .AFC2 (ctl[10]), .AFC3 (ctl[11]),
        .AFC4   (ctl[12]), .AFC5 (ctl[13]), .AFC6 (ctl[14]), .AFC7 (ctl[15]),
        .ICP2   (icp_use),
        .RCT0   (rc_use[0]), .RCT1 (rc_use[1]), .RCT2 (rc_use[2]), .RCT3 (rc_use[3]),
        .CAL_EN (cal_en),  .CAL_CK (cal_ck),
        .CALT0  (cal_t[0]), .CALT1 (cal_t[1]), .CALT2 (cal_t[2]), .CALT3 (cal_t[3]),
        .CAL_OUT(cal_out),
        .VC_HI  (vc_hi),   .VC_LO  (vc_lo_m),
        .I_SIGN (i_sign),
        .I_MAG  (i_mag),
        .Q_SIGN (q_sign),
        .Q_MAG  (q_mag),
        .CLKOUT (clkout),
        .AFCOUT (analog[1]),
        .VCTRL  (analog[2])
    );

    assign bidir_out = {{(NUM_BIDIR_PADS-NOUT-1){1'b0}}, sdo, clkout, q_mag, q_sign, i_mag, i_sign};

endmodule

`default_nettype wire
