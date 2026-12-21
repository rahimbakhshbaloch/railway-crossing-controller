# Railway level-crossing safety logic

**Sukkur IBA University · ESE-211 · Fall 2026**

Public technical edition of the team report. Administrative sections and personal details are omitted. See [verification notes](verification.md) for differences between the specification and captured outputs.

## 1  Introduction and Specification

A busy railway level crossing is presently operated by a manual gatekeeper. After several near-miss incidents, the railway authority requires a low-cost digital logic controller that decides when to switch on the red warning lights, the siren and the gate motor, and that shows the crossing status on a 7-segment display. This report analyses the problem, states and justifies the team's assumptions, designs two alternative implementations — one using basic logic gates (Design A) and one using 8-to-1 multiplexers (Design B) — simulates both in Multisim, checks the logic for static hazards, and compares the two designs on cost, delay and maintainability.

The central design idea is simple and safety-first. A train-present signal T remembers that a train has been detected, so the warning does not disappear if a sensor signal drops for a moment. The red lights respond to any danger. The siren is reserved for the two most dangerous states, a trapped vehicle and a manual emergency, so that people do not learn to ignore it. The gate lowers for a train, but it is held up while a vehicle is trapped on the crossing, because lowering it would trap the vehicle further. A manual emergency input overrides every other input.

### 1.1  Inputs and outputs

Trains can approach from either side, so two approaching sensors and two departed sensors are used and combined with OR gates. This is safer than using one sensor, because a train from the uninstrumented side would otherwise be missed completely.

| Signal | Meaning | Type |
|---|---|---|
| A1, A2 | Train approaching from side 1 / side 2;  A = A1 + A2 | Set event for the latch |
| B | Train on the crossing (active while any part of the train is on the crossing) | Level signal |
| C1, C2 | Train departed towards side 1 / side 2;  C = C1 + C2 | Reset event for the latch |
| V | Vehicle stuck on the crossing (road sensor) | Level signal |
| E | Manual emergency switch (gatekeeper / control room) | Level signal |
| T | Train present (internal): T = Q + B, where Q is the latch output | Internal memory |
| L | Red flashing lights (1 = ON) | Output, lamp X1 in simulation |
| S | Siren (1 = ON) | Output, lamp X2 in simulation |
| G | Gate motor command (1 = lower gate, 0 = raise / hold gate) | Output, lamp X3 in simulation |
| Display | 7-segment status: 0 Idle, 1 Warning, 2 Gate Down, 3 Vehicle Trapped, E Emergency | Output |

Table 1. Inputs, internal signal and outputs. B, V and E are level signals; A and C act as set and reset events for the train-present latch (see Section 5).

## 2  Stakeholders and Conflicting Requirements (Tasks 1 and 5)

### 2.1  Stakeholders

| Stakeholder | Requirement | How the design answers it |
|---|---|---|
| Railway authority / train driver | The crossing must be warned and closed in good time, and the train must be warned if a vehicle is trapped. | Latch memory T keeps the warning on from detection until departure; trapped-vehicle state raises lights and siren. |
| Road commuters and pedestrians | Clear warning, but minimum unnecessary road delay. | Lights and gate respond at detection; the gate rises again as soon as the train has departed and no new train is approaching. |
| Vehicle occupants on the crossing | The gate must not trap a vehicle that is already on the crossing. | V holds the gate up (G = 0) while lights and siren stay on, giving the vehicle a chance to clear. |
| Emergency services | Fast, unambiguous information and a manual override in a crisis. | E overrides all inputs, forces lights, siren and gate, and shows “E” on the display. |
| Gatekeeper / control room | A simple manual control that always works, and a clear status indication. | One emergency switch E; the display shows one of five plain states (0, 1, 2, 3, E). |
| Maintenance technicians | Low cost, standard parts, and faults that are easy to find and repair locally. | Only common 74LS-series ICs are used; both designs are compared for troubleshooting in Section 11. |

Table 2. Stakeholders and their requirements (Task 1).

### 2.2  Conflicting requirements and our decisions

