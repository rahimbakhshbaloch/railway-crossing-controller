# Railway level-crossing logic
**Digital Logic Design Lab · ESE-211 · Sukkur IBA University · Fall 2026**

This team project compares two ways to control warning lights, a siren and a model gate. One circuit uses basic gates. The other implements the same truth table with three 8-to-1 multiplexers. Both use an S–R latch to remember a train between sensor events.

![Breadboard prototype and model track from Figure 12](docs/prototype.jpeg)

> Educational prototype only. The report documents a mismatch between the specified and observed latch behavior. The emergency override also commands the gate down even with a vehicle present. This project is unsuitable for real crossings.

## Explore the project

| Implementation | Editable circuit | Example from the lab |
|---|---|---|
| A · Basic gates | [Multisim design A](circuits/Design_A_Complete.ms14) | [Vehicle trapped · Fig. 9](docs/gates.png) |
| B · 74LS151 multiplexers | [Multisim design B](circuits/Design_B_MUX.ms14) | [Vehicle trapped · Fig. 5](docs/mux.png) |

[Technical report](docs/report.md) · [Test procedure and open issues](docs/verification.md) · [Python checks](tests/test_logic.py)

## Signal flow

```mermaid
flowchart TD
  A["Approach A1 or A2"] --> Q["Set-priority memory Q"]
  C["Departure C1 or C2"] --> R["Reset only if A is low"]
  A --> R
  R --> Q
  Q --> T["Train present T"]
  B["Track sensor B"] --> T
  T --> D["Gates or MUX bank"]
  V["Vehicle V"] --> D
  E["Emergency E"] --> D
  D --> L["Lights L"]
  D --> S["Siren S"]
  D --> G["Lower gate G"]
```

An approach sets Q. A departure clears Q only when neither approach sensor is high. The specified train signal is **T = Q OR B**. A high gate command means lower the gate.

| Output | Gate expression | MUX inputs D0 to D7 |
|---|---|---|
| Lights | L = T + V + E | 0 1 1 1 1 1 1 1 |
| Siren | S = E + TV | 0 1 0 1 0 1 1 1 |
| Gate | G = E + T·¬V | 0 1 0 1 1 1 0 1 |

The MUX address is **4T + 2V + E**. For example, address 6 means a train and a vehicle are present without an override. The lights and siren turn on while the gate command stays low. Address 7 changes only E and forces all outputs high.

## Reproduce the comparison

1. Download the project and open each circuit in NI Multisim 14 or a compatible installation.
2. Follow the [switch sequence](docs/verification.md) and compare X1, X2 and X3 before checking the display.
3. Run the independent specification checks from the repository root with Python 3.8 or newer. No packages are needed.

```sh
python -m unittest discover -s tests -v
```

The checks compare mathematical models against the report. They do not execute the Multisim files or measure propagation delay. Verify the public files with [SHA-256 checksums](SHA256SUMS).

**Public edition** · Team project. The report omits the roster, signatures and administrative sections. Author fields in both Multisim files were anonymized. The decoded circuit data was compared against the originals, but the repacked files have not been opened in Multisim.
