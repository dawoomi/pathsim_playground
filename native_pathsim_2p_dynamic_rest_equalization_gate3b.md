# Gate 3B Native PathSim 2P Mild-Mismatch Validation

## Gate 3A Confirmation
- Confirmed from: /home/dahong/work/pathsim_playground/native_pathsim_2p_dynamic_rest_equalization_gate3.md
- Gate 3A result: PASS (precondition satisfied)

## Setup
- Coupling: Native PathSim AlgebraicConstraint only
- Cells: PyBaMMCellModel A/B
- Capacity mismatch: 5.0Ah / 4.9Ah
- Initial SOC: A=100%, B=100%
- Full cycles requested: 2
- RcA=0.100000 ohm, RcB=0.100000 ohm
- Discharge current=5.000000 A, cutoff=3.200000 V
- Charge current=-5.000000 A, target=4.150000 V
- Rest after discharge=600.0 s
- Rest after charge=600.0 s
- dt=20.0 s, max_phase_time=20000.0 s

## Termination Reasons
- Cycle 1 / discharge: voltage_cutoff
- Cycle 1 / rest_after_discharge: rest_complete
- Cycle 1 / charge: voltage_target
- Cycle 1 / rest_after_charge: rest_complete
- Cycle 2 / discharge: voltage_cutoff
- Cycle 2 / rest_after_discharge: rest_complete
- Cycle 2 / charge: voltage_target
- Cycle 2 / rest_after_charge: rest_complete

## Completion
- Full cycles completed: 2 / 2
- Completion status: COMPLETE

## Key Metrics
- Initial SOC gap [%]: 0.000000000
- Final SOC gap [%]: 0.498866203
- SOC gap decreased: NO
- max(|Ia|) [A]: 2.500000059
- max(|Ib|) [A]: 2.500000240
- max(|KCL residual|) [A]: 9.948e-13
- max(|Vbus/KVL residual|) [V]: 1.661e-13
- Opposite-sign balancing when Va!=Vb: YES

## Max-Cycle-Time Termination
- max-cycle-time termination count: 0
- Resolved: YES

## Conclusion
- Result: INCONCLUSIVE

## Artifacts
- Trace CSV: /home/dahong/work/pathsim_playground/native_pathsim_2p_dynamic_rest_equalization_gate3b.csv
- Phase Summary CSV: /home/dahong/work/pathsim_playground/native_pathsim_2p_dynamic_rest_equalization_gate3b_phase_summary.csv
