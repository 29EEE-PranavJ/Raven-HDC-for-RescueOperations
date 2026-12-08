# RAVEN-HDC
### Rescue Analytics and Vector Encoding Network
**A Binary Hyperdimensional Computing (HDC) Inference Accelerator | Sky130A ASIC Implementation**

<p align="center">
  <strong>Python → SystemVerilog → Verilator → OpenLane → GDSII</strong>
</p>

---

## Overview

RAVEN-HDC is a dedicated binary Hyperdimensional Computing (HDC) inference accelerator designed for lightweight sensor-pattern classification in resource-constrained systems, with search-and-rescue robotics as its intended application context.

Instead of relying on conventional neural-network inference, RAVEN uses high-dimensional binary vectors to represent input patterns and class prototypes. Classification is performed through parallel Hamming-distance computation.

The project progresses from a Python-based HDC model to synthesizable SystemVerilog RTL, functional verification using Verilator, and a complete RTL-to-GDS physical-design flow using OpenLane and the SkyWater Sky130A PDK.

**Version:** V1.0  
**Design:** Combinational binary HDC classifier  
**Technology:** Sky130A  
**Standard-cell library:** sky130_fd_sc_hd  
**Physical-design tool:** OpenLane 1.0.2

---

## 1. Architecture

RAVEN-HDC consists of three primary hardware blocks.

| Parameter | Specification |
|---|---:|
| Hypervector dimension | 128 bits |
| Input feature width | 8 bits |
| Number of classes | 3 |
| Class 0 | NORMAL |
| Class 1 | WARNING |
| Class 2 | CRITICAL |
| Distance metric | Hamming distance |
| Computation | Combinational |
| Clock / reset | Not required |

### Hardware architecture

```text
             8-BIT INPUT SAMPLE
                     |
                     v
             +---------------+
             | HDC ENCODER   |
             |               |
             | XOR BINDING   |
             | MAJORITY      |
             | BUNDLING      |
             +---------------+
                     |
                     v
             128-BIT QUERY HV
                     |
          +----------+----------+
          |          |          |
          v          v          v
      +-------+  +-------+  +-------+
      | XOR + |  | XOR + |  | XOR + |
      | POPCNT|  | POPCNT|  | POPCNT|
      +-------+  +-------+  +-------+
          |          |          |
          v          v          v
        D_NORMAL  D_WARNING  D_CRITICAL
          |          |          |
          +----------+----------+
                     |
                     v
             +---------------+
             |  CLASSIFIER   |
             | MINIMUM DIST. |
             +---------------+
                     |
             +-------+-------+
             |               |
             v               v
        CLASS ID       MIN DISTANCE
```

### Block 1: HDC Encoder

The encoder converts an 8-bit input sample into a 128-bit query hypervector.

The item memory contains 11 hypervectors:

- Eight feature-identification vectors.
- One value vector representing binary zero.
- One value vector representing binary one.
- One tie-breaking vector.

Binding is implemented using bitwise XOR.

Bundling is implemented using component-wise majority voting. In the case of an exact 4-to-4 tie, the corresponding bit from the tie-breaking vector determines the output.

### Block 2: Parallel Distance Engine

The distance engine compares the encoded query against three stored class prototypes.

For each class:

\[
D_i = \operatorname{popcount}(Q \oplus P_i)
\]

Where:

- \(Q\) is the 128-bit query hypervector.
- \(P_i\) is the corresponding class prototype.
- \(D_i\) is the Hamming distance.

Three independent XOR and population-count datapaths calculate the distances in parallel.

### Block 3: Classifier

The classifier selects the class with the minimum Hamming distance.

The implementation uses strict less-than comparisons to ensure deterministic tie-breaking in favour of the lowest class ID.

Outputs:

- `predicted_class`: 2-bit classification result.
- `minimum_distance`: 8-bit minimum Hamming distance.

---

## 2. Python-Based HDC Model

The Python model performs offline training and generates the hardware configuration files.

### Training configuration

| Parameter | Value |
|---|---:|
| Hypervector dimension | 128 |
| Input features | 8 |
| Number of classes | 3 |
| Training samples per class | 200 |
| Testing samples per class | 100 |
| Item-memory random seed | 42 |
| Dataset random seed | 123 |

### Dataset generation

The synthetic dataset uses the following feature-count distributions:

| Class | Active features |
|---|---:|
| NORMAL | 0–2 |
| WARNING | 3–5 |
| CRITICAL | 6–8 |

The model generates class prototypes through majority bundling of encoded training samples.

### Python classification results

**Test accuracy: 89.00%**

- Correct predictions: 267
- Total test samples: 300

Confusion matrix:

