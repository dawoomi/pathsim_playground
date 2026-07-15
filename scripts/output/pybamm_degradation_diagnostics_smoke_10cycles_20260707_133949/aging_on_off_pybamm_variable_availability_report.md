# PyBaMM Degradation Diagnostics Smoke (10 cycles, Aging ON/OFF)

- Proxy metric: SOC-based current-sharing resistance proxy [Ohm]
- Disclaimer: This resistance proxy is derived from SOC and used for current-sharing calculations. It is not a direct PyBaMM degradation-resistance metric.
- Classification: proxy metric is `proxy`; keyword-matched PyBaMM solution variables are `direct` candidate diagnostics.

## Current-Sharing Proxy Trend

- Aging ON: first=0.03058651085240143 last=0.03069147388673969 delta=0.00010496303433825752 count=10 classification=proxy
- Aging OFF: first=0.030584610227282923 last=0.030681864454230667 delta=9.725422694774333e-05 count=10 classification=proxy

## PyBaMM Variable Availability Report

| Cell | Variable | Units | ON First | ON Last | ON Delta | OFF First | OFF Last | OFF Delta | Available ON | Available OFF | Classification |
|------|----------|-------|----------|---------|----------|-----------|----------|-----------|--------------|---------------|----------------|
| cell_a | Battery negative particle concentration overpotential [V] | V | 4.335987291437249e-09 | 4.140060558266434e-09 | -1.9592673317081477e-10 | 3.831136269338842e-09 | 3.660872743838084e-09 | -1.7026352550075785e-10 | True | True | direct |
| cell_a | Battery particle concentration overpotential [V] | V | 0.011712173293802863 | 0.011522021494993775 | -0.00019015179880908784 | 0.011577815662699137 | 0.01138209242368024 | -0.00019572323901889677 | True | True | direct |
| cell_a | Battery positive particle concentration overpotential [V] | V | 0.011712177629790155 | 0.011522025635054334 | -0.000190151994735821 | 0.011577819493835406 | 0.011382096084552984 | -0.00019572340928242227 | True | True | direct |
| cell_a | Contact overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte concentration concatenation [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte convection flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte diffusion flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte migration flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_a | Gradient of electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Gradient of negative electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Gradient of positive electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Gradient of separator electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_a | Local ECM resistance [Ohm] | Ohm | -0.09207901655921767 | -0.09133093914729785 | 0.0007480774119198175 | -0.09226266303280575 | -0.09147987945200113 | 0.0007827835808046218 | True | True | direct |
| cell_a | Loss of active material in negative electrode [%] | % | 0.0063963847225920745 | 0.006398718308062712 | 2.333585470637445e-06 | 2.842170943040401e-14 | 2.842170943040401e-14 | 0.0 | True | True | direct |
| cell_a | Loss of active material in positive electrode [%] | % | -2.842170943040401e-14 | -2.842170943040401e-14 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to negative SEI [A.h] | A.h | 0.011250314790982154 | 0.011254419230006833 | 4.104439024679024e-06 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to negative SEI on cracks [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to negative lithium plating [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to positive SEI [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to positive SEI on cracks [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of capacity to positive lithium plating [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium due to loss of active material in negative electrode [mol] | mol | 8.870200108371664e-06 | 8.874666728835736e-06 | 4.46662046407173e-09 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium inventory [%] | % | 0.15094585441639197 | 0.15100135983314544 | 5.550541675347631e-05 | -2.7058888463216135e-10 | -2.7063151719630696e-10 | -4.263256414560601e-14 | True | True | direct |
| cell_a | Loss of lithium inventory, including electrolyte [%] | % | 0.14814550835312446 | 0.14819998403392276 | 5.447568079830489e-05 | -2.652740249686758e-10 | -2.653735009516822e-10 | -9.947598300641403e-14 | True | True | direct |
| cell_a | Loss of lithium to negative SEI [mol] | mol | 0.00041976466636166587 | 0.00041991780860788807 | 1.5314224622220343e-07 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium to negative SEI on cracks [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium to negative lithium plating [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium to positive SEI [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium to positive SEI on cracks [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Loss of lithium to positive lithium plating [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Negative SEI concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative SEI on cracks concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative SEI on cracks thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative SEI thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative current collector Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Negative electrode SEI film overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode SEI interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode lithium plating reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode ohmic losses [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrode reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative lithium plating concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative lithium plating thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Negative particle concentration overpotential [V] | V | 4.335987291437249e-09 | 4.140060558266434e-09 | -1.9592673317081477e-10 | 3.831136269338842e-09 | 3.660872743838084e-09 | -1.7026352550075785e-10 | True | True | direct |
| cell_a | Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Ohmic heating [W] | W | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Particle concentration overpotential [V] | V | 0.011712173293802863 | 0.011522021494993775 | -0.00019015179880908784 | 0.011577815662699137 | 0.01138209242368024 | -0.00019572323901889677 | True | True | direct |
| cell_a | Positive SEI concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive SEI on cracks concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive SEI on cracks thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive SEI thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive current collector Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Positive electrode SEI film overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode SEI interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode lithium plating reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode ohmic losses [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrode reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive lithium plating concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive lithium plating thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_a | Positive particle concentration overpotential [V] | V | 0.011712177629790155 | 0.011522025635054334 | -0.000190151994735821 | 0.011577819493835406 | 0.011382096084552984 | -0.00019572340928242227 | True | True | direct |
| cell_a | Resistance [Ohm] | Ohm | 14.617410430283034 | 14.621300849692926 | 0.0038904194098918765 | 14.940930609853618 | 14.944837081582163 | 0.003906471728544858 | True | True | direct |
| cell_a | Separator electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_a | Separator electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Separator electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_a | Separator electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_a | Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_a | Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -32613.136088508014 | -32613.13608714455 | 1.3634635251946747e-06 | -31911.698681822858 | -31911.698681029477 | 7.93381332186982e-07 | True | True | direct |
| cell_a | Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 36754.48670289615 | 36754.48680353214 | 0.00010063598892884329 | 35963.977879524056 | 35963.97787788947 | -1.6345875337719917e-06 | True | True | direct |
| cell_a | Total lithium in electrolyte [mol] | mol | 0.0053677182000009685 | 0.0053677182000009685 | 0.0 | 0.005367718199999274 | 0.005367718199999275 | 8.673617379884035e-19 | True | True | direct |
| cell_a | Total lithium lost from electrolyte [mol] | mol | -9.6710833785707e-16 | -9.6710833785707e-16 | 0.0 | 7.277164981722706e-16 | 7.268491364342822e-16 | -8.673617379884035e-19 | True | True | direct |
| cell_a | Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.01560517175677 | 44.024356117250875 | 0.008750945494107043 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative SEI thickness [m] | m | 1.0988582677248148e-08 | 1.099076762460998e-08 | 2.1849473618323538e-12 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged negative lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive SEI thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | Volume-averaged positive lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged SEI film overpotential [V] | V | 0.00018661792294847338 | 0.00018664987653896857 | 3.195359049519607e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged battery concentration overpotential [V] | V | 0.0018792586513558317 | 0.0018296232553840952 | -4.963539597173643e-05 | 0.0018425036021815742 | 0.0017935232737959004 | -4.8980328385673805e-05 | True | True | direct |
| cell_a | X-averaged battery electrolyte ohmic losses [V] | V | 0.0011465033108391466 | 0.0011467612408463351 | 2.579300071884824e-07 | 0.0011233436170018825 | 0.0011236105486798005 | 2.6693167791804265e-07 | True | True | direct |
| cell_a | X-averaged battery negative reaction overpotential [V] | V | -0.010166545720615048 | -0.010191993710214143 | -2.5447989599095e-05 | -0.010058545655126996 | -0.010083858297330023 | -2.5312642203026425e-05 | True | True | direct |
| cell_a | X-averaged battery negative solid phase ohmic losses [V] | V | -3.6295843899883127e-07 | -3.626288572900711e-07 | 3.2958170876018445e-10 | -3.5443398150270544e-07 | -3.5410410363810024e-07 | 3.2987786460520903e-10 | True | True | direct |
| cell_a | X-averaged battery positive reaction overpotential [V] | V | 0.0007988198563566584 | 0.000799427203252101 | 6.073468954426176e-07 | 0.0007821306830111396 | 0.0007827143866716568 | 5.837036605171875e-07 | True | True | direct |
| cell_a | X-averaged battery positive solid phase ohmic losses [V] | V | 0.00038596011306957223 | 0.0003859263716039507 | -3.3741465621517364e-08 | 0.0003776828846664415 | 0.0003776479062711502 | -3.497839529131852e-08 | True | True | direct |
| cell_a | X-averaged battery reaction overpotential [V] | V | 0.010965365576971706 | 0.010991420913466244 | 2.6055336494537618e-05 | 0.010840676338138136 | 0.01086657268400168 | 2.5896345863543613e-05 | True | True | direct |
| cell_a | X-averaged battery solid phase ohmic losses [V] | V | 0.0003863230715085711 | 0.0003862890004612408 | -3.4071047330284324e-08 | 0.0003780373186479442 | 0.00037800201037478827 | -3.530827315592622e-08 | True | True | direct |
| cell_a | X-averaged concentration overpotential [V] | V | 0.0018792586513558317 | 0.0018296232553840952 | -4.963539597173643e-05 | 0.0018425036021815742 | 0.0017935232737959004 | -4.8980328385673805e-05 | True | True | direct |
| cell_a | X-averaged electrolyte concentration [Molar] | Molar | 1.0362298623732111 | 1.0362298623732116 | 4.440892098500626e-16 | 1.0362298623728847 | 1.036229862372884 | -6.661338147750939e-16 | True | True | direct |
| cell_a | X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.2298623732115 | 1036.2298623732113 | -2.2737367544323206e-13 | 1036.229862372884 | 1036.2298623728848 | 6.821210263296962e-13 | True | True | direct |
| cell_a | X-averaged electrolyte ohmic losses [V] | V | 0.0011465033108391466 | 0.0011467612408463351 | 2.579300071884824e-07 | 0.0011233436170018825 | 0.0011236105486798005 | 2.6693167791804265e-07 | True | True | direct |
| cell_a | X-averaged electrolyte overpotential [V] | V | 0.0030257619621949783 | 0.0029763844962304303 | -4.937746596454795e-05 | 0.0029658472191834567 | 0.002917133822475701 | -4.871339670775576e-05 | True | True | direct |
| cell_a | X-averaged electrolyte potential [V] | V | -0.08021199130965434 | -0.08021019550617198 | 1.7958034823628566e-06 | -0.08053530176882978 | -0.08053335663883256 | 1.945129997224515e-06 | True | True | direct |
| cell_a | X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.01560517175677 | 44.024356117250875 | 0.008750945494107043 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative SEI thickness [m] | m | 1.0988582677248148e-08 | 1.099076762460998e-08 | 2.1849473618323538e-12 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode SEI film overpotential [V] | V | 0.00018661792294847338 | 0.00018664987653896857 | 3.195359049519607e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | -7.328902733626867e-05 | -7.332507717414436e-05 | -3.6049837875685954e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | -28.138184333985283 | -28.15202446172784 | -0.01384012774255794 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrode ohmic losses [V] | V | -3.6295843899883127e-07 | -3.626288572900711e-07 | 3.2958170876018445e-10 | -3.5443398150270544e-07 | -3.5410410363810024e-07 | 3.2987786460520903e-10 | True | True | direct |
| cell_a | X-averaged negative electrode reaction overpotential [V] | V | -0.010166545720615048 | -0.010191993710214143 | -2.5447989599095e-05 | -0.010058545655126996 | -0.010083858297330023 | -2.5312642203026425e-05 | True | True | direct |
| cell_a | X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0.00219771653544963 | 0.002198153524921996 | 4.369894723659472e-07 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative electrolyte concentration [Molar] | Molar | 0.972808611334092 | 0.973522242005222 | 0.00071363067112995 | 0.9733358345620047 | 0.97404024038695 | 0.0007044058249453533 | True | True | direct |
| cell_a | X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 972.8086113340919 | 973.522242005222 | 0.7136306711300904 | 973.3358345620045 | 974.0402403869501 | 0.7044058249456384 | True | True | direct |
| cell_a | X-averaged negative electrolyte potential [V] | V | -0.08166648076402101 | -0.08164100077010643 | 2.5479993914584442e-05 | -0.0819611062427684 | -0.08193579360319563 | 2.5312639572769302e-05 | True | True | direct |
| cell_a | X-averaged negative electrolyte transport efficiency | N/A | 0.125 | 0.125 | 0.0 | 0.125 | 0.125 | 0.0 | True | True | direct |
| cell_a | X-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged negative lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive SEI thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode SEI film overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode SEI interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode lithium plating reaction overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrode ohmic losses [V] | V | 0.00038596011306957223 | 0.0003859263716039507 | -3.3741465621517364e-08 | 0.0003776828846664415 | 0.0003776479062711502 | -3.497839529131852e-08 | True | True | direct |
| cell_a | X-averaged positive electrode reaction overpotential [V] | V | 0.0007988198563566584 | 0.000799427203252101 | 6.073468954426176e-07 | 0.0007821306830111396 | 0.0007827143866716568 | 5.837036605171875e-07 | True | True | direct |
| cell_a | X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive electrolyte concentration [Molar] | Molar | 1.0221534963523407 | 1.021568486806056 | -0.0005850095462847094 | 1.021717291218164 | 1.0211400549842617 | -0.0005772362339022674 | True | True | direct |
| cell_a | X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1022.1534963523409 | 1021.5684868060565 | -0.5850095462843683 | 1021.7172912181642 | 1021.1400549842617 | -0.5772362339024539 | True | True | direct |
| cell_a | X-averaged positive electrolyte potential [V] | V | -0.07864071880182603 | -0.078664616273876 | -2.389747204996351e-05 | -0.07899525902358494 | -0.07901865978071992 | -2.340075713498646e-05 | True | True | direct |
| cell_a | X-averaged positive electrolyte transport efficiency | N/A | 0.1938952681217363 | 0.1938952681217363 | 0.0 | 0.1938952681217363 | 0.1938952681217363 | 0.0 | True | True | direct |
| cell_a | X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged positive lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_a | X-averaged reaction overpotential [V] | V | 0.010965365576971706 | 0.010991420913466244 | 2.6055336494537618e-05 | 0.010840676338138136 | 0.01086657268400168 | 2.5896345863543613e-05 | True | True | direct |
| cell_a | X-averaged separator electrolyte concentration [Molar] | Molar | 1.003212257087568 | 1.0031441043347546 | -6.815275281324418e-05 | 1.0031798947572705 | 1.003111675038914 | -6.821971835657692e-05 | True | True | direct |
| cell_a | X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1003.2122570875678 | 1003.1441043347548 | -0.06815275281292088 | 1003.1798947572706 | 1003.1116750389142 | -0.06821971835643126 | True | True | direct |
| cell_a | X-averaged separator electrolyte potential [V] | V | -0.07978413298296956 | -0.07978862729570217 | -4.494312732611361e-06 | -0.08011435929890832 | -0.08011864439796418 | -4.285099055853503e-06 | True | True | direct |
| cell_a | X-averaged separator electrolyte transport efficiency | N/A | 0.32221576621884906 | 0.32221576621884906 | 0.0 | 0.32221576621884906 | 0.32221576621884906 | 0.0 | True | True | direct |
| cell_a | X-averaged solid phase ohmic losses [V] | V | 0.0003863230715085711 | 0.0003862890004612408 | -3.4071047330284324e-08 | 0.0003780373186479442 | 0.00037800201037478827 | -3.530827315592622e-08 | True | True | direct |
| cell_b | Battery negative particle concentration overpotential [V] | V | 1.0014975487804278e-08 | 9.690123106698145e-09 | -3.2485238110613324e-10 | 9.796252628535562e-09 | 8.785394939314628e-09 | -1.0108576892209342e-09 | True | True | direct |
| cell_b | Battery particle concentration overpotential [V] | V | 0.030480586169195717 | 0.030828979551329724 | 0.0003483933821340074 | 0.029821060876615915 | 0.0309707179297464 | 0.0011496570531304845 | True | True | direct |
| cell_b | Battery positive particle concentration overpotential [V] | V | 0.030480596184171205 | 0.03082898924145283 | 0.0003483930572816263 | 0.029821070672868544 | 0.03097072671514134 | 0.0011496560422727953 | True | True | direct |
| cell_b | Contact overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte concentration concatenation [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte convection flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte diffusion flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte migration flux [mol.m-2.s-1] | mol.m-2.s-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_b | Gradient of electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Gradient of negative electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Gradient of positive electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Gradient of separator electrolyte potential [V.m-1] | V.m-1 | None | None | None | None | None | None | False | False | direct |
| cell_b | Local ECM resistance [Ohm] | Ohm | -0.0781711341886236 | -0.07857584816172092 | -0.00040471397309731205 | -0.07699125988968189 | -0.07833067051778958 | -0.00133941062810769 | True | True | direct |
| cell_b | Loss of active material in negative electrode [%] | % | 0.006489282840689725 | 0.006490003103124309 | 7.202624345836739e-07 | 2.842170943040401e-14 | 2.842170943040401e-14 | 0.0 | True | True | direct |
| cell_b | Loss of active material in positive electrode [%] | % | -2.842170943040401e-14 | -2.842170943040401e-14 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to negative SEI [A.h] | A.h | 0.011413709133005595 | 0.011414975970298313 | 1.2668372927175653e-06 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to negative SEI on cracks [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to negative lithium plating [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to positive SEI [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to positive SEI on cracks [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of capacity to positive lithium plating [A.h] | A.h | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium due to loss of active material in negative electrode [mol] | mol | 9.026283735665013e-06 | 9.027633708653392e-06 | 1.3499729883780762e-09 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium due to loss of active material in positive electrode [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium inventory [%] | % | 0.15314732736526082 | 0.15316444752156144 | 1.7120156300620692e-05 | -2.6426505428389646e-10 | -2.6435031941218767e-10 | -8.526512829121202e-14 | True | True | direct |
| cell_b | Loss of lithium inventory, including electrolyte [%] | % | 0.1503061395973475 | 0.15032294214066155 | 1.680254331404285e-05 | -2.5868018838082207e-10 | -2.587370317996829e-10 | -5.684341886080802e-14 | True | True | direct |
| cell_b | Loss of lithium to negative SEI [mol] | mol | 0.00042586113323740405 | 0.0004259084006733288 | 4.726743592473222e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium to negative SEI on cracks [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium to negative lithium plating [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium to positive SEI [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium to positive SEI on cracks [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Loss of lithium to positive lithium plating [mol] | mol | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Negative SEI concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative SEI on cracks concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative SEI on cracks thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative SEI thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative current collector Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Negative electrode SEI film overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode SEI interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode lithium plating reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode ohmic losses [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrode reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative lithium plating concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative lithium plating thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Negative particle concentration overpotential [V] | V | 1.0014975487804278e-08 | 9.690123106698145e-09 | -3.2485238110613324e-10 | 9.796252628535562e-09 | 8.785394939314628e-09 | -1.0108576892209342e-09 | True | True | direct |
| cell_b | Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Ohmic heating [W] | W | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Ohmic heating per unit electrode-pair area [W.m-2] | W.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Particle concentration overpotential [V] | V | 0.030480586169195717 | 0.030828979551329724 | 0.0003483933821340074 | 0.029821060876615915 | 0.0309707179297464 | 0.0011496570531304845 | True | True | direct |
| cell_b | Positive SEI concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive SEI on cracks concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive SEI on cracks thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive SEI thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive current collector Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Positive electrode SEI film overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode SEI interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode lithium plating reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode ohmic losses [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrode reaction overpotential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive lithium plating concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive lithium plating thickness [m] | m | None | None | None | None | None | None | False | False | direct |
| cell_b | Positive particle concentration overpotential [V] | V | 0.030480596184171205 | 0.03082898924145283 | 0.0003483930572816263 | 0.029821070672868544 | 0.03097072671514134 | 0.0011496560422727953 | True | True | direct |
| cell_b | Resistance [Ohm] | Ohm | 4.179877765508779 | 4.180902842736488 | 0.0010250772277089482 | 4.180741195250932 | 4.184104353215997 | 0.0033631579650652554 | True | True | direct |
| cell_b | Separator electrolyte concentration [Molar] | Molar | None | None | None | None | None | None | False | False | direct |
| cell_b | Separator electrolyte concentration [mol.m-3] | mol.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Separator electrolyte potential [V] | V | None | None | None | None | None | None | False | False | direct |
| cell_b | Separator electrolyte transport efficiency | N/A | None | None | None | None | None | None | False | False | direct |
| cell_b | Sum of electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Sum of negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Sum of positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | None | None | None | None | None | None | False | False | direct |
| cell_b | Sum of x-averaged negative electrode electrolyte reaction source terms [A.m-3] | A.m-3 | -114807.21360399586 | -114807.2137586549 | -0.00015465905016753823 | -114719.36768228699 | -114719.37398292923 | -0.006300642242422327 | True | True | direct |
| cell_b | Sum of x-averaged positive electrode electrolyte reaction source terms [A.m-3] | A.m-3 | 129385.90739493369 | 129385.84677100038 | -0.0606239333137637 | 129286.90643560649 | 129284.88222408107 | -2.024211525422288 | True | True | direct |
| cell_b | Total lithium in electrolyte [mol] | mol | 0.0053677181999990265 | 0.005367718199999028 | 1.734723475976807e-18 | 0.005367718199998098 | 0.005367718199998096 | -2.6020852139652106e-18 | True | True | direct |
| cell_b | Total lithium lost from electrolyte [mol] | mol | 9.749145934989656e-16 | 9.731798700229888e-16 | -1.734723475976807e-18 | 1.9029916531465574e-15 | 1.9055937383605226e-15 | 2.6020852139652106e-18 | True | True | direct |
| cell_b | Volume-averaged Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.363973114974094 | 44.366674098965284 | 0.002700983991189787 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative SEI thickness [m] | m | 1.1075563708228989e-08 | 1.107623809470929e-08 | 6.743864803019005e-13 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged negative lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive SEI thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | Volume-averaged positive lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged Ohmic heating [W.m-3] | W.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged SEI film overpotential [V] | V | 0.0006624735025902746 | 0.0006625088673860705 | 3.53647957959018e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged battery concentration overpotential [V] | V | 0.0063461223516884735 | 0.006347126831873092 | 1.004480184618392e-06 | 0.006344658071669984 | 0.006347819254839407 | 3.1611831694229944e-06 | True | True | direct |
| cell_b | X-averaged battery electrolyte ohmic losses [V] | V | 0.004001431784328226 | 0.004001898632254219 | 4.6684792599262226e-07 | 0.0040004555854768215 | 0.004002082060853851 | 1.626475377029639e-06 | True | True | direct |
| cell_b | X-averaged battery negative reaction overpotential [V] | V | -0.032944422591110016 | -0.03299982520159958 | -5.5402610489564685e-05 | -0.033029836853922544 | -0.03321579297635063 | -0.0001859561224280895 | True | True | direct |
| cell_b | X-averaged battery negative solid phase ohmic losses [V] | V | -1.2978115150615971e-06 | -1.297514299326145e-06 | 2.972157354522168e-10 | -1.2960680633774748e-06 | -1.2950421115856647e-06 | 1.0259517918100847e-09 | True | True | direct |
| cell_b | X-averaged battery positive reaction overpotential [V] | V | 0.0027348822269051 | 0.002736007961352094 | 1.1257344469939312e-06 | 0.002730739452911024 | 0.0027343999318150125 | 3.660478903988462e-06 | True | True | direct |
| cell_b | X-averaged battery positive solid phase ohmic losses [V] | V | 0.0013569762050256173 | 0.0013571106690273282 | 1.3446400171091e-07 | 0.0013557023656716183 | 0.0013561411925939737 | 4.3882692235541754e-07 | True | True | direct |
| cell_b | X-averaged battery reaction overpotential [V] | V | 0.035679304818015116 | 0.035735833162951675 | 5.6528344936558617e-05 | 0.03576057630683357 | 0.035950192908165646 | 0.00018961660133207797 | True | True | direct |
| cell_b | X-averaged battery solid phase ohmic losses [V] | V | 0.001358274016540679 | 0.0013584081833266544 | 1.3416678597538007e-07 | 0.0013569984337349957 | 0.0013574362347055593 | 4.378009705635795e-07 | True | True | direct |
| cell_b | X-averaged concentration overpotential [V] | V | 0.0063461223516884735 | 0.006347126831873092 | 1.004480184618392e-06 | 0.006344658071669984 | 0.006347819254839407 | 3.1611831694229944e-06 | True | True | direct |
| cell_b | X-averaged electrolyte concentration [Molar] | Molar | 1.0362298623728368 | 1.0362298623728363 | -4.440892098500626e-16 | 1.0362298623726571 | 1.0362298623726574 | 2.220446049250313e-16 | True | True | direct |
| cell_b | X-averaged electrolyte concentration [mol.m-3] | mol.m-3 | 1036.2298623728368 | 1036.2298623728368 | 0.0 | 1036.229862372657 | 1036.2298623726572 | 2.2737367544323206e-13 | True | True | direct |
| cell_b | X-averaged electrolyte ohmic losses [V] | V | 0.004001431784328226 | 0.004001898632254219 | 4.6684792599262226e-07 | 0.0040004555854768215 | 0.004002082060853851 | 1.626475377029639e-06 | True | True | direct |
| cell_b | X-averaged electrolyte overpotential [V] | V | 0.0103475541360167 | 0.01034902546412731 | 1.4713281106110143e-06 | 0.010345113657146805 | 0.010349901315693258 | 4.787658546452633e-06 | True | True | direct |
| cell_b | X-averaged electrolyte potential [V] | V | -0.05344269829343978 | -0.05338649033181822 | 5.620796162156272e-05 | -0.054020838702999424 | -0.05383236731381025 | 0.0001884713891891765 | True | True | direct |
| cell_b | X-averaged negative SEI concentration [mol.m-3] | mol.m-3 | 44.363973114974094 | 44.366674098965284 | 0.002700983991189787 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative SEI thickness [m] | m | 1.1075563708228989e-08 | 1.107623809470929e-08 | 6.743864803019005e-13 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode SEI film overpotential [V] | V | 0.0006624735025902746 | 0.0006625088673860705 | 3.53647957959018e-08 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode SEI interfacial current density [A.m-2] | A.m-2 | -0.00011430665310244356 | -0.00011443013721356976 | -1.2348411112619883e-07 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | -43.886221956220425 | -43.933631398083904 | -0.047409441863479174 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode lithium plating reaction overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrode ohmic losses [V] | V | -1.2978115150615971e-06 | -1.297514299326145e-06 | 2.972157354522168e-10 | -1.2960680633774748e-06 | -1.2950421115856647e-06 | 1.0259517918100847e-09 | True | True | direct |
| cell_b | X-averaged negative electrode reaction overpotential [V] | V | -0.032944422591110016 | -0.03299982520159958 | -5.5402610489564685e-05 | -0.033029836853922544 | -0.03321579297635063 | -0.0001859561224280895 | True | True | direct |
| cell_b | X-averaged negative electrode resistance [Ohm.m2] | Ohm.m2 | 0.0022151127416457977 | 0.0022152476189418583 | 1.3487729606060858e-07 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative electrolyte concentration [Molar] | Molar | 0.9095025982028602 | 0.9094877104965726 | -1.4887706287547431e-05 | 0.9095228737673675 | 0.909475894315956 | -4.697945141152182e-05 | True | True | direct |
| cell_b | X-averaged negative electrolyte concentration [mol.m-3] | mol.m-3 | 909.5025982028601 | 909.4877104965725 | -0.014887706287595392 | 909.5228737673676 | 909.4758943159557 | -0.04697945141197124 | True | True | direct |
| cell_b | X-averaged negative electrolyte potential [V] | V | -0.05841182298183341 | -0.058356384622577445 | 5.543835925596319e-05 | -0.05898888317904962 | -0.058802925996889535 | 0.0001859571821600861 | True | True | direct |
| cell_b | X-averaged negative electrolyte transport efficiency | N/A | 0.125 | 0.125 | 0.0 | 0.125 | 0.125 | 0.0 | True | True | direct |
| cell_b | X-averaged negative lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged negative lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive SEI concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive SEI on cracks concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive SEI on cracks thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive SEI thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode SEI film overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode SEI interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode SEI on cracks interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode SEI on cracks volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode SEI volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode lithium plating interfacial current density [A.m-2] | A.m-2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode lithium plating reaction overpotential [V] | V | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode lithium plating volumetric interfacial current density [A.m-3] | A.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrode ohmic losses [V] | V | 0.0013569762050256173 | 0.0013571106690273282 | 1.3446400171091e-07 | 0.0013557023656716183 | 0.0013561411925939737 | 4.3882692235541754e-07 | True | True | direct |
| cell_b | X-averaged positive electrode reaction overpotential [V] | V | 0.0027348822269051 | 0.002736007961352094 | 1.1257344469939312e-06 | 0.002730739452911024 | 0.0027343999318150125 | 3.660478903988462e-06 | True | True | direct |
| cell_b | X-averaged positive electrode resistance [Ohm.m2] | Ohm.m2 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive electrolyte concentration [Molar] | Molar | 1.0745241383976831 | 1.0745336527598308 | 9.51436214768897e-06 | 1.074503144750194 | 1.0745324375728138 | 2.929282261976418e-05 | True | True | direct |
| cell_b | X-averaged positive electrolyte concentration [mol.m-3] | mol.m-3 | 1074.5241383976831 | 1074.533652759831 | 0.009514362147911015 | 1074.5031447501942 | 1074.532437572814 | 0.029292822619709113 | True | True | direct |
| cell_b | X-averaged positive electrolyte potential [V] | V | -0.04806426884581671 | -0.048007359158450134 | 5.69096873665742e-05 | -0.048643769521902816 | -0.04845302468119628 | 0.00019074484070653874 | True | True | direct |
| cell_b | X-averaged positive electrolyte transport efficiency | N/A | 0.1938952681217363 | 0.1938952681217363 | 0.0 | 0.1938952681217363 | 0.1938952681217363 | 0.0 | True | True | direct |
| cell_b | X-averaged positive lithium plating concentration [mol.m-3] | mol.m-3 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged positive lithium plating thickness [m] | m | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | True | True | direct |
| cell_b | X-averaged reaction overpotential [V] | V | 0.035679304818015116 | 0.035735833162951675 | 5.6528344936558617e-05 | 0.03576057630683357 | 0.035950192908165646 | 0.00018961660133207797 | True | True | direct |
| cell_b | X-averaged separator electrolyte concentration [Molar] | Molar | 1.0071270087251558 | 1.0071405100386621 | 1.3501313506303347e-05 | 1.0071447065236034 | 1.007190591681299 | 4.58851576956576e-05 | True | True | direct |
| cell_b | X-averaged separator electrolyte concentration [mol.m-3] | mol.m-3 | 1007.1270087251559 | 1007.1405100386621 | 0.01350131350625361 | 1007.1447065236034 | 1007.190591681299 | 0.04588515769557944 | True | True | direct |
| cell_b | X-averaged separator electrolyte potential [V] | V | -0.0520460185258704 | -0.051988767259646525 | 5.7251266223877495e-05 | -0.05262325876395148 | -0.052431259249415184 | 0.00019199951453629377 | True | True | direct |
| cell_b | X-averaged separator electrolyte transport efficiency | N/A | 0.32221576621884906 | 0.32221576621884906 | 0.0 | 0.32221576621884906 | 0.32221576621884906 | 0.0 | True | True | direct |
| cell_b | X-averaged solid phase ohmic losses [V] | V | 0.001358274016540679 | 0.0013584081833266544 | 1.3416678597538007e-07 | 0.0013569984337349957 | 0.0013574362347055593 | 4.378009705635795e-07 | True | True | direct |