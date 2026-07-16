# Gate N6: Adapter + PyBaMMCellModel Wrapper Coupling Design

## Purpose
Document the exact PyBaMMCellModel public contract that the Sequence A adapter uses and define the integration plan for Gate N6.

This is not a design for a new wrapper.
This is a contract audit followed by an adapter coupling implementation plan.

## Wrapper Contract (Observed from Source)

### Constructor
```python
PyBaMMCellModel(
    capacity_ah: float,
    initial_soc_pct: float,
    resistance_offset_ohm: float = 0.0,
    parameter_set: str = "Chen2020",
    parameter_overrides: dict | None = None,
    model_options: dict | None = None,
    model_config: dict | None = None,
)
```
- Builds a PyBaMM DFN simulation internally.
- Current is registered as a runtime input parameter named `Cell current [A]`.
- No external voltage input is accepted at construction time.

### State update
```python
cell.update(current: float, dt: float) -> None
```
- Steps the DFN simulation forward by `dt` seconds at the given `current`.
- Updates internal voltage and SOC state.
- **No voltage-driven variant exists.**

### Outputs (read after update)
```python
cell.get_voltage() -> float   # terminal voltage [V]
cell.get_soc()     -> float   # SOC [%]
cell.get_capacity()-> float   # capacity [Ah]
cell.get_resistance()-> float # effective resistance [Ohm]
```

### Interpretation
- Contract is: `I -> cell physics -> V`
- Not: `V -> cell physics -> I`
- Branch currents must be solved externally, then injected via `update(current, dt)`.

## Sign Convention
- Positive current means discharge (current flows from cell into bus).
- Negative current means charge (current flows from bus into cell).
- At `Ipack = 0`, if `Va > Vb`: expected `Ia > 0` and `Ib < 0`.

## Sequence A Adapter Coupling Steps
```
t_n:
  Va_n = cell_a.get_voltage()
  Vb_n = cell_b.get_voltage()
  solve: Ia_n, Ib_n, Vbus_n  (KCL/KVL via PathSim AlgebraicConstraint)
  cell_a.update(Ia_n, dt)
  cell_b.update(Ib_n, dt)
t_{n+1}: repeat
```

## Network Equations
- `Ia_n + Ib_n = Ipack_n`
- `Vbus_n = Va_n - Ia_n * RcA`
- `Vbus_n = Vb_n - Ib_n * RcB`

## Adapter Layer Responsibility
- Sample `Va`, `Vb` before each network solve.
- Run PathSim AlgebraicConstraint solve.
- Apply solved currents to wrappers.
- Record KCL/KVL residuals and sign diagnostics.

## Test Setup
- Cell A: `capacity=5.0 Ah`, `initial_soc=100%`, `parameter_set=Chen2020`
- Cell B: `capacity=5.0 Ah`, `initial_soc=80%`, `parameter_set=Chen2020`
- `Ipack = 0 A`
- `RcA = 0.1 ohm`, `RcB = 0.1 ohm`
- Validation window: 600 s
- dt sweep: 0.1, 1.0, 10.0, 60.0 s

## Pass Criteria
1. Wrappers accept `update(Ia, dt)` and `update(Ib, dt)` without interface errors.
2. Non-zero opposite-sign `Ia`, `Ib` when `Va != Vb` and `Ipack = 0`.
3. KCL residual near zero.
4. KVL residuals near zero.
5. Voltage gap decreases without unstable oscillation.
6. No contract change required to the existing `PyBaMMCellModel` wrapper.

## Non-Goals
- No production-pack integration.
- No CurrentSplitter modification.
- No degradation or aging model changes.
- No PyBaMMCellModel contract modification (unless FAIL conclusion requires it).
