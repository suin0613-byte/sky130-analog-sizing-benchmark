# Experiment protocol

## TSA

The 10-dimensional nominal TSA uses five integer parallel multipliers (range 1–256), a reference current in µA (1–800), and the two output devices' widths and lengths. Second-stage widths are 0.42–1.00 µm, lengths are 0.15–1.00 µm, and both are quantized to 0.01 µm. The first-stage unit devices retain W = L = 1 µm. The evaluated device fingers are fixed at one. The ngspice deck uses the SKY130 micrometer geometry convention.

The three electrical stages cover unloaded AC and nominal DC, loaded AC with a 10 pF output capacitor, and a DC sweep for saturation-limited output swing. Nominal DC validity covers measurement completeness, device model voltage validity, and saturation of active MOSFETs. In the representative comparison, the evaluator still attempted all three stages when DC failed.

An initial 6-variable BO and SAC+HER run each reached 1,000 evaluations with no full pass. A separate 4-variable local BO run reused a historical anchor and found 167/500 full passes. This is a different search from the fresh 10-variable BO run in the main table. A repaired 10-variable experiment followed diagnosis of the ngspice execution environment. The RL investigation included observation normalization and a HER-only ablation. The later single-target SAC setup changed the stopping, reward, and exploration controller together, so the comparison does not isolate the effect of any one change.

## FDA

The core is a two-stage fully differential amplifier with a folded-cascode first stage and a second output stage. Symmetric devices share geometry. The final search uses eight integer multipliers (1–256) and four variable pairs of W/L on a 0.01 µm grid. Width and length lie within model bins described in [fda_geometry_bins.json](../data/fda_geometry_bins.json) in centi-µm units. Fixed core unit geometry is W/L = 16/1 µm with one finger. The input pair, top PMOS pair, lower NMOS pair and tail NMOS are among the fixed-unit groups. Tail and output NMOS sizing remain separate.

The initial 17-variable FDA core experiment included five variable bias voltages and ran 256 Sobol plus 744 adaptive BO points. No design passed nominal DC. Another 256-point check under a deterministic physical candidate mapping also produced no DC passes. In the separate 1,000-point bias-generator sweep, the fixed W = L = 1 µm and 100 µA condition produced negative reference-sink voltage for every candidate. These diagnostics motivated generator sizing and topology verification. A separate integrated nominal check showed the fixed bias could support a passing design without supplying that design's optimized geometry as an observation to the final direct-search methods.

The generator creates Va–Ve = (0.600, 1.190, 0.810, 0.870, 0.560) V within 0.1 mV and includes an ideal 100 µA reference sink. The output is evaluated without CMFB or a common-mode servo. Each upper PMOS branch must draw 190–210 µA. The core's device-state/saturation check, bias voltage, branch current, and combined core-plus-generator power are included in the nominal qualification in the final direct-search records.

The AC gain uses the ratio of differential outputs to differential inputs. The unloaded run and the run with 10 pF from each output to ground establish the two −3 dB bandwidths. Power includes the generator's supply. The swing routine uses a differential input sweep and the interval where required devices meet the operating-region criteria.

## Data and scoring conventions

- Each CSV corresponds to one final representative run. Its evaluation index is local to that run. A phase field contains the stored machine-generated proposal or search-stage label when it is available.
- M fields are multipliers. W and L are in µm, IBIAS is in µA, gain is in dB, bandwidth is in Hz, swing is in Vpp, and power is in mW.
- FDA additionally retains the minimum saturation margin in volts, output common mode in volts, and upper branch currents in µA when available.
- Missing metrics stay empty. The nominal DC and full-feasible flags reflect the recorded benchmark gate. ngspice process totals in runs.json come from completion receipts. The reported evaluation budget excludes proposals rejected before evaluation, inherited copies, and virtual HER samples.
- The representative candidate minimizes the count of unmet electrical specifications among DC-valid complete measurements and then maximizes unloaded GBW. Ties select the earliest evaluation. All-method prevalence and first-success comparisons are separate from this best-candidate selection.
- The whole-project audit found 7,227 candidate records for TSA and 13,094 for FDA after deduplicating copied continuations. It includes pilots and diagnostic branches as well as the final runs. Manual measurements lacking a per-candidate ledger were outside that audit. The six CSVs in this release contain the final 7,100 rows used in the main result table.
- Local execution paths, account details, original worker logs and prompts are outside the public data schema.