| Actual / Predicted | NORMAL | WARNING | CRITICAL |
|---|---:|---:|---:|
| NORMAL | 98 | 2 | 0 |
| WARNING | 14 | 77 | 9 |
| CRITICAL | 0 | 8 | 92 |

The item-memory seed robustness experiment evaluated seeds 10–19:

| Metric | Result |
|---|---:|
| Mean accuracy | 87.90% |
| Standard deviation | 4.18% |
| Minimum accuracy | 82.33% |
| Maximum accuracy | 94.33% |

The official implementation uses seed 42 rather than selecting the best-performing seed.

**Note:** These results describe a synthetic classification dataset. They do not establish real-world search-and-rescue performance.

---

## 3. RTL Implementation

The hardware was implemented in SystemVerilog.

### RTL source files

| File | Function |
|---|---|
| `raven_encoder.sv` | 8-bit sample to 128-bit hypervector |
| `raven_distance_engine.sv` | Three parallel Hamming-distance engines |
| `raven_classifier.sv` | Minimum-distance class selection |
| `raven_top.sv` | Integrated top-level accelerator |

### Verification files

| File | Function |
|---|---|
| `tb_raven_encoder.sv` | Encoder verification |
| `tb_raven_distance.sv` | Distance-engine verification |
| `tb_raven_classifier.sv` | Classifier verification |
| `tb_raven_top.sv` | Top-level verification |
| `tb_raven_full.sv` | Full dataset verification |
| `tb_raven_wave.sv` | Waveform generation testbench |

### RTL design characteristics

- Fully combinational datapath.
- No inferred sequential registers.
- No clock or reset interface.
- No inferred memories in the synthesized design.
- Parallel distance calculations.
- Parameterized-width concepts implemented using fixed 128-bit hypervectors.

---

## 4. Functional Verification Using Verilator

Verilator was used to compile and simulate the SystemVerilog implementation.

The Python-generated test vectors were used to compare hardware outputs against the reference model.

### Full dataset verification

| Metric | Result |
|---|---:|
| Total test vectors | 300 |
| Passed | 300 |
| Failed | 0 |
| RTL–Python agreement | 100% |

**Verification result: RTL-PYTHON EXACT MATCH**

This means all 300 RTL outputs matched the corresponding Python model outputs. It does not mean the classifier has 100% classification accuracy; the Python model achieved 89% on the synthetic test dataset.

### Waveform generation

A dedicated Verilator waveform simulation was performed with VCD tracing enabled.

The waveform captures:

- Input sample.
- 128-bit encoded query hypervector.
- NORMAL Hamming distance.
- WARNING Hamming distance.
- CRITICAL Hamming distance.
- Predicted class.
- Minimum distance.

Output file:

`raven_wave.vcd`

The design is combinational, so the waveforms show signal propagation following input changes rather than clocked execution cycles.

---

## 5. ASIC Physical Design Using OpenLane

The verified RTL was taken through the OpenLane 1.0.2 physical-design flow using the SkyWater Sky130A PDK.

### Technology configuration

| Parameter | Value |
|---|---|
| PDK | Sky130A |
| Standard-cell library | sky130_fd_sc_hd |
| Flow | OpenLane 1.0.2 |
| Synthesis engine | Yosys |
| Physical implementation | OpenROAD |
| Layout generation | Magic / KLayout |
| Verification | DRC, LVS and related flow checks |

### Physical-design stages completed

1. RTL synthesis.
2. Static timing analysis.
3. Floorplanning.
4. Pin placement.
5. Tap and decap insertion.
6. Power distribution network generation.
7. Global placement.
8. Detailed placement.
9. Clock-tree synthesis flow stage.
10. Resizer.
11. Global routing.
12. Detailed routing.
13. Parasitic extraction.
14. Multi-corner timing analysis.
15. GDSII generation.
16. Layout XOR comparison.
17. LVS and physical verification stages.

The flow completed successfully.

**Important:** The design itself is clockless. OpenLane nevertheless executed clock-related flow stages because of its configured flow sequence. Clock-related timing metrics should not be interpreted as a meaningful operating frequency for this combinational architecture.

---

## 6. ASIC Implementation Results

The following values are taken from the completed OpenLane run's metrics report.

### Physical area

| Metric | Result |
|---|---:|
| Die area | 0.028992 mm² |
| Core area | 0.023402 mm² |
| Synthesized cell count | 1,216 |
| Total physical cells | 3,450 |
| Standard-cell density metric | 46,702 cells/mm² |
| Total wire length | 33,056 |
| Vias | 8,618 |

The total physical cell count includes physical-only cells such as decaps, well taps, fill cells and diodes. It should not be confused with the synthesized logic-cell count.

### Timing

| Metric | Result |
|---|---:|
| Reported critical path | 9.7 ns |
| Configured clock period | 20 ns |
| Reported suggested frequency | 50 MHz |

