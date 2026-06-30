from pathlib import Path
from datetime import datetime
import json
import pandas as pd

from pathsim import Connection
from current_block import CurrentSource
from parallel_pack_block import ParallelPackBlock
from cell_model import LookupCellModel
from cell_profiles import CELL_PROFILES
from simulation_engine import run_simulation


def main() -> None:
    profA = CELL_PROFILES['Mahimahi_T_25C']
    profB = CELL_PROFILES['Cos_25C']
    cell_a = LookupCellModel(
        capacity_ah=profA['capacity_ah'],
        initial_soc_pct=95.0,
        resistance_offset_ohm=0.0,
        soc_dcir_table=profA['soc_dcir_ohm'],
    )
    cell_b = LookupCellModel(
        capacity_ah=profB['capacity_ah'],
        initial_soc_pct=95.0,
        resistance_offset_ohm=0.0,
        soc_dcir_table=profB['soc_dcir_ohm'],
    )

    src = CurrentSource(current=6.1)
    pack = ParallelPackBlock(cell_a=cell_a, cell_b=cell_b)

    result = run_simulation(
        blocks=[src, pack],
        connections=[Connection(src[0], pack[0])],
        current_source=src,
        parallel_pack=pack,
        dt=1.0,
        simulation_mode='Alternating Cycle',
        sim_duration=None,
        max_cycle_time=20000.0,
        pack_current=6.1,
        cycle_count=12,
        alternate_charge_discharge=True,
        soc_lower_bound=20.0,
        soc_upper_bound=80.0,
    )

    art = result.aging_artifacts
    csv_path = Path(art.get('cycle_summary_csv', ''))
    json_path = Path(art.get('aging_summary_json', ''))

    summary = {
        'requested_cycles': 12,
        'completed_cycles': int(result.completed_cycles),
        'stop_reason': result.stop_reason,
        'artifacts': art,
        'checks': {},
    }

    if not csv_path.exists() or not json_path.exists():
        summary['checks'] = {
            'fcc_recorded': False,
            'soh_computed': False,
            'cycle_summary_accumulated': False,
            'csv_integrity_ok': False,
            'reason': 'artifact files not found',
        }
    else:
        df = pd.read_csv(csv_path)
        j = json.loads(json_path.read_text())

        fcc_cols = ['fcc_estimate_a_ah', 'fcc_estimate_b_ah', 'fcc_estimate_pack_ah']
        soh_cols = ['soh_a_pct', 'soh_b_pct', 'soh_pack_pct']

        fcc_recorded = all(c in df.columns for c in fcc_cols) and df[fcc_cols].notna().all().all()
        soh_computed = all(c in df.columns for c in soh_cols) and df[soh_cols].notna().all().all()
        cycle_summary_accumulated = len(df) == result.completed_cycles and len(df) >= 10

        required_cols = [
            'cycle_index', 'direction', 'duration_s', 'throughput_pack_ah',
            'fcc_estimate_pack_ah', 'soh_pack_pct', 'termination_reason',
        ]
        has_required = all(c in df.columns for c in required_cols)
        monotonic_cycle = df['cycle_index'].is_monotonic_increasing if 'cycle_index' in df.columns else False
        unique_cycle = df['cycle_index'].is_unique if 'cycle_index' in df.columns else False
        positive_duration = (df['duration_s'] > 0).all() if 'duration_s' in df.columns else False
        csv_integrity_ok = bool(has_required and monotonic_cycle and unique_cycle and positive_duration)

        summary['checks'] = {
            'fcc_recorded': bool(fcc_recorded),
            'soh_computed': bool(soh_computed),
            'cycle_summary_accumulated': bool(cycle_summary_accumulated),
            'csv_integrity_ok': bool(csv_integrity_ok),
        }
        summary['rows_in_csv'] = int(len(df))
        summary['fcc_pack_stats'] = {
            'min': float(df['fcc_estimate_pack_ah'].min()),
            'max': float(df['fcc_estimate_pack_ah'].max()),
            'mean': float(df['fcc_estimate_pack_ah'].mean()),
        }
        summary['soh_pack_stats'] = {
            'min': float(df['soh_pack_pct'].min()),
            'max': float(df['soh_pack_pct'].max()),
            'mean': float(df['soh_pack_pct'].mean()),
        }
        summary['json_cycle_count'] = int(j.get('aging_summary', {}).get('cycle_count', -1))

    out_dir = Path('scripts/output') / f"aging_validation_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / 'validation_summary.json'
    out_json.write_text(json.dumps(summary, indent=2))

    print(f'VALIDATION_REPORT={out_json}')
    print(f'CHECKS={summary["checks"]}')
    print(f'COMPLETED_CYCLES={summary["completed_cycles"]}')
    if 'rows_in_csv' in summary:
        print(f'ROWS_IN_CSV={summary["rows_in_csv"]}')
        print(f'FCC_PACK_STATS={summary["fcc_pack_stats"]}')
        print(f'SOH_PACK_STATS={summary["soh_pack_stats"]}')


if __name__ == '__main__':
    main()
