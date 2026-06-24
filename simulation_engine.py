"""Simulation engine for charge/discharge cycles and termination handling."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from pathsim import Simulation


@dataclass
class SimulationResult:
    """Container for traces and termination metadata."""

    time_trace: List[float] = field(default_factory=list)
    ia_trace: List[float] = field(default_factory=list)
    ib_trace: List[float] = field(default_factory=list)
    soc_a_trace: List[float] = field(default_factory=list)
    soc_b_trace: List[float] = field(default_factory=list)
    cycle_index_trace: List[int] = field(default_factory=list)
    stop_reason: str = ""
    cycle_reasons: List[str] = field(default_factory=list)
    completed_cycles: int = 0


def _record_step(
    sim: Simulation,
    pack_block,
    dt: float,
    elapsed: float,
    result: SimulationResult,
    cycle_index: int,
) -> float:
    """Advance one timestep and append outputs into trace arrays."""
    sim.timestep(dt=dt, adaptive=False)
    elapsed += dt

    ia = float(pack_block.outputs[0])
    ib = float(pack_block.outputs[1])
    soc_a = float(pack_block.outputs[2])
    soc_b = float(pack_block.outputs[3])

    result.time_trace.append(elapsed)
    result.ia_trace.append(ia)
    result.ib_trace.append(ib)
    result.soc_a_trace.append(soc_a)
    result.soc_b_trace.append(soc_b)
    result.cycle_index_trace.append(int(cycle_index))

    return elapsed


def _cycle_end_reason(
    is_discharge: bool,
    soc_a: float,
    soc_b: float,
    soc_lower_bound: float,
    soc_upper_bound: float,
) -> str:
    """Return cycle end reason, or empty string when cycle should continue."""
    if is_discharge and (soc_a <= soc_lower_bound or soc_b <= soc_lower_bound):
        return f"Discharge end: at least one cell reached lower SOC bound ({soc_lower_bound:.1f}%)"
    if (not is_discharge) and (soc_a >= soc_upper_bound and soc_b >= soc_upper_bound):
        return f"Charge end: both cells reached upper SOC bound ({soc_upper_bound:.1f}%)"
    return ""


def _get_current_soc(pack_block) -> tuple[float, float]:
    """Read latest SOC values from block outputs."""
    soc_a = float(pack_block.outputs[2])
    soc_b = float(pack_block.outputs[3])
    return soc_a, soc_b


def _current_for_cycle(base_current: float, cycle_idx: int, alternate: bool) -> float:
    """Generate signed pack current for each cycle."""
    if not alternate:
        return float(base_current)
    if cycle_idx % 2 == 0:
        return float(base_current)
    return -float(base_current)


def _print_cycle_debug(cycle_idx: int, phase: str, soc_a: float, soc_b: float, direction: str) -> None:
    """Print cycle boundary SOC to verify state continuity across cycles."""
    print(
        f"[Cycle {cycle_idx + 1} {direction}] {phase}: "
        f"SOC_A={soc_a:.3f}%, SOC_B={soc_b:.3f}%"
    )


def run_simulation(
    blocks,
    connections,
    current_source,
    parallel_pack,
    dt: float,
    simulation_mode: str,
    sim_duration: float | None,
    max_cycle_time: float | None,
    pack_current: float,
    cycle_count: int = 1,
    alternate_charge_discharge: bool = False,
    soc_lower_bound: float = 0.0,
    soc_upper_bound: float = 100.0,
) -> SimulationResult:
    """
    Execute pack simulation for fixed-time or cycle mode.

    Supports:
    - charge/discharge full-cycle termination
    - multiple cycle loop
    - termination conditions per cycle
    """
    result = SimulationResult()

    sim = Simulation(blocks, connections=connections, dt=dt)
    sim.reset(0.0)

    elapsed = 0.0

    if simulation_mode == "Fixed Time Mode":
        if sim_duration is None:
            raise ValueError("Fixed Time Mode requires sim_duration.")
        n_steps = int(float(sim_duration) / float(dt))
        for _ in range(n_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=1)
        result.stop_reason = "Fixed duration reached"
        result.completed_cycles = 1
        return result

    if abs(float(pack_current)) < 1e-12:
        raise ValueError("Full Cycle Mode requires non-zero pack current.")
    if max_cycle_time is None:
        raise ValueError("Full Cycle Mode requires max_cycle_time.")

    soc_lower_bound = max(0.0, min(100.0, float(soc_lower_bound)))
    soc_upper_bound = max(0.0, min(100.0, float(soc_upper_bound)))
    if soc_lower_bound >= soc_upper_bound:
        raise ValueError("SOC bounds must satisfy lower < upper.")

    max_steps = int(float(max_cycle_time) / float(dt))
    cycle_count = max(1, int(cycle_count))

    for cycle_idx in range(cycle_count):
        cycle_current = _current_for_cycle(pack_current, cycle_idx, alternate_charge_discharge)
        current_source.current = float(cycle_current)
        is_discharge = cycle_current > 0.0
        direction = "Discharge" if is_discharge else "Charge"

        # If a cycle starts exactly at the boundary, mark it complete and continue.
        start_soc_a, start_soc_b = _get_current_soc(parallel_pack)
        _print_cycle_debug(cycle_idx, "Cycle Start", start_soc_a, start_soc_b, direction)
        start_reason = _cycle_end_reason(
            is_discharge,
            start_soc_a,
            start_soc_b,
            soc_lower_bound,
            soc_upper_bound,
        )
        if start_reason:
            _print_cycle_debug(cycle_idx, "Cycle End", start_soc_a, start_soc_b, direction)
            result.cycle_reasons.append(
                f"Cycle {cycle_idx + 1} ({direction}): start boundary reached ({start_reason})"
            )
            result.completed_cycles = cycle_idx + 1
            result.stop_reason = start_reason
            continue

        cycle_reason = ""
        for _ in range(max_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=cycle_idx + 1)

            soc_a = result.soc_a_trace[-1]
            soc_b = result.soc_b_trace[-1]
            cycle_reason = _cycle_end_reason(
                is_discharge,
                soc_a,
                soc_b,
                soc_lower_bound,
                soc_upper_bound,
            )
            if cycle_reason:
                break

        if not cycle_reason:
            cycle_reason = "Max cycle time reached"

        end_soc_a, end_soc_b = _get_current_soc(parallel_pack)
        _print_cycle_debug(cycle_idx, "Cycle End", end_soc_a, end_soc_b, direction)
        result.cycle_reasons.append(f"Cycle {cycle_idx + 1} ({direction}): {cycle_reason}")

        if cycle_reason == "Max cycle time reached":
            result.completed_cycles = cycle_idx + 1
            result.stop_reason = cycle_reason
            break

        result.completed_cycles = cycle_idx + 1
        result.stop_reason = cycle_reason

    if cycle_count > 1:
        result.stop_reason = (
            f"{result.completed_cycles}/{cycle_count} cycles completed. "
            f"Last: {result.stop_reason}"
        )

    return result
