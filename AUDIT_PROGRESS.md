# Seed Data Audit Progress — Duplicate Questions + Reference Quality

Tracks a **combined, single-pass audit** across all 107 files in `seed_data/` (75 non-astronomy sprint topics + 32 pre-existing astronomy topics). Each file gets touched exactly once, covering both checks below, so nothing needs revisiting.

This file is the source of truth for what's been audited (no memory carries over between chat sessions). To resume: open this project and say "let's do Audit Batch N."

**Per-file checklist (both must pass before checking the box):**
1. **Duplicate-question check** — compare every question in the file against its own `challenge_question_text`/`is_challenge` question for *semantic* overlap (not just exact-string match — reworded repeats count). Replace any duplicate with a genuinely distinct question. Also validate structure while in there: exactly 4 options per question, exactly 1 `is_correct: true`, no missing `is_correct` keys.
2. **Reference quality check** — for non-astronomy files: replace the bogus `ncert.nic.in/textbook.php` portal link with a direct chapter PDF where findable, verify the other reference URLs look live/correctly-scoped, and check source diversity (not the same 3-4 sites repeated). For astronomy files: confirmed already using good direct sources (NASA/ESA/Wikipedia) — this is typically a quick confirm-only step, not a rewrite, but still worth a glance per file.

**Legend:** ✅ = both checks done, file complete · `[ ]` = pending

---

## Batch 1 (10 files)
- [x] chemistry_alcohols_phenols_ethers.json
- [x] chemistry_thermodynamics.json
- [x] astronomy_big_bang.json
- [x] mathematics_sets.json
- [x] physics_motion_in_a_plane.json
- [x] astronomy_chemistry_hydrocarbons.json
- [x] physics_motion_straight_line.json
- [x] physics_semiconductor_electronics.json
- [x] astronomy_physics_semiconductors.json
- [x] physics_rotational_motion_plain.json

## Batch 2 (10 files)
- [x] astronomy_maths_calculus.json
- [x] mathematics_linear_inequalities.json
- [x] physics_electromagnetic_waves.json
- [x] chemistry_basic_concepts.json
- [x] astronomy_physics_earth_magnetic_field.json
- [x] chemistry_chemical_kinetics.json
- [x] mathematics_complex_numbers.json
- [x] physics_mechanical_properties_fluids.json
- [x] astronomy_physics_units_measurements.json
- [x] astronomy_physics_gravitational.json

## Batch 3 (10 files)
- [x] physics_physical_world.json
- [x] astronomy_meteors_planetary_defense.json
- [x] astronomy_physics_thermal_radiation.json
- [x] chemistry_classification_periodicity.json
- [x] astronomy_life_cycle_of_stars.json
- [x] mathematics_determinants.json
- [x] chemistry_structure_of_atom.json
- [x] mathematics_continuity_differentiability.json
- [x] physics_wave_optics.json
- [x] astronomy_chemistry_solutions.json

## Batch 4 (10 files)
- [x] mathematics_3d_geometry.json
- [x] mathematics_matrices.json
- [x] mathematics_relations_and_functions_11.json
- [x] physics_moving_charges_magnetism.json
- [x] astronomy_maths_probability.json
- [x] mathematics_vectors.json
- [x] physics_mechanical_properties_solids.json
- [x] astronomy_chemistry_electrochemistry.json
- [x] physics_magnetism_matter.json
- [x] mathematics_straight_lines.json

## Batch 5 (10 files)
- [x] astronomy_exoplanets.json
- [x] mathematics_statistics_11.json
- [x] physics_thermodynamics_plain.json
- [x] chemistry_equilibrium.json
- [x] mathematics_probability_class12.json
- [x] chemistry_organic_basics.json
- [x] astronomy_solar_system.json
- [x] mathematics_permutations_combinations.json
- [x] physics_dual_nature_radiation_matter.json
- [x] astronomy_black_holes.json

## Batch 6 (10 files)
- [x] chemistry_solutions.json
- [x] chemistry_aldehydes_ketones_carboxylic_acids.json
- [x] astronomy_chemistry_atomic_structure.json
- [x] astronomy_chemistry_bonding.json
- [x] physics_laws_of_motion.json
- [x] astronomy_physics_waves_doppler.json
- [x] physics_units_measurements_plain.json
- [x] chemistry_haloalkanes_haloarenes.json
- [x] chemistry_electrochemistry.json
- [x] astronomy_chemistry_biomolecules.json

