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
    va_trace: List[float] = field(default_factory=list)
    vb_trace: List[float] = field(default_factory=list)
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
    va = float(pack_block.cell_a.get_voltage())
    vb = float(pack_block.cell_b.get_voltage())
    soc_a = float(pack_block.outputs[2])
    soc_b = float(pack_block.outputs[3])

    result.time_trace.append(elapsed)
    result.ia_trace.append(ia)
    result.ib_trace.append(ib)
    result.va_trace.append(va)
    result.vb_trace.append(vb)
    result.soc_a_trace.append(soc_a)
    result.soc_b_trace.append(soc_b)
    result.cycle_index_trace.append(int(cycle_index))

    return elapsed


# ===== Charge/CV Control Constants =====
# NOTE: CHARGE_VOLTAGE_TARGET stays below the Chen2020 DFN physical limit (4.2V).
CHARGE_VOLTAGE_TARGET = 4.15
CV_ENTRY_V_PER_CELL = CHARGE_VOLTAGE_TARGET
SAFETY_MAX_CELL_V = 4.2
CV_TAPER_CURRENT_THRESHOLD_A_FRACTION = 0.1
CV_SAFETY_TIMEOUT_S = 1800.0
_CHARGE_CV_MIN_CURRENT_A = 0.01
_CHARGE_CV_PER_CELL_MARGIN_V = max(1e-6, SAFETY_MAX_CELL_V - CHARGE_VOLTAGE_TARGET)
_DISCHARGE_VOLTAGE_CUTOFF_V = 2.5  # DFN voltage cutoff for discharge end (V)


def _calculate_cv_charge_current(
    va: float,
    vb: float,
    cc_current: float,
    capacity_ah: float,
) -> float:
    """
    Calculate proportional CV charge current (pack-level control).
    
    Uses target-based linear control so current tapers as V_avg approaches target:
    I_cv = I_cc * ((V_target - V_avg) / V_margin), clamped to [0, I_cc]
    
    Returns minimum _CHARGE_CV_MIN_CURRENT_A to maintain charging phase.
    """
    v_avg = (va + vb) / 2.0
    voltage_error = CHARGE_VOLTAGE_TARGET - v_avg
    voltage_window = _CHARGE_CV_PER_CELL_MARGIN_V
    
    if voltage_window <= 0:
        return 0.0
    
    ratio = voltage_error / voltage_window
    if ratio <= 0.0:
        i_cv = 0.0
    else:
        i_cv = abs(cc_current) * min(1.0, ratio)
    
    # Clamp to minimum to prevent oscillation
    i_cv = max(i_cv, _CHARGE_CV_MIN_CURRENT_A)
    
    return i_cv


def _calculate_per_cell_cv_currents(
    va: float,
    vb: float,
    ia_nominal: float,
    ib_nominal: float,
    v_limit: float = CHARGE_VOLTAGE_TARGET,
) -> tuple[float, float]:
    """
    Apply per-cell voltage limiting during CV charging.
    
    When a cell exceeds v_limit, reduce its current proportionally.
    Proportional feedback margin: _CHARGE_CV_PER_CELL_MARGIN_V (50mV)
    
    Args:
        va, vb: Cell A and B voltages (V)
        ia_nominal, ib_nominal: Nominal charging currents (A)
        v_limit: Per-cell voltage limit (V)
    
    Returns:
        (ia_adjusted, ib_adjusted): Adjusted currents with per-cell limiting
    """
    ia_adjusted = ia_nominal
    ib_adjusted = ib_nominal
    margin = _CHARGE_CV_PER_CELL_MARGIN_V
    
    # Per-cell feedback: reduce current if cell exceeds limit
    if va > v_limit:
        # Proportional reduction: reaches 0 current at (v_limit + margin)
        over_voltage = va - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ia_adjusted = ia_nominal * reduction_factor
    
    if vb > v_limit:
        # Same proportional reduction for Cell B
        over_voltage = vb - v_limit
        if margin > 0:
            reduction_factor = max(0.0, 1.0 - (over_voltage / margin))
        else:
            reduction_factor = 0.0 if over_voltage > 0 else 1.0
        ib_adjusted = ib_nominal * reduction_factor
    
    return ia_adjusted, ib_adjusted


