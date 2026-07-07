# validation_h2_reinit_continuity

Date: 2026-07-06 17:40:53
Phase1_gate_pass=True

## Pass Criteria
- cell_a_s0_s2_option_equal: True
- cell_a_s0_s2_submodel_equal: True
- cell_a_no_seigrowth_to_nosei: True
- cell_a_no_lam_to_constant_neg: True
- cell_a_no_lam_to_constant_pos: True
- cell_b_s0_s2_option_equal: True
- cell_b_s0_s2_submodel_equal: True
- cell_b_no_seigrowth_to_nosei: True
- cell_b_no_lam_to_constant_neg: True
- cell_b_no_lam_to_constant_pos: True

## cell_a S0 vs S2 options
- SEI: S0=('reaction limited', 'none') | S2=('reaction limited', 'none')
- SEI film resistance: S0=distributed | S2=distributed
- SEI on cracks: S0=false | S2=false
- lithium plating: S0=none | S2=none
- loss of active material: S0=reaction-driven | S2=reaction-driven
- particle mechanics: S0=none | S2=none
## cell_a S0 vs S2 submodels
- negative primary active material: S0=LossActiveMaterial | S2=LossActiveMaterial
- negative primary lithium plating: S0=NoPlating | S2=NoPlating
- negative primary sei: S0=SEIGrowth | S2=SEIGrowth
- negative primary sei on cracks: S0=NoSEI | S2=NoSEI
- negative primary sei on cracks thickness: S0=SEIThickness | S2=SEIThickness
- negative primary sei thickness: S0=SEIThickness | S2=SEIThickness
- positive primary active material: S0=LossActiveMaterial | S2=LossActiveMaterial
- positive primary lithium plating: S0=NoPlating | S2=NoPlating
- positive primary sei: S0=NoSEI | S2=NoSEI
- positive primary sei on cracks: S0=NoSEI | S2=NoSEI
- positive primary sei on cracks thickness: S0=SEIThickness | S2=SEIThickness
- positive primary sei thickness: S0=SEIThickness | S2=SEIThickness
## cell_b S0 vs S2 options
- SEI: S0=('reaction limited', 'none') | S2=('reaction limited', 'none')
- SEI film resistance: S0=distributed | S2=distributed
- SEI on cracks: S0=false | S2=false
- lithium plating: S0=none | S2=none
- loss of active material: S0=reaction-driven | S2=reaction-driven
- particle mechanics: S0=none | S2=none
## cell_b S0 vs S2 submodels
- negative primary active material: S0=LossActiveMaterial | S2=LossActiveMaterial
- negative primary lithium plating: S0=NoPlating | S2=NoPlating
- negative primary sei: S0=SEIGrowth | S2=SEIGrowth
- negative primary sei on cracks: S0=NoSEI | S2=NoSEI
- negative primary sei on cracks thickness: S0=SEIThickness | S2=SEIThickness
- negative primary sei thickness: S0=SEIThickness | S2=SEIThickness
- positive primary active material: S0=LossActiveMaterial | S2=LossActiveMaterial
- positive primary lithium plating: S0=NoPlating | S2=NoPlating
- positive primary sei: S0=NoSEI | S2=NoSEI
- positive primary sei on cracks: S0=NoSEI | S2=NoSEI
- positive primary sei on cracks thickness: S0=SEIThickness | S2=SEIThickness
- positive primary sei thickness: S0=SEIThickness | S2=SEIThickness