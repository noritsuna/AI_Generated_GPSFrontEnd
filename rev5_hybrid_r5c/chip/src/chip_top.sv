// SPDX-FileCopyrightText: © 2025 Project Template Contributors
// SPDX-License-Identifier: Apache-2.0

`default_nettype none

`include "generated_defines.svh"
`include "slot_defines.svh"

`ifdef SRAM_gf180mcu_ocd_ip_sram
`define gf180mcu_xxx_ip_sram__sram512x8m8wm1 gf180mcu_ocd_ip_sram__sram512x8m8wm1
`else
`define gf180mcu_xxx_ip_sram__sram512x8m8wm1 gf180mcu_fd_ip_sram__sram512x8m8wm1
`endif

`ifdef PAD_gf180mcu_ocd_io
`define gf180mcu_xxx_io__vdd gf180mcu_ocd_io__vdd
`define gf180mcu_xxx_io__vss gf180mcu_ocd_io__vss
`define gf180mcu_xxx_io__dvdd gf180mcu_ocd_io__dvdd
`define gf180mcu_xxx_io__dvss gf180mcu_ocd_io__dvss
`define gf180mcu_xxx_io__in_s gf180mcu_ocd_io__in_s
`define gf180mcu_xxx_io__in_c gf180mcu_ocd_io__in_c
`define gf180mcu_xxx_io__bi_24t gf180mcu_ocd_io__bi_24t
`define gf180mcu_xxx_io__asig_5p0 gf180mcu_ocd_io__asig_5p0
`else
`define gf180mcu_xxx_io__vdd gf180mcu_fd_io__dvdd
`define gf180mcu_xxx_io__vss gf180mcu_fd_io__dvss
`define gf180mcu_xxx_io__dvdd gf180mcu_fd_io__dvdd
`define gf180mcu_xxx_io__dvss gf180mcu_fd_io__dvss
`define gf180mcu_xxx_io__in_s gf180mcu_fd_io__in_s
`define gf180mcu_xxx_io__in_c gf180mcu_fd_io__in_c
`define gf180mcu_xxx_io__bi_24t gf180mcu_fd_io__bi_24t
`define gf180mcu_xxx_io__asig_5p0 gf180mcu_fd_io__asig_5p0
`endif

module chip_top #(
    // Power/ground pads for I/O
    parameter NUM_DVDD_PADS = `NUM_DVDD_PADS,
    parameter NUM_DVSS_PADS = `NUM_DVSS_PADS,

    // Power/ground pads for core
    parameter NUM_VDD_PADS = `NUM_VDD_PADS,
    parameter NUM_VSS_PADS = `NUM_VSS_PADS,

    // Signal pads
    parameter NUM_INPUT_PADS = `NUM_INPUT_PADS,
    parameter NUM_BIDIR_PADS = `NUM_BIDIR_PADS,
    parameter NUM_ANALOG_PADS = `NUM_ANALOG_PADS,
    // unused pad positions (the pad frame is fixed: 56 pads at the template's bond positions)
    parameter NUM_NC_PADS = `NUM_NC_PADS
    )(
    `ifdef USE_POWER_PINS
    inout  wire VDD,
    inout  wire VSS,
    inout  wire VDDA,       // isolated analog supply (VDDA pad + VDD ring breaks)
    inout  wire VDDV,       // VCO supply (VDDV pad, its own ring section)
    inout  wire DVDD,
    inout  wire DVSS,
    `endif

    inout  wire clk_PAD,
    inout  wire rst_n_PAD,
    
    inout  wire [NUM_INPUT_PADS-1:0] input_PAD,
    inout  wire [NUM_BIDIR_PADS-1:0] bidir_PAD,
    
    inout  wire [NUM_ANALOG_PADS-1:0] analog_PAD,
    inout  wire rf_PAD,         // GNSS RF input (50 ohm)
    inout  wire [NUM_NC_PADS-1:0] nc_PAD   // unused pads (no connection to the core)
);

    wire clk_PAD2CORE;
    wire rst_n_PAD2CORE;
    
    wire [NUM_INPUT_PADS-1:0] input_PAD2CORE;
    wire [NUM_INPUT_PADS-1:0] input_CORE2PAD_PU;
    wire [NUM_INPUT_PADS-1:0] input_CORE2PAD_PD;

    wire [NUM_BIDIR_PADS-1:0] bidir_PAD2CORE;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_OE;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_CS;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_SL;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_IE;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_PU;
    wire [NUM_BIDIR_PADS-1:0] bidir_CORE2PAD_PD;

    // In the foundry pads, the I/O and
    // core voltage domains are shorted
    `ifdef USE_POWER_PINS
    `ifdef PAD_gf180mcu_fd_io
    assign VDD = DVDD;
    assign VSS = DVSS;
    `endif
    `endif

    // Power/ground pad instances
    generate
    for (genvar i=0; i<NUM_DVDD_PADS; i++) begin : dvdd_pads
        (* keep *)
        `gf180mcu_xxx_io__dvdd pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS)
            `endif
        );
    end
    for (genvar i=0; i<NUM_DVSS_PADS; i++) begin : dvss_pads
        (* keep *)
        `gf180mcu_xxx_io__dvss pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS)
            `endif
        );
    end
    for (genvar i=0; i<NUM_VDD_PADS; i++) begin : vdd_pads
        (* keep *)
        `gf180mcu_xxx_io__vdd pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS)
            `endif
        );
    end
    for (genvar i=0; i<NUM_VSS_PADS; i++) begin : vss_pads
        (* keep *)
        `gf180mcu_xxx_io__vss pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS)
            `endif
        );
    end
    endgenerate

    // Signal IO pad instances

    // Schmitt trigger
    `gf180mcu_xxx_io__in_s clk_pad (
        `ifdef USE_POWER_PINS
        .DVDD   (DVDD),
        .DVSS   (DVSS),
        .VDD    (VDD),
        .VSS    (VSS),
        `endif
    
        .Y      (clk_PAD2CORE),
        .PAD    (clk_PAD),
        
        .PU     (1'b0),
        .PD     (1'b0)
    );
    
    // Normal input
    `gf180mcu_xxx_io__in_c rst_n_pad (
        `ifdef USE_POWER_PINS
        .DVDD   (DVDD),
        .DVSS   (DVSS),
        .VDD    (VDD),
        .VSS    (VSS),
        `endif
    
        .Y      (rst_n_PAD2CORE),
        .PAD    (rst_n_PAD),
        
        .PU     (1'b0),
        .PD     (1'b0)
    );

    generate
    for (genvar i=0; i<NUM_INPUT_PADS; i++) begin : inputs
        (* keep *)
        `gf180mcu_xxx_io__in_c pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS),
            `endif
        
            .Y      (input_PAD2CORE[i]),
            .PAD    (input_PAD[i]),
            
            .PU     (input_CORE2PAD_PU[i]),
            .PD     (input_CORE2PAD_PD[i])
        );
    end
    endgenerate

    generate
    for (genvar i=0; i<NUM_BIDIR_PADS; i++) begin : bidir
        (* keep *)
        `gf180mcu_xxx_io__bi_24t pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS),
            `endif
        
            .A      (bidir_CORE2PAD[i]),
            .OE     (bidir_CORE2PAD_OE[i]),
            .Y      (bidir_PAD2CORE[i]),
            .PAD    (bidir_PAD[i]),
            
            .CS     (bidir_CORE2PAD_CS[i]),
            .SL     (bidir_CORE2PAD_SL[i]),
            .IE     (bidir_CORE2PAD_IE[i]),

            .PU     (bidir_CORE2PAD_PU[i]),
            .PD     (bidir_CORE2PAD_PD[i])
        );
    end
    endgenerate

    // P1-3: All 3 analog signal pads (REFIN, AFCOUT, VCTRL) are placed inside the isolated
    // analog pad blocks below (afe_aux_pad & afe_rf_pad) so their ESD diodes connect to clean
    // VDDV (REFIN, VCTRL) and VDDA (AFCOUT) instead of noisy digital DVDD.
    // Keep NUM_ANALOG_PADS parameter and analog_PAD[2:0] port identical for full testbench compatibility.

    // Unused pad positions: the bond pads stay where the template has them (default bonding
    // setup); analog pads need no core-side tie cells (the analog macro covers the core beside
    // the east / west pads), their pad pins are not connected to the core
    generate
    for (genvar i=0; i<NUM_NC_PADS; i++) begin : nc
        (* keep *)
        `gf180mcu_xxx_io__asig_5p0 pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS),
            `endif
            .ASIG5V (nc_PAD[i])
        );
    end
    endgenerate

`ifdef SLOT_0P5X1
    // Slot 0p5x1: one analog pad block covers the whole north side (8 pads on the 138 um template pitch):
    // REFIN AFCOUT VDDV VSS [break] (COB VDD pad, cut off) [break] VDDA RF VSS (ESD of REFIN / AFCOUT to VDDV, of RF to VDDA).
    // fill10_noVDD cuts the DVDD and VDD rings at
    // the two ends of the block (brk_w / brk_e, placed by librelane/pad_cfg.tcl).
    (* keep *)
    fill10_noVDD brk_w (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    fill10_noVDD brk_e (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    // COB supply rails (VDD_IO_x / VDD_CORE_x / PWR_AUX_x of the wafer.space COB board) are not used: their pads keep
    // the foundry dvdd cell at the template position but are cut off the DVDD / VDD ring by a fill10_noVDD on each
    // side.  cob_vdd[*] / cob_vdd_n are the isolated ring pieces (bond pad only, no connection on the chip).
    wire [`NUM_COBVDD_PADS-1:0] cob_vdd;
    wire cob_vdd_n;
    (* keep *)
    gf180mcu_gnss_io__afe_n afe_n_pad (
        `ifdef USE_POWER_PINS
        .VDDA   (VDDA),
        .VDDV   (VDDV),
        .VSS    (VSS),
        `endif
        .VDDC   (cob_vdd_n),
        .REFIN  (analog_PAD[0]),
        .AFCOUT (analog_PAD[1]),
        .RF     (rf_PAD)
    );
    generate
    for (genvar i=0; i<`NUM_COBVDD_PADS; i++) begin : cobvdd
        (* keep *)
        gf180mcu_gnss_io__vddx pad (
            `ifdef USE_POWER_PINS
            .VSS    (VSS),
            `endif
            .VDDX   (cob_vdd[i])
        );
        (* keep *)
        fill10_noVDD brk_a (
            `ifdef USE_POWER_PINS
            .DVSS   (DVSS),
            .VSS    (VSS)
            `endif
        );
        (* keep *)
        fill10_noVDD brk_b (
            `ifdef USE_POWER_PINS
            .DVSS   (DVSS),
            .VSS    (VSS)
            `endif
        );
    end
    endgenerate
    // DVDD / VDD ring breaks between the design (north) and the pads of the south part: the ring of the south part,
    // fed by its own (template) dvdd pads on the COB supply rails, is not connected to the supply of the design.
    (* keep *)
    fill10_noVDD zone_brk_w (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    fill10_noVDD zone_brk_e (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    // Supply fills (fill10_supplyVDD): one in each DVDD / VDD ring piece of the design that is cut by a COB supply pad
    // (west / east side, north (a) and south (b) of the cut-off pad at y = 4309 um).  The cell has a Metal5 tap on the VDD rail
    // of its ring piece on the core edge (the DVDD rail has its own cell, below); Odb.GnssAnalogStraps connects the tap
    // to the VDD core ring on Metal5, so the I/O cells of every ring piece are fed from the core supply as well.
    (* keep *)
    fill10_supplyVDD sup_vdd_wa (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyVDD sup_vdd_wb (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyVDD sup_vdd_ea (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyVDD sup_vdd_eb (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    // 2026-12-06: the supply fill is split in two cells.  fill10_supplyVDD taps the VDD rail of the ring piece, fill10_supplyDVDD
    // (sup_dvdd_*, 10 um north of each sup_vdd_*) taps the DVDD rail; both taps go to the VDD core ring on Metal5.
    (* keep *)
    fill10_supplyDVDD sup_dvdd_wa (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyDVDD sup_dvdd_wb (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyDVDD sup_dvdd_ea (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    (* keep *)
    fill10_supplyDVDD sup_dvdd_eb (
        `ifdef USE_POWER_PINS
        .VDD (VDD), .DVDD (DVDD), .DVSS (DVSS), .VSS (VSS)
        `endif
    );
    // VCTRL (buffered monitor of the VCO control voltage): northernmost pad of the west side
    (* keep *)
    `gf180mcu_xxx_io__asig_5p0 vctrl_pad (
        `ifdef USE_POWER_PINS
        .DVDD   (DVDD),
        .DVSS   (DVSS),
        .VDD    (VDD),
        .VSS    (VSS),
        `endif
        .ASIG5V (analog_PAD[2])
    );
    // Test pads (2026-11-30), on the first free positions south of the design (COB board: general-purpose nets):
    //   tpad[0] ATI   IF test bus I+   west y = 3093      tpad[2] AMUX  DC mux        east y = 3245
    //   tpad[1] ATQ   IF test bus Q+   west y = 2941      tpad[3] VBGT  band gap      east y = 3093
    //                                                      tpad[4] IBIAS unit current  east y = 2941
    // (the test clocks REFCK / FB are bidir[6] west y = 2789 and bidir[7] east y = 2789).  Standard analog pads with ESD
    // to DVDD / DVSS: the macro isolates every test output (followers, 100 kohm, mirror output).
    generate
    for (genvar i=0; i<5; i++) begin : tpad
        (* keep *)
        `gf180mcu_xxx_io__asig_5p0 pad (
            `ifdef USE_POWER_PINS
            .DVDD   (DVDD),
            .DVSS   (DVSS),
            .VDD    (VDD),
            .VSS    (VSS),
            `endif
            .ASIG5V (analog_PAD[3+i])
        );
    end
    endgenerate
`else
    // GNSS AFE north-west auxiliary analog pad block (2 pads: REFIN on VDDV | break | AFCOUT on VDDA)
    // flanked by ring breaks brk_aux_w / brk_aux_e (placed by librelane/pad_cfg.tcl)
    (* keep *)
    fill10_noVDD brk_aux_w (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    fill10_noVDD brk_aux_e (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    gf180mcu_gnss_io__afe_aux afe_aux_pad (
        `ifdef USE_POWER_PINS
        .VDDA   (VDDA),
        .VDDV   (VDDV),
        .VSS    (VSS),
        `endif
        .REFIN  (analog_PAD[0]),
        .AFCOUT (analog_PAD[1])
    );

    // GNSS AFE north-east analog pad block (7 pads on the template pitch: VCTRL(VDDV) VDDV [break] VSS VDDA VSS RF VSS).
    // fill10_noVDD cuts the DVDD and VDD rings; brk_w / brk_e sit at the two ends of the block (pad_cfg.tcl).
    (* keep *)
    fill10_noVDD brk_w (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    fill10_noVDD brk_e (
        `ifdef USE_POWER_PINS
        .DVSS   (DVSS),
        .VSS    (VSS)
        `endif
    );
    (* keep *)
    gf180mcu_gnss_io__afe_rf afe_rf_pad (
        `ifdef USE_POWER_PINS
        .VDDA   (VDDA),
        .VDDV   (VDDV),
        .VSS    (VSS),
        `endif
        .VCTRL  (analog_PAD[2]),
        .RF     (rf_PAD)
    );

`endif

    // Core design

    chip_core #(
        .NUM_INPUT_PADS  (NUM_INPUT_PADS),
        .NUM_BIDIR_PADS  (NUM_BIDIR_PADS),
        .NUM_ANALOG_PADS (NUM_ANALOG_PADS)
    ) i_chip_core (
        `ifdef USE_POWER_PINS
        .VDD        (VDD),
        .VSS        (VSS),
        .VDDA       (VDDA),
        .VDDV       (VDDV),
        `endif
    
        .clk        (clk_PAD2CORE),
        .rst_n      (rst_n_PAD2CORE),
    
        .input_in   (input_PAD2CORE),
        .input_pu   (input_CORE2PAD_PU),
        .input_pd   (input_CORE2PAD_PD),

        .bidir_in   (bidir_PAD2CORE),
        .bidir_out  (bidir_CORE2PAD),
        .bidir_oe   (bidir_CORE2PAD_OE),
        .bidir_cs   (bidir_CORE2PAD_CS),
        .bidir_sl   (bidir_CORE2PAD_SL),
        .bidir_ie   (bidir_CORE2PAD_IE),
        .bidir_pu   (bidir_CORE2PAD_PU),
        .bidir_pd   (bidir_CORE2PAD_PD),
        
        .analog     (analog_PAD),
        .rfin       (rf_PAD)
    );
    
    // Do not remove, necessary for tapeout
    (* keep *) gf180mcu_ws_ip__qrcode_id qrcode_id ();
    (* keep *) gf180mcu_ws_ip__shuttle_id shuttle_id ();
    (* keep *) gf180mcu_ws_ip__project_id project_id ();
    (* keep *) gf180mcu_ws_ip__marker marker ();
    
    // wafer.space logo - can be removed if desired
    (* keep *) gf180mcu_ws_ip__logo wafer_space_logo ();

endmodule

`default_nettype wire
