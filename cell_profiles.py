"""Cell profile library for capacity and SOC-dependent DCIR lookup."""

from typing import Dict, List, Tuple


SOC_DCIROhmTable = List[Tuple[float, float]]
CellProfile = Dict[str, object]


Mahimahi_T_25C: CellProfile = {
    "name": "Mahimahi_T_25C",
    "capacity_ah": 3.2,
    "soc_dcir_ohm": [
        (0.0, 0.050),
        (10.0, 0.042),
        (20.0, 0.036),
        (40.0, 0.030),
        (60.0, 0.028),
        (80.0, 0.029),
        (90.0, 0.032),
        (100.0, 0.038),
    ],
}

Cos_25C: CellProfile = {
    "name": "Cos_25C",
    "capacity_ah": 2.9,
    "soc_dcir_ohm": [
        (0.0, 0.060),
        (10.0, 0.051),
        (20.0, 0.044),
        (40.0, 0.036),
        (60.0, 0.033),
        (80.0, 0.034),
        (90.0, 0.038),
        (100.0, 0.045),
    ],
}

Malauli_B_25C: CellProfile = {
    "name": "Malauli_B_25C",
    "capacity_ah": 3.4,
    "soc_dcir_ohm": [
        (0.0, 0.047),
        (10.0, 0.040),
        (20.0, 0.034),
        (40.0, 0.029),
        (60.0, 0.027),
        (80.0, 0.028),
        (90.0, 0.031),
        (100.0, 0.036),
    ],
}


CELL_PROFILES: Dict[str, CellProfile] = {
    Mahimahi_T_25C["name"]: Mahimahi_T_25C,
    Cos_25C["name"]: Cos_25C,
    Malauli_B_25C["name"]: Malauli_B_25C,
}


def get_profile_names() -> List[str]:
    """Return available profile names in UI order."""
    return ["Mahimahi_T_25C", "Cos_25C", "Malauli_B_25C"]
