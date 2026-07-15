from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pathsim import Connection, Simulation

from current_block import CurrentSource
from pybamm_cell_model import PyBaMMCellModel
from true_parallel_pack_block import TrueParallelPackBlock


@dataclass
class Gate2Config:
    capacity_ah: float = 5.0
    initial_soc_a_pct: float = 100.0
    initial_soc_b_pct: float = 80.0
    pack_current_a: float = 0.0
    rc_a_ohm: float = 0.1
    rc_b_ohm: float = 0.1
    dt_s: float = 30.0
    rest_duration_s: float = 1800.0
    warn_branch_current_a: float = 10.0
    max_branch_current_a: float = 20.0


def _build_output_dir() -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = Path("scripts/output") / f"true_parallel_gate2_smoke_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def _build_pack(config: Gate2Config) -> tuple[CurrentSource, TrueParallelPackBlock, Simulation]:
    cell_a = PyBaMMCellModel(
        capacity_ah=config.capacity_ah,
        initial_soc_pct=config.initial_soc_a_pct,
        parameter_set="Chen2020",
    )
    cell_b = PyBaMMCellModel(
        capacity_ah=config.capacity_ah,
        initial_soc_pct=config.initial_soc_b_pct,
        parameter_set="Chen2020",
    )
    src = CurrentSource(current=config.pack_current_a)
    pack = TrueParallelPackBlock(
        cell_a=cell_a,
        cell_b=cell_b,
        rc_a_ohm=config.rc_a_ohm,
        rc_b_ohm=config.rc_b_ohm,
        warn_branch_current_a=config.warn_branch_current_a,
        max_branch_current_a=config.max_branch_current_a,
    )
    sim = Simulation([src, pack], connections=[Connection(src[0], pack[0])], dt=config.dt_s)
    sim.reset(0.0)
    return src, pack, sim


def _record_row(rows: list[dict[str, float]], t_s: float, pack: TrueParallelPackBlock) -> None:
    rows.append(
        {
            "time_s": float(t_s),
            "ia_a": float(pack.last_cell_a_current_a),
            "ib_a": float(pack.last_cell_b_current_a),
            "ipack_a": float(pack.last_pack_current_a),
            "va_v": float(pack.last_cell_a_voltage_v),
            "vb_v": float(pack.last_cell_b_voltage_v),
            "vbus_v": float(pack.last_bus_voltage_v),
            "soc_a_pct": float(pack.outputs[2]),
            "soc_b_pct": float(pack.outputs[3]),
            "soc_gap_pct": float(pack.outputs[8]),
            "branch_sum_a": float(pack.last_cell_a_current_a + pack.last_cell_b_current_a),
            "branch_sum_mismatch_a": float(pack.last_branch_sum_mismatch_a),
            "vbus_residual_a_v": float(pack.last_cell_a_voltage_v - pack.last_cell_a_current_a * pack.rc_a_ohm - pack.last_bus_voltage_v),
            "vbus_residual_b_v": float(pack.last_cell_b_voltage_v - pack.last_cell_b_current_a * pack.rc_b_ohm - pack.last_bus_voltage_v),
        }
    )


