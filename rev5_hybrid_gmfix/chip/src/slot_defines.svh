`ifdef SLOT_1X1

// Power/ground pads for core and I/O
`define NUM_DVDD_PADS 6
`define NUM_DVSS_PADS 8

`define NUM_VDD_PADS 2
`define NUM_VSS_PADS 2

// Signal pads
`define NUM_INPUT_PADS 12
`define NUM_BIDIR_PADS 40
`define NUM_ANALOG_PADS 2

`endif

`ifdef SLOT_0P5X1

// GNSS AFE rev.5 on the tall half slot (72 pads: 8 / 28 / 8 / 28).  The design sits at the north end and uses
// the 8 north pads and the 8 northernmost pads of the west and of the east side; the other 48 positions keep a
// pad without core connection (nc[*]) for the layout that shares the die.

// Power/ground pads for core and I/O (the foundry pads short the core and the I/O domain)
// dvdd: 4 supply pads of the design, on signal positions of the COB board (the COB supply rails are not used),
//       + 5 on the COB supply positions of the south part (template cells; their ring is cut off the design's)
// dvss: 2 in the design area + 5 on the COB ground positions of the south part
`define NUM_DVDD_PADS 7
`define NUM_DVSS_PADS 7

`define NUM_VDD_PADS 0
`define NUM_VSS_PADS 0

// Signal pads
`define NUM_INPUT_PADS 2
`define NUM_BIDIR_PADS 8      // 5 outputs, SDO, 2 test clocks (2026-11-30)
`define NUM_ANALOG_PADS 8     // REFIN AFCOUT VCTRL + 5 test pads: ATI ATQ AMUX VBGT IBIAS (2026-11-30)
// unused pad positions of the fixed 72-pad frame (kept for the default bonding setup)
`define NUM_NC_PADS 28
// COB supply-rail pads inside the design area (west / east): foundry dvdd cell cut off the ring (the one of the north
// side is inside afe_n_pad)
`define NUM_COBVDD_PADS 4     // + the two PWR_AUX positions (y = 2637) beside the core since 2026-11-30

`endif

`ifdef SLOT_1X0P5

// Power/ground pads for core and I/O
`define NUM_DVDD_PADS 7
`define NUM_DVSS_PADS 7

`define NUM_VDD_PADS 1
`define NUM_VSS_PADS 1

// Signal pads
`define NUM_INPUT_PADS 4
`define NUM_BIDIR_PADS 46
`define NUM_ANALOG_PADS 4

`endif

`ifdef SLOT_0P5X0P5

// Power/ground pads for core and I/O
`define NUM_DVDD_PADS 3
`define NUM_DVSS_PADS 3

`define NUM_VDD_PADS 1
`define NUM_VSS_PADS 1

// Signal pads
`define NUM_INPUT_PADS 2
`define NUM_BIDIR_PADS 6
`define NUM_ANALOG_PADS 3
// unused pad positions of the fixed 56-pad frame (kept for the default bonding setup)
`define NUM_NC_PADS 29

`endif
