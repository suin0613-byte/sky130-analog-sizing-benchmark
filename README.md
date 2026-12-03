# SKY130 Analog Sizing Benchmark

BO, RL (SAC), and LLM-guided transistor sizing for a two-stage amplifier (TSA) and a fully differential amplifier (FDA). This research artifact contains the final evaluation records, the scoring and ranking procedure, and representative ngspice experiments.

## Results

| Circuit | Method | Evaluations | DC valid | Full feasible | First full feasible | ngspice starts | Selected design | Unloaded GBW | GBW vs target |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| TSA | BO | 500 | 36 | 2 | 409 | 1,500 | #409 | 23.246 GHz | +132.46% |
| TSA | RL (SAC) | 500 | 139 | 62 | 31 | 1,500 | #412 | 32.390 GHz | +223.90% |
| TSA | LLM | 500 | 477 | 205 | 180 | 1,500 | #397 | 13.488 GHz | +34.88% |
| FDA | BO | 2,700 | 1,128 | 0 | — | 6,663 | #2610 | 27.358 GHz | −13.49% |
| FDA | RL (SAC) | 2,700 | 556 | 0 | — | 7,291 | #2456 | 18.918 GHz | −40.18% |
| FDA | LLM | 200 | 113 | 24 | 148 | 499 | #148 | 32.153 GHz | +1.68% |

The TSA's three representative workflows found fully feasible candidates. The first TSA SAC success occurred during exploration before the first policy update. In the final FDA direct search, BO #2610 missed only unloaded bandwidth, RL (SAC) #2456 missed only gain, and LLM #148 passed every nominal requirement. A separate FDA comparison with a shared device-guidance protocol used different initial conditions. The table reports the final direct-search runs.

Candidate evaluations and ngspice process starts are tracked separately. FDA's early DC screening changes the number of processes per candidate. In the initial equal-budget FDA comparison, all three workflows recorded zero full passes after 500 evaluations each. Final results come from single runs with different budgets, initialization, and tuning histories. The observations support a nominal workflow case study.

![Evaluation trajectories for TSA and FDA](figures/evaluation-traces.png)

The figure shows a different statistic from the table. The line tracks the smallest worst-spec shortfall observed so far among DC-valid candidates with complete measurements. The selected rows in the table prioritize the number of specifications satisfied and then unloaded GBW.

## Benchmark contract

| Constraint | TSA | FDA |
| --- | --- | --- |
| Condition | SKY130 standard, nominal TT, 27 °C, 1.8 V | SKY130 LVT, nominal TT, 27 °C, 1.8 V |
| Input common mode | 0.900 V | 0.785 V |
| Nominal DC | Valid device operation | Valid device operation and fixed-bias/current checks |
| Open-loop gain | ≥60 dB | Differential at 1 Hz ≥70 dB |
| Unloaded −3 dB bandwidth | ≥10 MHz | ≥10 MHz |
| Loaded −3 dB bandwidth | ≥0.5 MHz, 10 pF | ≥0.5 MHz, 10 pF at each output |
| Swing | ≥0.5 Vpp | Differential ≥0.5 Vpp |
| Power | ≤1.5 mW | ≤1.8 mW, including the generator |

TSA sizes ten variables with five integer multiplicities, the bias current, and four second-stage widths and lengths. FDA sizes sixteen variables with eight integer multiplicities and eight W/L variables, tied across symmetric devices. It uses a connected bias generator with an ideal 100 µA reference sink, five fixed bias outputs, and an upper PMOS current target of 190–210 µA per side. The FDA benchmark omits CMFB and phase-margin scoring. Full feasibility is scoped to the nominal electrical/DC contract. See the [protocol and development history](docs/PROTOCOL.md).

Unloaded GBW is the product of linear low-frequency gain and unloaded −3 dB bandwidth. The reference value uses both spec thresholds, yielding 10.000 GHz for TSA and 31.623 GHz for FDA. Within each run, the selected eligible candidate has the fewest missed specifications and then the highest unloaded GBW. This product is distinct from a directly measured unity-gain crossing.

## Reproduce the published data and ranking

Use Python 3.10 or later. The following command needs no simulator, model subscription, or Python packages.

```
python scripts/reproduce_results.py
```

The script validates the counts and ordering of six [evaluation ledgers](data/), checks the required data for passing candidates, and regenerates the table's counts and ranking. Add `--json` for structured output. The ledgers contain 7,100 observations, physical design variables, partial measurements when available, and nominal DC / full-feasible labels. Empty metric fields correspond to absent measurements.

## Replay representative electrical cases

The [benchmarks](benchmarks/) contain three executed decks each for TSA BO #409 and FDA LLM #148, with a portable SKY130 model-library placeholder. Install ngspice and a compatible SKY130 PDK with both standard and LVT models. Use the model library from the installed PDK, typically at `libs.tech/ngspice/sky130.lib.spice`.

```bash
python scripts/run_case.py --circuit tsa --model-library /path/to/sky130.lib.spice --output replay/tsa
python scripts/run_case.py --circuit fda --model-library /path/to/sky130.lib.spice --output replay/fda
```

Each command runs the unloaded, loaded, and swing decks in separate folders and retains the measurements and simulator logs. Add `--prepare-only` to render the decks without launching ngspice. The replay targets representative circuit measurements. The experiment histories include changes to the supervisor and optimization policies, and a complete live replay of the historical policies, training states, and LLM proposals is outside this artifact's scope.

## Workflows and references

- BO uses GP-based prediction and acquisition. FDA stages introduced separate DC/specification prediction and acquisition adjustments. [Efficient Global Optimization](https://doi.org/10.1023/A:1008306431147)
- The RL lineage began with the PPAAS SAC+HER reference. A fixed-target nominal benchmark used observation normalization and a separate HER-off trial before reward and exploration changes. Representative results use SAC without HER. [PPAAS](https://arxiv.org/abs/2507.17003) · [PPAAS code](https://github.com/SeunggeunKimkr/PPAAS) · [SAC](https://proceedings.mlr.press/v80/haarnoja18b.html) · [HER](https://proceedings.neurips.cc/paper_files/paper/2017/hash/453fadbd8a1a3af50a9df4df899537b5-Abstract.html)
- GPT-6.2 Sol supported evaluator development, diagnosis, and experiment supervision. The requested GPT-6 Luna configurations proposed sizes from circuit rules and simulator feedback. Subscription quota and the lack of an API key constrained the live LLM budget.
- The project started from the [Open-Source Analog Circuit Sizing Benchmark Suite](https://github.com/jialinlu/opensource-analog-circuits) and the [LP_OPAMP_130nm TSA circuit reference](https://github.com/velugotiashokkumar/LP_OPAMP_130nm). The FDA topology and bias generator build on Gray et al., *Analysis and Design of Analog Integrated Circuits*, 5th ed., §12.9. [SKY130 PDK documentation](https://skywater-pdk.readthedocs.io/en/main/) · [ngspice documentation](https://ngspice.sourceforge.io/docs.html)