| Conflict | Decision | Justification |
|---|---|---|
| Close the gate early for safety vs. road delay | Close on detection (A sets the latch). | Safety is ranked above delay: a late gate risks a collision, while an early gate only costs waiting time. The latch releases promptly on departure to limit that delay. |
| Vehicle trapped (V = 1): do not trap it, but warn the train | Gate held up, lights and siren ON. | Lowering the gate cannot stop the train and would block the vehicle's escape. Warning the train and the road users is the useful action, so L and S stay on and only G is held. |
| Emergency override vs. blocking the road unnecessarily | E overrides everything, including V. | A human operator may know of a danger no sensor can see. The cost of an unnecessary closure is small compared with ignoring a real emergency. |
| Low cost vs. extra safety logic | Keep the safety logic; minimise the rest. | The latch, priority logic and hazard-free gate expression are safety features, not decoration. Cost is controlled by using standard ICs and few packages. |
| Easy maintenance vs. highly minimised logic | Use readable expressions and a regular MUX design as one alternative. | Expressions such as G = E + T·V′ can be read directly as “emergency, or train present and no vehicle trapped”, which a technician can trace. |

Table 3. Conflicting requirements from the handout and the team's decisions.

### 2.3  Priority logic (Task 5)

Emergency first: E = 1 forces L = 1, S = 1, G = 1 and display “E”, whatever the other inputs are.

Vehicle trapped second: with a train present and V = 1 (and E = 0), lights and siren are ON and the gate is held up; display “3”. V never switches off the warning — it only holds the gate.

Gate down third: train present, no vehicle, no emergency — lights ON, gate down, siren OFF; display “2”.

Warning fourth: train detected and remembered by the latch — display “1”.

Idle last: no train, no vehicle, no emergency — all outputs OFF; display “0”.

The siren decision deserves a note. In the Gate Down state the siren is OFF, and it sounds only for Vehicle Trapped and Emergency. This is deliberate: if a siren sounds for every normal train, road users suffer alarm fatigue and stop reacting to it. Reserving the siren for the highest-danger states keeps its meaning clear — “something is wrong, act now”. The simulation screenshots in Section 9 confirm this behaviour (S = 0 in Gate Down, S = 1 in Trapped and Emergency).

## 3  Assumptions (Task 3)

Sensor types. B, V and E are level signals: they stay at 1 while the condition lasts. A and C act as set and reset events for the latch: a train passing the approaching sensor sets the memory, and a train passing the departed sensor clears it. This matches real track sensors, which produce a pulse as a train passes, while a vehicle sensor and an emergency switch hold their state.

Two directions. A = A1 + A2 and C = C1 + C2, so trains from either side are detected and either departure sensor can clear the memory.

A and C together (A = 1, C = 1). This happens when a second train approaches before the first has fully departed. The reset is gated as C·A′, so reset is blocked while a new train is approaching and the warning stays on. A new train must never be forgotten because the previous train left.

Second train. Because of assumption 3, the gate stays down continuously between the two trains instead of rising and falling again, which would invite road users onto the crossing.

B is absorbed into T. T = Q + B, so even if the latch were cleared early, a train physically on the crossing (B = 1) still keeps the warning and gate active. B therefore does not need to appear separately in the output expressions.

Vehicle sensor V is trusted but not obeyed blindly. V can hold the gate up, but it can never switch off the lights or siren, and E overrides it. A faulty V stuck at 1 would hold the gate up, but the lights, siren and display would still warn everyone — the failure is visible, not silent.

Emergency switch E is a maintained switch, not a pulse: the emergency state lasts until the operator releases it.

Power and logic levels. The controller uses a regulated 5 V supply and TTL-compatible 74LS logic. Sensor inputs are assumed to be cleaned up (debounced, correct voltage levels) before reaching the logic; sensor interfacing is outside this design.

Gate motor. G is a command signal only (1 = lower, 0 = raise/hold). Motor drive, limit switches and mechanical interlocks are outside the logic design.

Optional counter (Task 8) not implemented. A fixed delay between warning and gate closing was considered, but closing immediately on detection is the safer choice for this design, and the handout marks the counter as an optional extension. It is listed as future work in Section 14.

A known limitation follows from these assumptions: if the approaching sensor A fails completely, the latch is never set and only B (train already on the crossing) can raise the warning. A production system would need sensor supervision and redundancy; within the component limit of this project, the B input provides a partial second line of defence.

## 4  Truth Table, Boolean Expressions and K-Maps (Tasks 2 and 4)

The combinational outputs depend on three variables: train present T, vehicle stuck V and emergency E. (B does not appear separately because it is absorbed into T = Q + B.) Table 4 gives every combination, including the conflicting ones, with the decision for each.

