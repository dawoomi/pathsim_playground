# DFN Voltage Event Audit

## Scope
Audit only. No architecture changes, solver changes, or parameter modifications.

## A. PyBaMM Event Responsible

PyBaMM is the component that prevents the DFN terminal voltage from exceeding approximately 4.20 V in the Chen2020 model. The model registers a terminating event named `Maximum voltage [V]`, and PyBaMM stops the solve when that event is reached.

Direct solve confirmation:
- `termination = event: Maximum voltage [V]`
- `final_voltage = 4.200000000000007 V`

## B. Wrapper Responsible

The wrapper does not clamp voltage.

In [pybamm_cell_model.py](pybamm_cell_model.py), the wrapper:
- builds a PyBaMM DFN simulation
- calls `self._sim.solve(...)` during initialization
- calls `self._sim.step(...)` during `update(current, dt)`
- reads voltage through `get_voltage()`

There is no local code path that clips, saturates, or clamps terminal voltage to 4.20 V.

## C. Simulation Controller Responsible

The simulation controller can stop or transition charge phases based on its own policy checks, but it is not the mechanism that keeps the DFN terminal voltage from exceeding 4.20 V inside PyBaMM.

In [simulation_engine.py](simulation_engine.py), the controller evaluates charge termination conditions and now includes voltage-limit-aware phase logic. That is policy-level control, not voltage clamping.

## D. Combination of Above

The observed behavior is a combination of layers, but the hard stop at the 4.20 V ceiling is driven by PyBaMM event handling.

- PyBaMM event: terminates the DFN solve at the max-voltage surface.
- Wrapper: forwards current into PyBaMM and exposes voltage; it does not clamp.
- Simulation controller: may end the charge phase based on policy, including max-voltage checks.

## 1. Search Results For `Maximum voltage [V]`

Workspace occurrences found in Python files:
- [simulation_engine.py](simulation_engine.py)
- [test_initial_check.py](test_initial_check.py)
- [test_stoichiometry_mapping.py](test_stoichiometry_mapping.py)
- [test_voltage_timing.py](test_voltage_timing.py)
- [test_voltage_termination.py](test_voltage_termination.py)
- [scripts/chen2020_characterization.py](scripts/chen2020_characterization.py)
- [scripts/diagnose_charge_definitions.py](scripts/diagnose_charge_definitions.py)
- [scripts/pack_voltage_debug_plots.py](scripts/pack_voltage_debug_plots.py)
- [scripts/voltage_limit_control_validation.py](scripts/voltage_limit_control_validation.py)

## 2. Chen2020 DFN Events

Using PyBaMM’s Chen2020 parameter set on the DFN model, the registered events are:

| Event name | Trigger expression | Threshold value | Event type |
|---|---|---|---|
| Minimum voltage [V] | `-2.5 + boundary value(boundary value(Positive electrode potential [V]))` | 2.5 V | TERMINATION |
| Maximum voltage [V] | `4.2 - boundary value(boundary value(Positive electrode potential [V]))` | 4.2 V | TERMINATION |
| Minimum voltage switch [V] | `-2.4 + boundary value(boundary value(Positive electrode potential [V]))` | 2.4 V | SWITCH |
| Maximum voltage switch [V] | `-4.3 + boundary value(boundary value(Positive electrode potential [V]))` | 4.3 V | SWITCH |

## 3. Does PyBaMM Terminate The Solve?

Yes.

When the DFN solve reaches `Maximum voltage [V]`, PyBaMM terminates the integration with `termination: event: Maximum voltage [V]`.

The wrapper does not perform the termination itself; it simply passes current into PyBaMM and reads back the resulting solution.

## 4. Wrapper Clamp Check

No wrapper-level voltage clamp was found in [pybamm_cell_model.py](pybamm_cell_model.py).

Relevant behavior:
- `update(current, dt)` steps the PyBaMM simulation
- `get_voltage()` returns the latest solved terminal voltage
- no explicit `min(...)`, `max(...)`, or `clip(...)` logic is used to enforce 4.20 V

## 5. Conclusion

Answer: **A. PyBaMM event responsible**

The 4.20 V ceiling is enforced by the DFN model’s terminating `Maximum voltage [V]` event. The wrapper does not clamp voltage. The simulation controller can stop charge phases by policy, but it is not the mechanism that enforces the PyBaMM terminal-voltage ceiling itself.