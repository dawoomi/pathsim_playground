# Gate 3: Native PathSim 2P Dynamic Rest-Equalization Validation

## Setup
- Topology: 2P only
- Cells: PyBaMMCellModel A/B
- Initial SOC: A=100%, B=80%
- Ipack: 0 A (all steps)
- RcA=0.100000 ohm, RcB=0.100000 ohm
- Rest duration=1800.0 s (30.0 min)
- Timestep=10.0 s

Solved each step with native PathSim AlgebraicConstraint:
1. Va - Ia * RcA - Vbus = 0
2. Vb - Ib * RcB - Vbus = 0
3. Ia + Ib - Ipack = 0

## Key Measurements
- Initial: Va=4.198135113 V, Vb=4.042080001 V, Ia=0.780275557 A, Ib=-0.780275557 A, SOC_gap=19.900000000 %
- Final: Va=4.126793114 V, Vb=4.082007902 V, Ia=0.223926060 A, Ib=-0.223926060 A, SOC_gap=13.495661983 %
- max(|Ia|)=0.780275557 A
- max(|KCL residual|)=0.000e+00 A
- max(|KVL residual|)=1.021e-13 V

## Acceptance Criteria
1. Ipack remains 0: PASS
2. Ia/Ib nonzero and opposite sign when Va!=Vb: PASS
3. Ia + Ib ~= 0: PASS
4. Higher-V cell discharges, lower-V cell charges: PASS
5. SOC gap decreases during rest: PASS
6. KCL/KVL residuals near zero: PASS

## Conclusion
PASS

## Artifact
- CSV: /home/dahong/work/pathsim_playground/native_pathsim_2p_dynamic_rest_equalization_gate3.csv