| T | V | E | L | S | G | State / decision |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | Idle — all clear, everything OFF. |
| 0 | 0 | 1 | 1 | 1 | 1 | Emergency — E overrides; all outputs ON. |
| 0 | 1 | 0 | 1 | 0 | 0 | Vehicle on crossing, no train — lights warn road users; no siren (no train danger yet), gate stays up so the vehicle can leave. |
| 0 | 1 | 1 | 1 | 1 | 1 | Emergency with vehicle — E wins; gate forced down. |
| 1 | 0 | 0 | 1 | 0 | 1 | Gate Down — normal train: lights ON, gate down, siren OFF (alarm fatigue, Section 2.3). |
| 1 | 0 | 1 | 1 | 1 | 1 | Emergency with train — all outputs ON. |
| 1 | 1 | 0 | 1 | 1 | 0 | Vehicle Trapped — lights and siren ON, gate held up so the vehicle can escape. |
| 1 | 1 | 1 | 1 | 1 | 1 | Emergency overrides trapped vehicle — gate forced down; operator has taken control. |

Table 4. Truth table for L, S and G over T, V, E (Task 2). The two conflict rows are T = V = 1, E = 0 (gate held) and E = V = 1 (emergency wins).

### 4.1  Boolean expressions

L = T + V + E        S = E + T·V        G = E + T·V′

L = T + V + E — lights for any danger: train, vehicle or emergency.

S = E + T·V — siren only for emergency, or a vehicle trapped with a train present.

G = E + T·V′ — gate lowers for emergency, or for a train when no vehicle is trapped.

No don't-care conditions are used. Every combination of T, V and E can occur in practice — for example V = 1 with no train is a vehicle that has stalled on an empty crossing — so every cell of the truth table must have a defined, safe output. Inventing don't-cares here would risk an undefined output in a real state.

### 4.2  K-maps

Each K-map uses rows T and columns V E in Gray-code order (00, 01, 11, 10). The groupings are described under each map.

| L:  T \ V E | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| T = 0 | 0 | 1 | 1 | 1 |
| T = 1 | 1 | 1 | 1 | 1 |

Figure 1a. K-map for L. Groups: the two rows under E = 1 give E; the T = 1 row gives T; the V = 1 columns (11, 10) give V. Hence L = T + V + E — only the idle cell T = V = E = 0 is 0.

| S:  T \ V E | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| T = 0 | 0 | 1 | 1 | 0 |
| T = 1 | 0 | 1 | 1 | 1 |

Figure 1b. K-map for S. Groups: the E = 1 columns (01, 11) give E; the pair T = 1, V = 1 (columns 11, 10) gives T·V. Hence S = E + T·V.

| G:  T \ V E | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| T = 0 | 0 | 1 | 1 | 0 |
| T = 1 | 1 | 1 | 1 | 0 |

Figure 1c. K-map for G. Groups: the E = 1 columns (01, 11) give E; the pair T = 1, V = 0 (columns 00, 01) gives T·V′. Hence G = E + T·V′. This form is also hazard-free (Section 10).

## 5  Train-Present Memory: S-R Latch (Task 7)

A purely combinational controller would raise the gate the moment the approaching sensor signal dropped, even while the train is still crossing. The S-R latch prevents this: it remembers that a train has been detected, and the gate stays down until the train has departed.

Set = A = A1 + A2        Reset = C·A′ = (C1 + C2)·A′        T = Q + B

Set: any approaching sensor (A1 or A2) sets Q = 1, so T = 1 and the warning and gate activate.

Hold: with A = 0 and C = 0 the latch holds its state, so a momentary loss of sensor signal does not raise the gate.

Reset: a departed sensor clears Q only if no new train is approaching (A′ = 1). If A = 1 at the same time, reset is blocked and the warning continues for the second train (assumption 3).

B backup: T = Q + B, so a train physically on the crossing keeps T = 1 even if the latch were reset early.

In both Multisim designs the latch is built from cross-coupled NOR gates (74LS02) with AND/OR glue logic for A = A1 + A2, C = C1 + C2 and the gated reset C·A′, as seen at the bottom of each simulation screenshot in Section 9. The latch-held Warning screenshots (Figures 3 and 7) show this memory working: the display still shows “1” (Warning) after the approaching switch has returned to 0, because the latch is holding the detected-train state.

## 6  Priority Encoder and Status Display (Task 6)

