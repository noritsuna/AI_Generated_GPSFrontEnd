// Simulation-only stand-in for the analog hard macro (the real one is a black box).
//   CLKOUT            free-running 16.368 MHz clock (the automatic adjustments of chip_core run on it)
//   I_SIGN = AFC0, I_MAG = AFC1, Q_SIGN = AFC2, Q_MAG = AFC3   (pad wiring; the MAG bits also steer the AGC)
//   VC_HI = AFC5, VC_LO = AFC6                                  (steer the VCO band selection)
//   CAL_OUT           1 when the replica code CALT is below 9, taken at the rising edge of CAL_CK while CAL_EN = 1
`timescale 1ns/1ps
`default_nettype none
module gnss_afe_analog (
    `ifdef USE_POWER_PINS
    inout  wire VDDA,
    inout  wire VDDV,
    inout  wire VSS,
    `endif
    inout  wire RFIN,
    inout  wire REFIN,
    input  wire IG1A, input wire IG1B, input wire IG2A, input wire IG2B,
    input  wire IG3A, input wire IG3B, input wire B0, input wire B1,
    input  wire AFC0, input wire AFC1, input wire AFC2, input wire AFC3,
    input  wire AFC4, input wire AFC5, input wire AFC6, input wire AFC7,
    input  wire ICP2,
    input  wire RCT0, input wire RCT1, input wire RCT2, input wire RCT3,       // capacitor code of the IF filter
    input  wire CAL_EN, input wire CAL_CK,                                     // RC calibration replica
    input  wire CALT0, input wire CALT1, input wire CALT2, input wire CALT3,   // its capacitor code
    output wire CAL_OUT,                                                       // 1 = RC too small at this code
    output wire VC_HI, output wire VC_LO,                                      // VCO control voltage above / below the window
    output wire I_SIGN,
    output wire I_MAG,
    output wire Q_SIGN,
    output wire Q_MAG,
    output wire CLKOUT,
    inout  wire AFCOUT,
    inout  wire VCTRL
);
    assign I_SIGN = AFC0;
    assign I_MAG  = AFC1;
    assign Q_SIGN = AFC2;
    assign Q_MAG  = AFC3;
    reg ck = 1'b0;
    always #30.548 ck = ~ck;
    assign CLKOUT = ck;
    assign VC_HI  = AFC5;
    assign VC_LO  = AFC6;
    reg cal = 1'b0;
    always @(posedge CAL_CK) if (CAL_EN) cal <= ({CALT3, CALT2, CALT1, CALT0} < 4'd9);
    assign CAL_OUT = cal;
endmodule
`default_nettype wire
