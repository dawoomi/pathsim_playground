# Branch Scope: feature/battery-aging-research

- Date: 2026-06-30
- Branch: feature/battery-aging-research
- Basis: EDR-0001 (charger fidelity baseline decision)

## Branch Intent
Focus this branch on battery-aging research features while keeping the current charger model as the baseline charger fidelity.

## In Scope
- Step Charge policy research features
- Aging study workflows and analysis support
- FCC/SOH tracking features and reporting
- Current sharing behavior analysis and related tooling

## Out of Scope
- PI-style CV policy implementation
- Charger controller architecture redesign
- Charger fidelity upgrades beyond EDR-0001 baseline
- Any Stage 3 charger-policy stateful controller implementation work

## Explicit Constraint
PI-style CV remains a future enhancement and must not be implemented in this branch.

## Working Rules for This Branch
- Preserve existing charger architecture behavior unless required for bug fixes unrelated to controller redesign.
- Prioritize battery/aging analytics, study repeatability, and metrics traceability.
- If a task requires charger architecture changes, defer and track as a future item outside this branch.

## Near-Term Deliverable Themes
1. Step Charge experimentation framework and scenario definitions
2. Aging-focused simulation/experiment loops
3. FCC/SOH metric extraction and longitudinal reporting
4. Current sharing behavior diagnostics under aging scenarios