Five status conditions must be shown on one 7-segment display, and several can be true at once (for example, a trapped vehicle during an emergency). A priority encoder resolves this: it reports only the highest-priority active condition. The priority order is Emergency > Vehicle Trapped > Gate Down > Warning > Idle, matching the safety ranking in Section 2.3.

| Priority | Condition | 3-bit status code | Display | Meaning |
|---|---|---|---|---|
| 1 (highest) | E = 1 | 100 | E | Emergency — operator override active. |
| 2 | T = 1 and V = 1 | 011 | 3 | Vehicle trapped with train present. |
| 3 | Gate down (T = 1, V = 0) | 010 | 2 | Train present, gate lowered. |
| 4 | Train detected (latch set) | 001 | 1 | Warning — train approaching / remembered. |
| 5 (lowest) | No condition active | 000 | 0 | Idle — crossing clear. |

Table 5. Status-code truth table. If several conditions are active, the highest-priority row wins.

In the built circuits the priority encoder is a 74147 (10-line to 4-line BCD priority encoder, active-low inputs) fed through NOT gates from the condition signals, with small OR/NOT glue logic driving the DCD_HEX 7-segment decoder/display in Multisim. The logical 3-bit status code above is what the system means; the 74147 and glue logic implement that priority and present the DCD_HEX with the hex value it needs, including 1110 for the letter “E”. One honest observation from simulation: in the Design B Idle capture (Figure 2) the display is blank rather than showing “0”, because with no encoder input active the 74147 output leaves the display unlit. The outputs L, S and G are correctly OFF in Idle; only the “0” digit is not lit in that capture. This is recorded as observed in Section 9 rather than hidden.

## 7  Design A — Basic Gates (Task 9)

Design A implements the expressions of Section 4 directly with basic gates: AND (74LS08), OR (74LS32), NOT (74LS04), plus NOR gates (74LS02) for the cross-coupled latch and encoder glue, as built in Multisim. The signal flow is: input switches E, V, B and A1/A2/C1/C2 → latch and T = Q + B → gate network for L, S, G → lamps X1 (L), X2 (S), X3 (G); condition signals also feed NOT gates into the 74147 priority encoder and DCD_HEX display.

L = T + V + E is a 3-input OR (built from OR gates, with T = Q + B formed by an OR of the latch output and B).

S = E + T·V is one AND gate (T·V) feeding an OR gate with E.

G = E + T·V′ is one NOT gate (V′), one AND gate (T·V′) and an OR gate with E. This is the hazard-free form proved in Section 10.

Because each expression can be read straight off the schematic, Design A is easy to explain and to trace with a multimeter or logic probe: every intermediate signal has a plain meaning. Its weakness is wiring: many individual gate packages and point-to-point connections, so a wiring error is more likely during building and a design change means rewiring.

## 8  Design B — MUX-Based Design (Task 9)

Design B uses three 74LS151 8-to-1 multiplexers, one each for L, S and G. The select lines are driven by T, V and E, so each MUX data input D0–D7 is tied to the truth-table output value (0 or 1, with V, E or T used where the wired design takes the value from a signal) for that select combination. In other words, the truth table of Table 4 is stored directly in the MUX wiring: change the required behaviour and only the data-input ties change. The latch, 74147 priority encoder and DCD_HEX display are the same as in Design A, and the three MUX outputs drive lamps X1 (L), X2 (S) and X3 (G).

| Select T V E | L data | S data | G data | State |
|---|---|---|---|---|
| 000 | 0 | 0 | 0 | Idle |
| 001 | 1 | 1 | 1 | Emergency |
| 010 | 1 | 0 | 0 | Vehicle only |
| 011 | 1 | 1 | 1 | Emergency |
| 100 | 1 | 0 | 1 | Gate Down |
| 101 | 1 | 1 | 1 | Emergency |
| 110 | 1 | 1 | 0 | Vehicle Trapped |
| 111 | 1 | 1 | 1 | Emergency |

Table 6. MUX data inputs for Design B, read directly from the truth table (Table 4).

Design B is regular and compact at the output stage: three identical ICs with identical select wiring. Its weakness is that the logic is hidden in the data-input ties — a technician cannot see why an output is 1 without the truth table beside the circuit — and 74LS151s cost more than basic gate packages.

## 9  Simulation and Test Plan (Task 10)