def _write_csv(csv_path: Path, rows: list[dict[str, float]]) -> None:
    if not rows:
        raise ValueError("No rows captured for Gate 2 output")
    with csv_path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _build_summary(config: Gate2Config, rows: list[dict[str, float]], csv_path: Path) -> str:
    initial = rows[0]
    final = rows[-1]

    max_abs_ipack = max(abs(float(r["ipack_a"])) for r in rows)
    max_abs_sum_mismatch = max(abs(float(r["branch_sum_mismatch_a"])) for r in rows)
    max_abs_vbus_residual = max(
        max(abs(float(r["vbus_residual_a_v"])), abs(float(r["vbus_residual_b_v"])))
        for r in rows
    )
    max_abs_balancing_current = max(max(abs(float(r["ia_a"])), abs(float(r["ib_a"]))) for r in rows)
    nonzero_balancing_present = any(
        abs(float(r["va_v"]) - float(r["vb_v"])) > 1e-9
        and abs(float(r["ia_a"])) > 1e-9
        and abs(float(r["ib_a"])) > 1e-9
        for r in rows
    )
    opposite_sign_present = any(float(r["ia_a"]) * float(r["ib_a"]) < 0.0 for r in rows)
    soc_a_decreased = float(final["soc_a_pct"]) < float(initial["soc_a_pct"])
    soc_b_increased = float(final["soc_b_pct"]) > float(initial["soc_b_pct"])
    soc_gap_decreased = abs(float(final["soc_gap_pct"])) < abs(float(initial["soc_gap_pct"]))
    pack_zero_ok = max_abs_ipack <= 1e-12
    kcl_ok = max_abs_sum_mismatch <= 1e-9
    vbus_ok = max_abs_vbus_residual <= 1e-9

    passed = all(
        [
            pack_zero_ok,
            nonzero_balancing_present,
            opposite_sign_present,
            kcl_ok,
            soc_a_decreased,
            soc_b_increased,
            soc_gap_decreased,
            vbus_ok,
        ]
    )

    return "\n".join(
        [
            "# Gate 2 True Parallel Rest Equalization Summary",
            "",
            "## Configuration",
            "",
            f"- Capacity per cell [Ah]: {config.capacity_ah}",
            f"- Initial SOC A [%]: {config.initial_soc_a_pct}",
            f"- Initial SOC B [%]: {config.initial_soc_b_pct}",
            f"- External pack current [A]: {config.pack_current_a}",
            f"- RcA [Ohm]: {config.rc_a_ohm}",
            f"- RcB [Ohm]: {config.rc_b_ohm}",
            f"- dt [s]: {config.dt_s}",
            f"- Rest duration [s]: {config.rest_duration_s}",
            "",
            "## Artifacts",
            "",
            f"- CSV: {csv_path}",
            "",
            "## Initial State",
            "",
            f"- Va [V]: {initial['va_v']:.10f}",
            f"- Vb [V]: {initial['vb_v']:.10f}",
            f"- Ia [A]: {initial['ia_a']:.10f}",
            f"- Ib [A]: {initial['ib_a']:.10f}",
            f"- SOC A [%]: {initial['soc_a_pct']:.10f}",
            f"- SOC B [%]: {initial['soc_b_pct']:.10f}",
            f"- SOC gap [%]: {initial['soc_gap_pct']:.10f}",
            "",
            "## Final State",
            "",
            f"- Va [V]: {final['va_v']:.10f}",
            f"- Vb [V]: {final['vb_v']:.10f}",
            f"- Vbus [V]: {final['vbus_v']:.10f}",
            f"- Ia [A]: {final['ia_a']:.10f}",
            f"- Ib [A]: {final['ib_a']:.10f}",
            f"- SOC A [%]: {final['soc_a_pct']:.10f}",
            f"- SOC B [%]: {final['soc_b_pct']:.10f}",
            f"- SOC gap [%]: {final['soc_gap_pct']:.10f}",
            "",
            "## Criteria",
            "",
            f"- Ipack remains 0: {'PASS' if pack_zero_ok else 'FAIL'} (max abs Ipack = {max_abs_ipack:.3e} A)",
            f"- Nonzero opposite-sign branch currents when Va != Vb: {'PASS' if nonzero_balancing_present and opposite_sign_present else 'FAIL'}",
            f"- Ia + Ib approximately equals 0: {'PASS' if kcl_ok else 'FAIL'} (max mismatch = {max_abs_sum_mismatch:.3e} A)",
            f"- SOC_A decreases if Va > Vb: {'PASS' if soc_a_decreased else 'FAIL'}",
            f"- SOC_B increases if Va > Vb: {'PASS' if soc_b_increased else 'FAIL'}",
            f"- SOC gap decreases over rest: {'PASS' if soc_gap_decreased else 'FAIL'}",
            f"- Vbus relation holds: {'PASS' if vbus_ok else 'FAIL'} (max residual = {max_abs_vbus_residual:.3e} V)",
            "",
            "## Diagnostics",
            "",
            f"- Max abs balancing current [A]: {max_abs_balancing_current:.10f}",
            f"- Overall Gate 2 result: {'PASS' if passed else 'FAIL'}",
            "",
        ]
    )


def main() -> None:
    config = Gate2Config()
    out_dir = _build_output_dir()
    csv_path = out_dir / "gate2_true_parallel_rest_equalization.csv"
    md_path = out_dir / "gate2_true_parallel_rest_equalization_summary.md"

    _, pack, sim = _build_pack(config)

    rows: list[dict[str, float]] = []
    elapsed = 0.0
    pack.inputs[0] = config.pack_current_a
    pack.update(0.0)
    _record_row(rows, t_s=elapsed, pack=pack)

    steps = int(round(config.rest_duration_s / config.dt_s))
    for _ in range(steps):
        sim.timestep(dt=config.dt_s, adaptive=False)
        elapsed += config.dt_s
        _record_row(rows, t_s=elapsed, pack=pack)

    _write_csv(csv_path, rows)
    summary_text = _build_summary(config, rows, csv_path=csv_path)
    md_path.write_text(summary_text)

    print(summary_text)
    print(f"CSV saved to: {csv_path}")
    print(f"Summary saved to: {md_path}")


if __name__ == "__main__":
    main()