def _check_cv_termination(
    va: float,
    vb: float,
    ia: float,
    ib: float,
    cv_duration_elapsed: float,
    capacity_ah: float,
    v_target: float = CHARGE_VOLTAGE_TARGET,
) -> str:
    """
    Check CV charging termination conditions.

    Normal success termination:
    - V_avg >= V_target AND I_avg_abs <= taper_current_threshold

    Safety fallback:
    - cv_elapsed > CV_SAFETY_TIMEOUT_S (logged as cv_safety_timeout)

    Returns termination reason or empty string to continue.
    """
    v_avg = (va + vb) / 2.0
    i_avg_abs = abs((ia + ib) / 2.0)
    taper_current_threshold = CV_TAPER_CURRENT_THRESHOLD_A_FRACTION * capacity_ah
    
    # Voltage must reach target first
    if v_avg >= v_target and i_avg_abs <= taper_current_threshold:
        return (
            "cv_taper_current: "
            f"V_avg={v_avg:.3f}V >= {v_target:.2f}V "
            f"AND I_avg_abs={i_avg_abs:.4f}A <= {taper_current_threshold:.4f}A"
        )

    if cv_duration_elapsed > CV_SAFETY_TIMEOUT_S:
        return (
            "cv_safety_timeout: "
            f"cv_elapsed={cv_duration_elapsed:.0f}s > {CV_SAFETY_TIMEOUT_S:.0f}s "
            f"(V_avg={v_avg:.3f}V, I_avg_abs={i_avg_abs:.4f}A)"
        )
    
    return ""