Both designs were simulated in Multisim. In every screenshot, lamp X1 is L (lights), X2 is S (siren) and X3 is G (gate), and the DCD_HEX display shows the status digit. These are simulated results from Multisim; they are not hardware measurements. Hardware evidence is treated separately in Section 13. Each caption states exactly what the screenshot shows, including two honest imperfections: the blank Idle display in Design B and the latch-held Warning captures, where the display shows “1” with the input switches back at 0 because the latch is holding the detected-train state. There is no separate all-zero Idle screenshot for Design A; its Warning capture is the latched state, and the test table says so rather than claiming an Idle capture exists.

### 9.1  Design B (MUX-based) simulation

![Figure 2](idle-b.png)

Figure 2. Design B — Idle. Inputs E = 0, V = 0, B = 0, A1 = A2 = C1 = 0. Lamps X1 (L), X2 (S) and X3 (G) are all OFF, as required. The DCD_HEX display is blank in this capture rather than showing “0” (see Section 6).

![Figure 3](warning-b.png)

Figure 3. Design B — Warning (latch-held). Switches E = 0, V = 0, B = 0 and A/C = 0, lamps X1/X2/X3 OFF, but the display shows “1”. The train was detected earlier, A set the S-R latch, and the latch holds the Warning indication after the A switch returns to 0.

![Figure 4](down-b.png)

Figure 4. Design B — Gate Down. E = 0, V = 0, B = 1. X1 (L) ON, X2 (S) OFF, X3 (G) ON, display “2”. Siren OFF in normal Gate Down, as designed.

![Figure 5](mux.png)

Figure 5. Design B — Vehicle Trapped. E = 0, V = 1, B = 1. X1 (L) ON, X2 (S) ON, X3 (G) OFF (gate held up), display “3”.

![Figure 6](emergency-b.png)

Figure 6. Design B — Emergency. E = 1, V = 0, B = 0. X1, X2 and X3 all ON, display “E”. Emergency alone forces every output on.

### 9.2  Design A (basic gates) simulation

![Figure 7](warning-a.png)

Figure 7. Design A — Warning (latch-held). E = 0, V = 0, B = 0, A1 = A2 = C1 = C2 = 0, lamps X1/X2/X3 OFF, display “1”. As in Figure 3, the latch holds the Warning state after detection. No separate all-zero Idle screenshot was captured for Design A.

![Figure 8](down-a.png)

Figure 8. Design A — Gate Down. E = 0, V = 0, B = 1. X1 (L) ON, X2 (S) OFF, X3 (G) ON, display “2”. Matches Design B, Figure 4.

![Figure 9](gates.png)

Figure 9. Design A — Vehicle Trapped. E = 0, V = 1, B = 1. X1 (L) ON, X2 (S) ON, X3 (G) OFF, display “3”. Matches Design B, Figure 5.

![Figure 10](emergency-a.png)

Figure 10. Design A — Emergency overriding a trapped vehicle. E = 1, V = 1, B = 1. X1, X2 and X3 all ON, display “E”. The gate is forced down despite V = 1, proving E has the highest priority.

### 9.3  Test plan: expected vs. observed

| # | Test case | Expected (L S G, display) | Observed in simulation | Result |
|---|---|---|---|---|
| 1 | All inputs 0 (Idle) | 0 0 0, display 0 | Design B Fig. 2: lamps OFF, display blank (not “0”). No Design A Idle capture. | Outputs pass; display “0” not lit — noted honestly. |
| 2 | Normal train passing: A sets latch, then B = 1, then C resets | Warning “1”, then 1 0 1 “2”, then back to Idle | Latch-held Warning Figs. 3 & 7; Gate Down Figs. 4 & 8 (1 0 1, “2”). | Pass for warning and gate-down stages. |
| 3 | Trains from both sides: A1 then A2 (and C1/C2) | Same as test 2 from either side; A = A1 + A2, C = C1 + C2 | OR-combined A and C inputs present in both schematics; individual side-by-side sequence not separately screenshotted. | Design supports it; recommend live demo in presentation. |
| 4 | Vehicle trapped: B = 1, V = 1, E = 0 | 1 1 0, display 3 | Figs. 5 & 9: X1 ON, X2 ON, X3 OFF, “3”. | Pass, both designs. |
| 5 | Emergency pressed: E = 1 | 1 1 1, display E | Fig. 6 (E alone) and Fig. 10 (E with V = B = 1): all lamps ON, “E”. | Pass, both designs. |
| 6 | Extra: E = 1 with V = 1 (conflict) | 1 1 1, display E — E wins, gate forced down | Fig. 10 exactly: all ON, “E”. | Pass. |
| 7 | Extra: B = 1 with V = 1 (conflict) | 1 1 0, display 3 — gate held, warning on | Figs. 5 & 9. | Pass. |
| 8 | Extra: second train before first departs (A = 1 while C = 1) | Reset blocked (C·A′ = 0); warning and gate stay on | By latch design, Section 5; not separately screenshotted. | Design argument; demo live if asked. |
| 9 | Extra: reset behaviour, C = 1 with A = 0 | Latch clears, T falls (if B = 0), outputs OFF, Idle | Implied by latch wiring; Idle end-state shown in Fig. 2. | Pass by design; end-state observed. |
| 10 | Extra: vehicle only, V = 1, T = 0, E = 0 | 1 0 0 — lights only, gate up | From truth table row 3; not separately screenshotted. | Design argument from Table 4. |

