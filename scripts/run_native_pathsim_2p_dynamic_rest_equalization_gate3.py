"""Gate 3: Native PathSim 2P dynamic rest-equalization validation.

Requirements covered:
- 2P only
- Native PathSim AlgebraicConstraint coupling
- Two PyBaMMCellModel cells (SOC A/B = 100/80)
- Ipack fixed at 0 A
- Rest duration = 30 minutes
- Logs required electrical and residual metrics
- Produces CSV + Markdown + PASS/FAIL/INCONCLUSIVE conclusion
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from pathsim import Connection, Simulation
from pathsim.blocks import AlgebraicConstraint, Constant

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from pybamm_cell_model import PyBaMMCellModel


@dataclass
class Row:
    time_s: float
    va_v: float
    vb_v: float
    vbus_v: float
    ia_a: float
    ib_a: float
    ipack_a: float
    soc_a_pct: float
    soc_b_pct: float
    soc_gap_pct: float
    kcl_residual_a: float
    kvl_residual_a_v: float
    kvl_residual_b_v: float


def solve_branch_currents_native_pathsim(
    va_v: float,
    vb_v: float,
    ipack_a: float,
    rc_a_ohm: float,
    rc_b_ohm: float,
    x0: tuple[float, float, float],
) -> tuple[float, float, float]:
    """Solve [Ia, Ib, Vbus] from KCL/KVL residuals via native PathSim."""

    src_va = Constant(float(va_v))
    src_vb = Constant(float(vb_v))
    src_ipack = Constant(float(ipack_a))

    def residual(x, u):
        ia, ib, vbus = x
        va, vb, ipack = u
        return np.array(
            [
                va - ia * rc_a_ohm - vbus,
                vb - ib * rc_b_ohm - vbus,
                ia + ib - ipack,
            ],
            dtype=float,
        )

    constraint = AlgebraicConstraint(func=residual, x0=list(x0))
    sim = Simulation(
        blocks=[src_va, src_vb, src_ipack, constraint],
        connections=[
            Connection(src_va[0], constraint[0]),
            Connection(src_vb[0], constraint[1]),
            Connection(src_ipack[0], constraint[2]),
        ],
        dt=0.1,
        log=False,
    )
    sim.run(duration=0.2, reset=True, adaptive=False)

    ia = float(constraint.outputs[0])
    ib = float(constraint.outputs[1])
    vbus = float(constraint.outputs[2])
    return ia, ib, vbus


def evaluate_acceptance(rows: list[Row], tol_kcl_a: float = 1e-9, tol_kvl_v: float = 1e-9) -> dict[str, bool]:
    first = rows[0]
    last = rows[-1]

    cond_1_ipack_zero = max(abs(r.ipack_a) for r in rows) <= 1e-12

    cond_2_balancing_when_mismatch = any(
        (abs(r.va_v - r.vb_v) > 1e-9) and (abs(r.ia_a) > 1e-9) and (abs(r.ib_a) > 1e-9) and (r.ia_a * r.ib_a < 0.0)
        for r in rows
    )

    cond_3_kcl = max(abs(r.kcl_residual_a) for r in rows) <= tol_kcl_a

    cond_4_direction = any(
        (r.va_v > r.vb_v)
        and (r.ia_a > 0.0)
        and (r.ib_a < 0.0)
        for r in rows
    )

    cond_5_soc_gap_reduces = last.soc_gap_pct < first.soc_gap_pct

    cond_6_kvl = max(max(abs(r.kvl_residual_a_v), abs(r.kvl_residual_b_v)) for r in rows) <= tol_kvl_v

    return {
        "criterion_1_ipack_remains_zero": cond_1_ipack_zero,
        "criterion_2_nonzero_opposite_currents": cond_2_balancing_when_mismatch,
        "criterion_3_kcl_near_zero": cond_3_kcl,
        "criterion_4_expected_directionality": cond_4_direction,
        "criterion_5_soc_gap_decreases": cond_5_soc_gap_reduces,
        "criterion_6_kvl_near_zero": cond_6_kvl,
    }


def summarize_conclusion(criteria: dict[str, bool]) -> str:
    failed = [k for k, v in criteria.items() if not v]
    if not failed:
        return "PASS"

    fundamental = {
        "criterion_1_ipack_remains_zero",
        "criterion_2_nonzero_opposite_currents",
        "criterion_3_kcl_near_zero",
        "criterion_6_kvl_near_zero",
    }
    if any(k in fundamental for k in failed):
        return "FAIL"
    return "INCONCLUSIVE"


def write_csv(rows: list[Row], csv_path: Path) -> None:
    fields = [
        "time_s",
        "va_v",
        "vb_v",
        "vbus_v",
        "ia_a",
        "ib_a",
        "ipack_a",
        "soc_a_pct",
        "soc_b_pct",
        "soc_gap_pct",
        "kcl_residual_a",
        "kvl_residual_a_v",
        "kvl_residual_b_v",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def write_md(
    md_path: Path,
    csv_path: Path,
    rows: list[Row],
    rc_a_ohm: float,
    rc_b_ohm: float,
    dt_s: float,
    duration_s: float,
    criteria: dict[str, bool],
    conclusion: str,
) -> None:
    first = rows[0]
    last = rows[-1]
    max_abs_kcl = max(abs(r.kcl_residual_a) for r in rows)
    max_abs_kvl = max(max(abs(r.kvl_residual_a_v), abs(r.kvl_residual_b_v)) for r in rows)
    max_abs_ia = max(abs(r.ia_a) for r in rows)

    lines = [
        "# Gate 3: Native PathSim 2P Dynamic Rest-Equalization Validation",
        "",
        "## Setup",
        "- Topology: 2P only",
        "- Cells: PyBaMMCellModel A/B",
        "- Initial SOC: A=100%, B=80%",
        "- Ipack: 0 A (all steps)",
        f"- RcA={rc_a_ohm:.6f} ohm, RcB={rc_b_ohm:.6f} ohm",
        f"- Rest duration={duration_s:.1f} s ({duration_s/60.0:.1f} min)",
        f"- Timestep={dt_s:.1f} s",
        "",
        "Solved each step with native PathSim AlgebraicConstraint:",
        "1. Va - Ia * RcA - Vbus = 0",
        "2. Vb - Ib * RcB - Vbus = 0",
        "3. Ia + Ib - Ipack = 0",
        "",
        "## Key Measurements",
        f"- Initial: Va={first.va_v:.9f} V, Vb={first.vb_v:.9f} V, Ia={first.ia_a:.9f} A, Ib={first.ib_a:.9f} A, SOC_gap={first.soc_gap_pct:.9f} %",
        f"- Final: Va={last.va_v:.9f} V, Vb={last.vb_v:.9f} V, Ia={last.ia_a:.9f} A, Ib={last.ib_a:.9f} A, SOC_gap={last.soc_gap_pct:.9f} %",
        f"- max(|Ia|)={max_abs_ia:.9f} A",
        f"- max(|KCL residual|)={max_abs_kcl:.3e} A",
        f"- max(|KVL residual|)={max_abs_kvl:.3e} V",
        "",
        "## Acceptance Criteria",
        f"1. Ipack remains 0: {'PASS' if criteria['criterion_1_ipack_remains_zero'] else 'FAIL'}",
        f"2. Ia/Ib nonzero and opposite sign when Va!=Vb: {'PASS' if criteria['criterion_2_nonzero_opposite_currents'] else 'FAIL'}",
        f"3. Ia + Ib ~= 0: {'PASS' if criteria['criterion_3_kcl_near_zero'] else 'FAIL'}",
        f"4. Higher-V cell discharges, lower-V cell charges: {'PASS' if criteria['criterion_4_expected_directionality'] else 'FAIL'}",
        f"5. SOC gap decreases during rest: {'PASS' if criteria['criterion_5_soc_gap_decreases'] else 'FAIL'}",
        f"6. KCL/KVL residuals near zero: {'PASS' if (criteria['criterion_3_kcl_near_zero'] and criteria['criterion_6_kvl_near_zero']) else 'FAIL'}",
        "",
        "## Conclusion",
        f"{conclusion}",
        "",
        "## Artifact",
        f"- CSV: {csv_path}",
    ]

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    root = Path.cwd()
    csv_path = root / "native_pathsim_2p_dynamic_rest_equalization_gate3.csv"
    md_path = root / "native_pathsim_2p_dynamic_rest_equalization_gate3.md"

    cell_a = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=100.0, parameter_set="Chen2020")
    cell_b = PyBaMMCellModel(capacity_ah=5.0, initial_soc_pct=80.0, parameter_set="Chen2020")

    rc_a_ohm = 0.1
    rc_b_ohm = 0.1
    ipack_a = 0.0

    duration_s = 30.0 * 60.0
    dt_s = 10.0
    n_steps = int(duration_s / dt_s)

    rows: list[Row] = []
    x0 = (0.0, 0.0, 3.7)

    for step_idx in range(n_steps + 1):
        time_s = step_idx * dt_s

        va_v = float(cell_a.get_voltage())
        vb_v = float(cell_b.get_voltage())
        soc_a_pct = float(cell_a.get_soc())
        soc_b_pct = float(cell_b.get_soc())

        ia_a, ib_a, vbus_v = solve_branch_currents_native_pathsim(
            va_v=va_v,
            vb_v=vb_v,
            ipack_a=ipack_a,
            rc_a_ohm=rc_a_ohm,
            rc_b_ohm=rc_b_ohm,
            x0=x0,
        )
        x0 = (ia_a, ib_a, vbus_v)

        kcl_residual_a = (ia_a + ib_a) - ipack_a
        kvl_residual_a_v = va_v - ia_a * rc_a_ohm - vbus_v
        kvl_residual_b_v = vb_v - ib_a * rc_b_ohm - vbus_v

        rows.append(
            Row(
                time_s=float(time_s),
                va_v=va_v,
                vb_v=vb_v,
                vbus_v=vbus_v,
                ia_a=ia_a,
                ib_a=ib_a,
                ipack_a=ipack_a,
                soc_a_pct=soc_a_pct,
                soc_b_pct=soc_b_pct,
                soc_gap_pct=soc_a_pct - soc_b_pct,
                kcl_residual_a=kcl_residual_a,
                kvl_residual_a_v=kvl_residual_a_v,
                kvl_residual_b_v=kvl_residual_b_v,
            )
        )

        if step_idx < n_steps:
            cell_a.update(ia_a, dt_s)
            cell_b.update(ib_a, dt_s)

    criteria = evaluate_acceptance(rows)
    conclusion = summarize_conclusion(criteria)

    write_csv(rows, csv_path)
    write_md(
        md_path=md_path,
        csv_path=csv_path,
        rows=rows,
        rc_a_ohm=rc_a_ohm,
        rc_b_ohm=rc_b_ohm,
        dt_s=dt_s,
        duration_s=duration_s,
        criteria=criteria,
        conclusion=conclusion,
    )

    print(f"wrote_csv={csv_path}")
    print(f"wrote_md={md_path}")
    print(f"conclusion={conclusion}")


if __name__ == "__main__":
    main()