**Timing qualification:** The design has no clock and the flow did not use a complete, application-specific set of input/output timing constraints. The reported critical-path figure is a preliminary flow metric, not a validated maximum operating frequency or guaranteed end-to-end latency.

### Power

The flow reported extremely small internal and switching power estimates.

These values are not suitable for making power-efficiency claims because realistic input activity and application-specific switching assumptions were not established.

A dedicated power-analysis campaign with representative activity data is required before publishing meaningful power figures.

---

## 7. Physical Verification Results

The completed physical-design run reported:

| Check | Reported result |
|---|---:|
| Detailed-route DRC violations | 0 |
| Magic DRC violations | 0 |
| Magic/KLayout XOR differences | 0 |
| Typical-corner setup violations | 0 |
| Typical-corner hold violations | 0 |
| LVS total errors | 0 |
| CVC total errors | 0 |

The flow also reported no typical-corner maximum slew, fanout or capacitance violations.

These are results from the completed OpenLane run. They do not constitute fabrication qualification, independent signoff or silicon validation.

---

Additional project artifacts include:

- RTL source files.
- Python HDC model.
- Training and validation scripts.
- Item-memory HEX file.
- Class-prototype HEX file.
- Test-vector HEX files.
- RTL waveform VCD.
- OpenLane run reports.
- 2.5D layout visualization, where separately generated.

The GDSII file contains the physical layout generated by the Sky130A implementation flow. The 2.5D view is a visualization of the physical implementation, not a separate fabrication or silicon-validation result.

---

## 9. Reproducing the Project

### Python environment

Activate the Python environment:

```bash
cd ~/Raven_HDC
source .venv/bin/activate
```

Run the Python validation:

```bash
python python/raven_validate.py
```

Generate the hardware HEX data:

```bash
python python/raven_export_hex.py
```

Generate the test vectors:

```bash
python python/raven_export_test_vectors.py
```

### Verilator functional simulation

```bash
verilator --binary --timing -Wall -Wno-fatal \
--Mdir obj_dir \
--top-module tb_raven_full \
raven_encoder.sv \
raven_distance_engine.sv \
raven_classifier.sv \
raven_top.sv \
tb_raven_full.sv
```

Run:

```bash
./obj_dir/Vtb_raven_full
```

### Waveform simulation

```bash
verilator --binary --timing --trace -Wall -Wno-fatal \
--Mdir obj_dir_wave \
--top-module tb_raven_wave \
raven_encoder.sv \
raven_distance_engine.sv \
raven_classifier.sv \
raven_top.sv \
tb_raven_wave.sv
```

Run:

```bash
./obj_dir_wave/Vtb_raven_wave
```

Open the generated waveform using GTKWave:

```bash
gtkwave raven_wave.vcd
```

### ASIC implementation

The physical-design flow was executed using the existing classic OpenLane environment:

```bash
cd ~/OpenLane
make mount
```

Inside the OpenLane container:

```bash
cd /openlane
./flow.tcl -design designs/RAVEN_HDC
```

The exact final run reports and archived artifacts should be used when reproducing or auditing the implementation.

---

## 10. Design Limitations and Future Work

RAVEN-HDC V1.0 establishes a working hardware implementation of a binary HDC classifier. Several further steps are necessary before claiming a deployment-ready accelerator.

Potential future work:

- Gate-level functional simulation using the mapped Sky130 standard-cell netlist.
- More complete input/output timing constraints.
- Activity-based power estimation.
- Hardware testing on an FPGA or fabricated silicon.
- Validation using real sensor datasets.
- Evaluation across additional feature distributions.
- Area, latency and energy comparisons against alternative classifiers.

These are future extensions, not features claimed by V1.0.

---

## 11. Project Summary

RAVEN-HDC demonstrates an end-to-end hardware implementation workflow for a binary Hyperdimensional Computing inference engine.

The project covers:

- HDC algorithm development in Python.
- Offline prototype training.
- SystemVerilog RTL architecture.
- Parallel Hamming-distance computation.
- Verilator functional verification.
- RTL waveform generation.
- Yosys synthesis.
- OpenLane physical implementation.
- Sky130A standard-cell mapping.
- GDSII generation and physical verification.

**RAVEN-HDC V1.0 has completed its RTL-to-GDS implementation flow.**

It is a physical-design implementation supported by functional RTL/Python equivalence results, not a fabricated or silicon-validated ASIC.

---

*Project: RAVEN-HDC*  
*Architecture: Binary Hyperdimensional Computing*  
*Implementation: SystemVerilog*  
*Verification: Python + Verilator*  
*ASIC Flow: OpenLane 1.0.2*  
*Technology: Sky130A*

**Author**
Pranav J