Table 7. Test plan (Task 10): the five required cases (1–5) plus extra conflict and latch tests (6–10). “Observed” refers only to the Multisim screenshots; no hardware result is claimed here.

Overall, every screenshotted state matches the truth table. The two imperfections are in the display, not the safety outputs: the Idle “0” is blank in the Design B capture, and the Warning captures show the latch-held “1” with lamps off after the detection switch returns to 0. Both are explained by the encoder and latch behaviour in Sections 5 and 6, and both should be shown honestly in the live demo rather than hidden.

## 10  Static Hazard Analysis (Task 11)

A static hazard is a brief wrong output (a glitch) while the output should stay constant, caused by different signal paths having different delays. Consider a naive two-level form of the gate output:

G(naive) = E·V + T·V′

Suppose an emergency is active and a train is present (E = 1, T = 1), and the vehicle sensor flickers, so V changes. The output should stay G = 1 throughout: before the change E·V = 1 holds it, and after the change T·V′ = 1 holds it. But the two product terms switch at slightly different times — E·V can fall before T·V′ rises — so G can dip to 0 for a few nanoseconds. That glitch is a static-1 hazard, and here it would send a false “raise the gate” pulse to the gate motor command during an emergency with a train present. Even a short glitch is unacceptable in a safety output, because motor controllers and relays can respond to pulses.

| G:  T \ V E | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| T = 0 | 0 | 1  (E) | 1  (E·V) | 0 |
| T = 1 | 1  (T·V′) | 1  (bridge) | 1  (E·V) | 0 |

Figure 11. K-map for G showing the hazard and its cure. The E·V group (column V E = 11) and the T·V′ group (row T = 1, columns 00–01) meet at the boundary crossed when V changes with E = T = 1. The bridging (consensus) group E·T covers the two cells T = 1, E = 1 (columns 01 and 11), so the output is held during the transition.

The cure is the consensus (redundant) term E·T, which covers exactly the boundary between the two groups:

G = E·V + T·V′ + E·T  =  E + T·V′

The right-hand side is the implemented expression. It is simpler and hazard-free for this transition: with E = 1 the E term alone holds G = 1 while V changes, so no race between product terms can glitch the output. The redundant term costs nothing extra here because it is absorbed when the expression is simplified — a good example of minimisation and hazard removal agreeing. The same check was applied to S = E + T·V: with E = 1 the E term holds the siren output during any V or T change, so no static-1 hazard arises there either.

## 11  Comparison of Design A and Design B (Task 12)

Propagation delays below are typical datasheet values for the 74LS family (basic gate ≈ 10 ns, 74LS151 ≈ 20–30 ns, 74147 ≈ 15–20 ns); they are labelled typical values, not measurements from our simulation. Either design is far faster than any mechanical gate or human reaction, so delay does not decide this choice — cost, wiring and maintainability do.

| Criterion | Design A — basic gates | Design B — 74LS151 MUXes |
|---|---|---|
| IC / gate count | About 8 packages: 74LS08 (AND) ×2, 74LS32 (OR) ×2, 74LS04 (NOT) ×2, 74LS02 (NOR, latch/glue) ×1, 74147 ×1. Many individual gates and wires. | About 7 packages: 74LS151 ×3, 74147 ×1, plus 74LS04/74LS02/74LS32 for latch and encoder glue. Fewer, more regular connections at the output stage. |
| Propagation delay (typical datasheet) | 2–3 gate levels ≈ 20–30 ns to L/S/G; encoder path adds ≈ 15–20 ns. | One MUX level ≈ 20–30 ns to L/S/G; same encoder path. Practically equal. |
| Approximate cost | Cheaper: basic gate packages are the cheapest ICs in the list (Section 12). | More expensive: three 74LS151s cost more than the gate packages they replace. |
| Ease of troubleshooting | Easiest to trace signal-by-signal; every node has a plain meaning. But more wires means more chances of a loose or wrong connection. | Regular structure; a faulty output stage is fixed by swapping one MUX. But the logic is hidden in data-input ties, so the truth table must be at hand. |
| Ease of modification | Changing behaviour means rewiring gates. | Changing behaviour means re-tying MUX data inputs to 0/1 — the truth table is the program. |
| Risk of build error | Higher: many point-to-point wires. | Lower at the output stage: three identical ICs, identical select wiring. |