def _cycle_end_reason(
    is_discharge: bool,
    soc_a: float,
    soc_b: float,
    soc_lower_bound: float,
    soc_upper_bound: float,
    va: float = float("nan"),
    vb: float = float("nan"),
) -> str:
    """Return cycle end reason, or empty string when cycle should continue."""
    import math
    if is_discharge:
        if soc_a <= soc_lower_bound or soc_b <= soc_lower_bound:
            return f"Discharge end: at least one cell reached lower SOC bound ({soc_lower_bound:.1f}%)"
        if not math.isnan(va) and not math.isnan(vb):
            if va <= _DISCHARGE_VOLTAGE_CUTOFF_V or vb <= _DISCHARGE_VOLTAGE_CUTOFF_V:
                return f"Discharge end: at least one cell reached voltage cutoff ({_DISCHARGE_VOLTAGE_CUTOFF_V:.2f} V)"
    if not is_discharge:
        if soc_a >= soc_upper_bound or soc_b >= soc_upper_bound:
            return f"Charge end: at least one cell reached upper SOC bound ({soc_upper_bound:.1f}%)"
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
            result.cycle_reasons.append(
                f"Cycle {cycle_idx + 1} ({direction}): start boundary reached ({start_reason})"
            )
            result.completed_cycles = cycle_idx + 1
            result.stop_reason = start_reason
            continue

        cycle_reason = ""
        
        # ===== CC/CV state tracking for charge cycles =====
        cv_mode_active = False
        cv_mode_duration = 0.0
        cc_current_magnitude = abs(cycle_current)
        
        for _ in range(max_steps):
            elapsed = _record_step(sim, parallel_pack, dt, elapsed, result, cycle_index=cycle_idx + 1)

            # ===== Stage 1: Read State =====
            # Gather all voltages, currents, SOC, and derived values
            soc_a = result.soc_a_trace[-1]
            soc_b = result.soc_b_trace[-1]
            va = result.va_trace[-1]
            vb = result.vb_trace[-1]
            ia = result.ia_trace[-1]
            ib = result.ib_trace[-1]
            v_avg = (va + vb) / 2.0
            v_max = max(va, vb)
            i_avg_abs = abs((ia + ib) / 2.0)
            i_pack = ia + ib

            # ===== Stage 2: Phase Evaluation =====
            # Determine CC/CV state and update CV latch
            if not is_discharge:  # Charge cycle only
                # CC->CV transition: target-based per-cell entry
                if cv_mode_active or v_max >= CV_ENTRY_V_PER_CELL:
                    if not cv_mode_active:
                        cv_mode_active = True
                        cv_mode_duration = 0.0
                        print(
                            f"[Cycle {cycle_idx + 1}] CV entry t={elapsed:.1f}s "
                            f"V_avg={v_avg:.4f}V V_max={v_max:.4f}V "
                            f"I_pack={i_pack:.4f}A target={CHARGE_VOLTAGE_TARGET:.4f}V"
                        )
                    cv_mode_duration += dt
                else:
                    cv_mode_duration = 0.0

            # ===== Stage 3: Command Generation =====
            # Generate current command based on phase
            if not is_discharge:  # Charge cycle
                if cv_mode_active:
                    # CV mode: pack-level proportional control
                    i_cv_pack = _calculate_cv_charge_current(va, vb, cc_current_magnitude, parallel_pack.cell_a.capacity_ah)
                    
                    # Calculate nominal per-cell currents using current divider
                    r_a = parallel_pack.cell_a.get_resistance()
                    r_b = parallel_pack.cell_b.get_resistance()
                    i_a_nominal = i_cv_pack * r_b / (r_a + r_b)
                    i_b_nominal = i_cv_pack * r_a / (r_a + r_b)
                    
                    # Apply per-cell feedback limiting
                    i_a_adjusted, i_b_adjusted = _calculate_per_cell_cv_currents(
                        va, vb, i_a_nominal, i_b_nominal, CHARGE_VOLTAGE_TARGET
                    )
                    
                    # Total pack current (sum of adjusted per-cell currents)
                    i_cv_adjusted = i_a_adjusted + i_b_adjusted
                    current_source.current = -i_cv_adjusted  # Negative for charging
                else:
                    # CC mode: constant current
                    current_source.current = float(cycle_current)

            # ===== Stage 4: Termination Candidate Evaluation =====
            # Check all termination conditions and build candidates
            cycle_reason = ""
            termination_logged = False
            
            # Candidate 1: Generic cycle boundary (discharge SOC/voltage, charge SOC)
            cycle_reason = _cycle_end_reason(
                is_discharge,
                soc_a,
                soc_b,
                soc_lower_bound,
                soc_upper_bound,
                va,
                vb,
            )
            
            # Candidate 2: CV taper termination (charge only, when in CV)
            if not is_discharge and cv_mode_active:
                cv_termination_reason = _check_cv_termination(
                    va, vb, ia, ib, cv_mode_duration, parallel_pack.cell_a.capacity_ah
                )
                if cv_termination_reason:
                    cycle_reason = cv_termination_reason
                    print(
                        f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                        f"reason={cv_termination_reason} "
                        f"I_cell_avg_abs={i_avg_abs:.4f}A I_pack={i_pack:.4f}A"
                    )
                    termination_logged = True

            # Candidate 3: Safety termination (charge only, any phase)
            if not is_discharge and v_max >= SAFETY_MAX_CELL_V:
                cycle_reason = (
                    "charge_safety_max_cell_v: "
                    f"V_max={v_max:.4f}V >= {SAFETY_MAX_CELL_V:.4f}V"
                )
                print(
                    f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                    f"reason={cycle_reason} I_pack={i_pack:.4f}A"
                )
                termination_logged = True

            # ===== Stage 5: Arbitration =====
            # Apply winning termination reason (already selected above via overwrite precedence)
            if cycle_reason and (not is_discharge) and (not termination_logged):
                print(
                    f"[Cycle {cycle_idx + 1}] Charge termination t={elapsed:.1f}s "
                    f"reason={cycle_reason} I_cell_avg_abs={i_avg_abs:.4f}A I_pack={i_pack:.4f}A"
                )
            
            # ===== Stage 6: Apply Result =====
            # Break cycle if termination reason exists, otherwise continue to next step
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

        # B2 lifecycle transition: rebuild DFN simulations from final per-cell solutions.
        # This prevents reusing event-terminated solutions directly via step(...) in next cycle.
        if cycle_idx < cycle_count - 1:
            for cell_model in (parallel_pack.cell_a, parallel_pack.cell_b):
                if hasattr(cell_model, "reinitialize_from_final_solution"):
                    try:
                        cell_model.reinitialize_from_final_solution()
                    except Exception as exc:
                        print(f"[SimulationEngine] lifecycle transition warning: {exc}")

        result.completed_cycles = cycle_idx + 1
        result.stop_reason = cycle_reason

    if cycle_count > 1:
        result.stop_reason = (
            f"{result.completed_cycles}/{cycle_count} cycles completed. "
            f"Last: {result.stop_reason}"
        )

    return result
