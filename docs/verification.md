# Verification notes

## Truth table

Table 4 of the report specifies the following outputs. Each row is independently encoded in the Python tests.

| T | V | E | L | S | G |
|:-:|:-:|:-:|:-:|:-:|:-:|
|0|0|0|0|0|0|
|0|0|1|1|1|1|
|0|1|0|1|0|0|
|0|1|1|1|1|1|
|1|0|0|1|0|1|
|1|0|1|1|1|1|
|1|1|0|1|1|0|
|1|1|1|1|1|1|

## Bench sequence for both designs

Start with all switches low. Pulse C1 high then low to establish a known reset state. Each pulse ends low. Read outputs in X1/X2/X3 order after settling.

| Step | Action | Expected LSG | Report evidence |
|---|---|---|---|
|1|Reset as above|000|Fig. 2 shows blank idle display instead of 0 in B.|
|2|Pulse A1 and leave B low|101|Figs. 3 and 7 show 000 and display 1. Investigate.|
|3|Set B high|101|Figs. 4 and 8 show display 2.|
|4|Set V high|110|Figs. 5 and 9 show display 3.|
|5|Set E high|111|Fig. 10 shows E in A. Fig. 6 tests emergency alone in B.|
|6|Clear E, V and B. Pulse C1.|000|Record both reset transitions in a fresh run.|

Repeat with A2 and C2. Test simultaneous approach and departure by raising A and C together, lowering C first, then A. Q should remain high. Reverse the release order and observe that C can reset Q as soon as A falls. A single bit cannot count multiple overlapping trains.

## Resolve the warning discrepancy

Probe A, C, Q, B and T alongside the three output lamps. With Q high and B low, the written equations predict T high. Check whether the output logic uses B directly or a different train signal. This is a hypothesis. The captured lamps alone cannot identify the wiring. The status table also needs a separate condition to distinguish warning from gate down. The tests intentionally exclude display decoding.

## Timing

For the gate expression, hold E and T high and toggle V. The simplified function stays high. Inspect the physical waveform for glitches using a logic analyzer. Steady-state tests cannot establish hazard-free timing.