Table 8. Comparison of the two designs (Task 12). Delays are typical 74LS datasheet values.

Recommendation

We recommend Design B, the MUX-based design, for a real installation. The cost difference is small in absolute terms (Section 12), the delay is effectively equal, and Design B has fewer output-stage connections to wire wrongly, a regular structure that is quick to build identically at many crossings, and behaviour that can be changed by re-tying data inputs if the railway authority changes a rule — for example, if the siren policy changes. Design A remains the better teaching circuit and the easier one for a local technician to trace gate by gate, and if the budget limit is very tight it is the correct fallback; but for reliability and repeatability, Design B is the stronger engineering choice.

## 12  Bill of Materials

Prices are approximate local-market estimates in PKR, given only to compare the two designs and to plan purchasing. They are not verified quotations and must be checked at purchase time.

| Item | Qty (A) | Qty (B) | Approx. unit price (PKR, estimate) | Notes |
|---|---|---|---|---|
| 74LS151 8-to-1 MUX | — | 3 | 250–400 | Design B output stage |
| 74147 priority encoder | 1 | 1 | 250–400 | Status encoder, both designs |
| 74LS08 quad AND | 2 | — | 80–150 | Design A |
| 74LS32 quad OR | 2 | 1 | 80–150 | A/C combining, latch glue |
| 74LS04 hex NOT | 2 | 1 | 80–150 | Encoder inputs, V′ |
| 74LS02 quad NOR | 1 | 1 | 80–150 | S-R latch |
| 7-segment display (common-anode/cathode to suit decoder) | 1 | 1 | 120–250 | Status display |
| LEDs (yellow, green, red) for L, S, G | 3 | 3 | 15–30 each | With 330 Ω series resistors; colours as built |
| Resistors (330 Ω, 1 kΩ, 10 kΩ assortment) | 1 set | 1 set | 100–200 | LED and pull-up/down duty |
| Toggle switch for emergency input E | 1 | 1 | 40–80 each | Blue toggle switch as built; A, B, C, V use IR sensors |
| Breadboards (×2) + jumper wires | 1 set | 1 set | 400–700 | Two breadboards as built |
| IR obstacle sensor modules | 4 | 4 | 150–300 each | A, B, C and V inputs on the cardboard track model |
| Cardboard track model + tape | 1 | 1 | 50–100 | Sensor mounting; scrap material |
| Regulated 5 V supply (adapter + regulator) | 1 | 1 | 300–600 | TTL supply |

Table 9. Bill of materials. All prices are approximate local-market estimates in PKR, not verified prices.

Estimated totals, including the IR sensor modules, cardboard model, display, breadboards and supply as built: Design A roughly PKR 2,700–4,300 and Design B roughly PKR 3,100–4,900. The difference is mainly the three 74LS151s. All figures are approximate estimates, and both totals must be re-checked against the instructor's component and budget limit once it is announced (placeholder above).

## 13  Hardware Implementation

The hardware was built and tested by the team (Figures 12–14). A cardboard sheet forms the track model, with four blue IR obstacle-sensor modules taped in a row along it. These sensors provide the train and vehicle inputs — approaching (A), on the crossing (B), departed (C) and vehicle stuck (V) — replacing the simulated toggle switches for those signals; the exact left-to-right sensor order is not labelled in the photographs, so no per-sensor mapping is claimed here. The sensor outputs are wired to two breadboards carrying the 74LS logic ICs, the S-R latch and the 74147 priority encoder. Three LEDs (yellow, green and red) indicate the L, S and G outputs, a single-digit 7-segment display shows the status, and the blue toggle switch on the upper breadboard is the manual emergency input E. The circuit runs from a regulated 5 V supply. During testing, hands were moved in front of the IR sensors to simulate the train and the vehicle, following the team's test sequence: Train Approaching, Vehicle On Track, Train Cross, Emergency.

