# CCCV Charge-Cycle Decision Traceability

Scope: architecture review only. No production code changes.
Governing contracts:
- [scripts/output/cccv_state_machine_contract_20260626_160312.md](scripts/output/cccv_state_machine_contract_20260626_160312.md)
- [scripts/output/cccv_ownership_review_20260626_162352.md](scripts/output/cccv_ownership_review_20260626_162352.md)

## Decision Traceability

### CC->CV transition
- State produced by:
  - [pybamm_cell_model.py](pybamm_cell_model.py) produces cell voltage state
  - [parallel_pack_block.py](parallel_pack_block.py) carries pack-coupled cell states
  - [simulation_engine.py](simulation_engine.py) reads `va`, `vb`, and derives `v_max`
- State interpreted by:
  - [simulation_engine.py](simulation_engine.py)
- Final owner:
  - Simulator

### CV taper termination
- State produced by:
  - [pybamm_cell_model.py](pybamm_cell_model.py) produces voltage/current response
  - [parallel_pack_block.py](parallel_pack_block.py) applies pack current sharing
  - [simulation_engine.py](simulation_engine.py) reads `va`, `vb`, `ia`, `ib` and derives `v_avg`, `i_avg_abs`
- State interpreted by:
  - [simulation_engine.py](simulation_engine.py)
- Final owner:
  - Simulator

### Safety termination
- State produced by:
  - [pybamm_cell_model.py](pybamm_cell_model.py) produces per-cell voltage state
  - [parallel_pack_block.py](parallel_pack_block.py) carries coupled cell states
  - [simulation_engine.py](simulation_engine.py) derives `v_max`
- State interpreted by:
  - [simulation_engine.py](simulation_engine.py)
- Final owner:
  - Simulator

### Generic boundary termination
- State produced by:
  - [pybamm_cell_model.py](pybamm_cell_model.py) produces SOC/voltage state
  - [parallel_pack_block.py](parallel_pack_block.py) exposes SOC outputs and current-sharing context
  - [simulation_engine.py](simulation_engine.py) reads SOC/voltage traces
- State interpreted by:
  - [simulation_engine.py](simulation_engine.py)
- Final owner:
  - Simulator

### Winner selection
- Candidate states produced by:
  - generic boundary candidate in [simulation_engine.py](simulation_engine.py)
  - CV taper candidate in [simulation_engine.py](simulation_engine.py)
  - safety candidate in [simulation_engine.py](simulation_engine.py)
- Candidate states interpreted by:
  - [simulation_engine.py](simulation_engine.py)
- Final owner:
  - Simulator

## Arbitrator Table

| Decision | Final Owner |
|---|---|
| CC->CV transition | Simulator |
| CV taper termination | Simulator |
| Safety termination | Simulator |
| Generic boundary termination | Simulator |
| Winner selection | Simulator |

## Invariant

Only `simulation_engine.py` may select the winning charge-cycle outcome.