## Batch 7 (10 files)
- [x] chemistry_states_of_matter.json
- [x] astronomy_space_history.json
- [x] physics_gravitation_plain.json
- [x] mathematics_application_derivatives.json
- [x] chemistry_d_f_block_elements.json
- [x] physics_waves.json
- [x] mathematics_integrals.json
- [x] physics_alternating_current.json
- [x] astronomy_maths_differential_equations.json
- [x] physics_atoms.json

## Batch 8 (10 files)
- [x] astronomy_maths_trigonometry.json
- [x] mathematics_differential_equations.json
- [x] mathematics_sequences_series.json
- [x] astronomy_physics_rotational_motion.json
- [x] physics_ray_optics.json
- [x] chemistry_chemical_bonding_plain.json
- [x] physics_oscillations.json
- [x] chemistry_hydrocarbons_plain.json
- [x] mathematics_binomial_theorem.json
- [x] astronomy_maths_vectors.json

## Batch 9 (10 files)
- [x] physics_electric_charges_fields.json
- [x] astronomy_maths_conic_sections.json
- [x] chemistry_amines.json
- [x] astronomy_physics_nuclear.json
- [x] mathematics_probability_11.json
- [x] physics_kinetic_theory.json
- [x] chemistry_coordination_compounds.json
- [x] physics_work_energy_power.json
- [x] physics_current_electricity.json
- [x] mathematics_conic_sections_plain.json

## Batch 10 (10 files)
- [x] mathematics_application_integrals.json
- [x] astronomy_physics_rocket_propulsion.json
- [x] mathematics_inverse_trig_functions.json
- [x] mathematics_trigonometric_functions.json
- [x] physics_thermal_properties_matter.json
- [x] physics_nuclei.json
- [x] mathematics_linear_programming.json
- [x] mathematics_limits_derivatives.json
- [x] astronomy_current_affairs.json
- [x] chemistry_biomolecules.json

## Batch 11 (7 files — final batch)
- [x] physics_electrostatic_potential_capacitance.json
- [x] mathematics_relations_functions_12.json
- [x] mathematics_3d_geometry_intro.json
- [x] physics_electromagnetic_induction.json
- [x] astronomy_physics_optics.json
- [x] astronomy_chemistry_periodic_table.json
- [x] astronomy_physics_variable_stars.json

---

## Progress: 107 / 107 — AUDIT COMPLETE ✅

## Notes / findings log
- Confirmed via spot-check: `mathematics_sets.json` (non-astro) had the duplicate-question pattern present. Initial spot-check of `astronomy_solar_system.json` suspected a duplicate too, but full re-audit found this was a false positive - the flagged item was actually the correctly-designated `is_challenge: true` question restating the topic-level field as intended. File is clean.
- Confirmed via spot-check: astronomy files already cite NASA/ESA/Wikipedia directly (no NCERT portal placeholder issue) — reference check on astronomy files should be fast.
- New pattern found in Batch 3: `astronomy_physics_gravitational.json` and `astronomy_physics_thermal_radiation.json` had NO question marked `is_challenge: true` at all (structural gap, not a duplicate) — fixed by marking/adding a matching challenge question. Worth checking for this pattern in remaining astronomy files too.
- Swapped a Vedantu reference for Britannica in `physics_physical_world.json`, per the source-diversity guidance from the original standing notes.
- Lesson reinforced: always verify a suspected duplicate isn't actually the legitimate `is_challenge: true` entry restating the topic-level challenge field before editing.
- New pattern found in Batch 5: `mathematics_permutations_combinations.json` had `is_challenge: true` marked on the WRONG question (a PIN-digit question, unrelated to the topic-level `challenge_question_text` about committees/roles) - fixed by moving the flag to a question matching the actual challenge topic, and removing it from the mismatched one. Worth checking for this specific mismatch pattern (flag present, but on the wrong question) in remaining files too.
- `load_seed_data.py` is excluded from this audit (it's the loader script, not a content file).