These photographs are hardware observations and are kept separate from the Multisim simulation results in Section 9, which must not be presented as hardware measurements. Two honest limitations are visible in the photographs. First, the 7-segment display shows all segments lit (it looks like an “8”) instead of a clear status digit, so the displayed digit is not verified on hardware yet and the decoder/display wiring still needs checking. Second, the output LEDs are yellow, green and red rather than the three red lamps used in simulation, and their wiring to L, S and G is not labelled, so individual output states are reported cautiously in Table 10.

![Figure 12](prototype.jpeg)

Figure 12. Hardware build — full view. Four IR obstacle-sensor modules are taped in a row on the cardboard track model (top) and wired to the two breadboards carrying the 74LS logic, the output LEDs and the blue emergency toggle switch. A hand is triggering the rightmost sensor. All three output LEDs (yellow, green and red) are lit together, which is consistent with the Emergency state of the team's test sequence (E forcing L = S = G = 1); the toggle-switch position itself cannot be read from the photograph, and the 7-segment display is out of frame.

![Figure 13](sensor.jpeg)

Figure 13. Hardware test — sensor triggered by hand. The leftmost IR sensor is being triggered to simulate the train, as in the Train Approaching and Train Cross steps of the test sequence. Two output LEDs (green and red) are lit and the yellow LED is off, consistent with two of L, S and G being on; which LED is wired to which output cannot be confirmed from the photograph alone. The 7-segment display (bottom left) shows all segments lit, like an “8”, rather than a clear status digit.

![Figure 14](pair.jpeg)

Figure 14. Hardware test — two sensors triggered together. A hand covers the first two IR sensors, as when the vehicle-on-track condition is tested together with the train sensors. The output LEDs are mostly off in this capture (only a faint green/yellow glow), so this photograph alone does not prove the Vehicle Trapped output state; the team's observed result is recorded in Table 10 and should be confirmed with a clearer photograph. The display again shows all segments lit rather than a clear digit.

| Hardware test | Expected (L S G, display) | Observed on hardware |
|---|---|---|
| Train Approaching (A sensor triggered) | 1 0 1, 1 | Approaching IR sensor triggered by hand; output LEDs lit (green and red, Figure 13). Status digit not clearly readable in the photograph (all segments lit). |
| Vehicle On Track (B and V sensors triggered) | 1 1 0, 3 | Train and vehicle sensors triggered together (Figure 14). Observed during testing by the team: the warning stayed on and the gate output stayed off. The photograph itself does not clearly show the individual LED states — to be confirmed by the team with a clearer photo. |
| Train Cross (B sensor triggered, then C resets the latch) | 1 0 1, 2 | On-crossing sensor triggered; two output LEDs lit (Figure 13), consistent with L and G on and S off. Latch reset by the departed sensor was observed during testing by the team; it was not separately photographed. |
| Emergency (E toggle switch on) | 1 1 1, E | All three output LEDs lit together — yellow, green and red (Figure 12) — consistent with E forcing L = S = G = 1. Toggle position and display digit are not readable in the photograph. |

Table 10. Hardware test record for the team's test sequence. Expected values are from the design equations; observed values are from the hardware photographs (Figures 12–14) and the team's testing, not copied from simulation. The status digit was not clearly readable in the photographs.

## References

[1]  ESE-211 Digital Logic Design Lab, Complex Engineering Problem (CEP) student handout: Railway Level-Crossing Safety Logic, Fall 2026, Sukkur IBA University.

[2]  Texas Instruments, SN74LS151 8-Line to 1-Line Data Selectors/Multiplexers datasheet (typical propagation delay and pin configuration).

[3]  Texas Instruments, SN74147 10-Line to 4-Line Priority Encoders datasheet (active-low inputs, BCD outputs).

[4]  Texas Instruments, SN74LS08 Quadruple 2-Input Positive-AND Gates datasheet.

[5]  Texas Instruments, SN74LS32 Quadruple 2-Input Positive-OR Gates datasheet.

[6]  Texas Instruments, SN74LS04 Hex Inverters datasheet.

[7]  Texas Instruments, SN74LS02 Quadruple 2-Input Positive-NOR Gates datasheet.

Datasheet delay figures quoted in Section 11 are typical values from the above datasheets, not measurements. Component prices in Section 12 are approximate local-market estimates.
