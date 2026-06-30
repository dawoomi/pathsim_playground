import pybamm
from pybamm_cell_model import PyBaMMCellModel

candidates = [
    ('sei_only', {'SEI': ('reaction limited', 'none')}),
    ('lam_reaction_only', {'loss of active material': 'reaction-driven'}),
    ('sei_lam', {'SEI': ('reaction limited', 'none'), 'loss of active material': 'reaction-driven'}),
]

for name, options in candidates:
    print('CANDIDATE', name)
    try:
        cell = PyBaMMCellModel(
            capacity_ah=3.0,
            initial_soc_pct=99.0,
            parameter_set='Chen2020',
            parameter_overrides={
                'SEI kinetic rate constant [m.s-1]': 1e-10,
                'Negative electrode reaction-driven LAM factor [m3.mol-1]': 1e-6,
                'Positive electrode reaction-driven LAM factor [m3.mol-1]': 1e-6,
            },
        )
        model = pybamm.lithium_ion.DFN(options=options)
        params = pybamm.ParameterValues(cell.parameter_set)
        params.update({'Current function [A]': pybamm.InputParameter(cell._current_input_name)}, check_already_exists=False)
        params.update(cell.parameter_overrides, check_already_exists=False)
        sim = pybamm.Simulation(model, parameter_values=params)
        sol = sim.solve([0.0, 1e-9], inputs={cell._current_input_name: 0.0}, initial_soc=cell._initial_soc_fraction)
        print('CONFIG_OK', name)
        for key in [
            'Loss of lithium inventory [%]',
            'Loss of active material in negative electrode [%]',
            'Loss of capacity to negative SEI [A.h]',
            'Resistance [Ohm]',
        ]:
            try:
                print(key, float(sol[key].entries[-1]))
            except Exception as exc:
                print(key, 'NA', type(exc).__name__)
    except Exception as exc:
        print('CONFIG_FAIL', name, type(exc).__name__, exc)
