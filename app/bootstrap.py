"""
Bootstrap logic that can run automatically when the app starts up in
production (no Shell access needed on Render's free tier), controlled
entirely by environment variables. Also reused by the local dev scripts
(create_admin.py, seed_data/load_seed_data.py).

Both functions below are SAFE TO RUN ON EVERY APP STARTUP:
- create_admin_if_configured(): only creates an admin if ADMIN_EMAIL/
  ADMIN_PASSWORD/ADMIN_NAME are set AND that email doesn't already exist.
- seed_questions_if_empty(): only loads seed JSON if there are ZERO
  subjects in the DB yet. Once seeded, it never touches the DB again on
  subsequent restarts/redeploys - this protects real student progress
  data from ever being wiped by an automatic restart.
"""

import json
import os

from sqlalchemy.exc import IntegrityError

from app import db
from app.models import FlashCard, Option, Question, Subject, Topic, User

SEED_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "seed_data"
)

# Naming convention: astronomy_<subject>_<topic>.json for topics that connect
# Astronomy to a specific school subject/chapter, or astronomy_<theme>.json
# for general astronomy knowledge not tied to any one school subject.
# Only files that actually exist and have real content are listed here -
# planned-but-not-yet-written files (astronomy_general.json,
# astronomy_blackholes.json, ...) are added to this list only once authored.
SEED_FILES = [
    "astronomy_current_affairs.json",
    "astronomy_solar_system.json",
    "astronomy_life_cycle_of_stars.json",
    "astronomy_black_holes.json",
    "astronomy_exoplanets.json",
    "astronomy_big_bang.json",
    "astronomy_space_history.json",
    "astronomy_meteors_planetary_defense.json",
    "astronomy_chemistry_atomic_structure.json",
    "astronomy_chemistry_periodic_table.json",
    "astronomy_chemistry_bonding.json",
    "astronomy_chemistry_solutions.json",
    "astronomy_chemistry_electrochemistry.json",
    "astronomy_chemistry_biomolecules.json",
    "astronomy_chemistry_hydrocarbons.json",
    "astronomy_maths_trigonometry.json",
    "astronomy_maths_conic_sections.json",
    "astronomy_maths_vectors.json",
    "astronomy_maths_calculus.json",
    "astronomy_maths_differential_equations.json",
    "astronomy_maths_probability.json",
    "astronomy_physics_gravitational.json",
    "astronomy_physics_thermal_radiation.json",
    "astronomy_physics_rotational_motion.json",
    "astronomy_physics_waves_doppler.json",
    "astronomy_physics_units_measurements.json",
    "astronomy_physics_optics.json",
    "astronomy_physics_rocket_propulsion.json",
    "astronomy_physics_nuclear.json",
    "astronomy_physics_variable_stars.json",
    "astronomy_physics_earth_magnetic_field.json",
    "astronomy_physics_semiconductors.json",
    "chemistry_states_of_matter.json",
    "mathematics_permutations_combinations.json",
    "physics_work_energy_power.json",
    "mathematics_sets.json",
    "mathematics_relations_and_functions_11.json",
    "physics_physical_world.json",
    "physics_units_measurements_plain.json",
    "chemistry_basic_concepts.json",
    "chemistry_structure_of_atom.json",
    "mathematics_trigonometric_functions.json",
    "mathematics_complex_numbers.json",
    "physics_motion_straight_line.json",
    "physics_motion_in_a_plane.json",
    "chemistry_classification_periodicity.json",
    "chemistry_chemical_bonding_plain.json",
    "mathematics_linear_inequalities.json",
    "mathematics_binomial_theorem.json",
    "physics_laws_of_motion.json",
    "physics_rotational_motion_plain.json",
    "chemistry_thermodynamics.json",
    "chemistry_equilibrium.json",
    "mathematics_sequences_series.json",
    "mathematics_straight_lines.json",
    "physics_gravitation_plain.json",
    "physics_mechanical_properties_solids.json",
    "chemistry_organic_basics.json",
    "chemistry_hydrocarbons_plain.json",
    "mathematics_conic_sections_plain.json",
    "mathematics_3d_geometry_intro.json",
    "physics_mechanical_properties_fluids.json",
    "physics_thermal_properties_matter.json",
    "physics_thermodynamics_plain.json",
    "physics_kinetic_theory.json",
    "mathematics_limits_derivatives.json",
    "mathematics_statistics_11.json",
    "mathematics_probability_11.json",
    "physics_oscillations.json",
    "physics_waves.json",
    "mathematics_relations_functions_12.json",
    "mathematics_inverse_trig_functions.json",
    "physics_electric_charges_fields.json",
    "physics_electrostatic_potential_capacitance.json",
    "chemistry_solutions.json",
    "chemistry_electrochemistry.json",
    "mathematics_matrices.json",
    "mathematics_determinants.json",
    "physics_current_electricity.json",
    "physics_moving_charges_magnetism.json",
    "chemistry_chemical_kinetics.json",
    "chemistry_d_f_block_elements.json",
    "mathematics_continuity_differentiability.json",
    "mathematics_application_derivatives.json",
    "physics_magnetism_matter.json",
    "physics_electromagnetic_induction.json",
    "chemistry_coordination_compounds.json",
    "chemistry_haloalkanes_haloarenes.json",
    "mathematics_integrals.json",
    "mathematics_application_integrals.json",
    "physics_alternating_current.json",
    "physics_electromagnetic_waves.json",
    "chemistry_alcohols_phenols_ethers.json",
    "chemistry_aldehydes_ketones_carboxylic_acids.json",
    "mathematics_differential_equations.json",
    "mathematics_vectors.json",
    "physics_ray_optics.json",
    "physics_wave_optics.json",
    "chemistry_amines.json",
    "chemistry_biomolecules.json",
    "mathematics_3d_geometry.json",
    "mathematics_linear_programming.json",
    "mathematics_probability_class12.json",
    "physics_dual_nature_radiation_matter.json",
    "physics_atoms.json",
    "physics_nuclei.json",
    "physics_semiconductor_electronics.json",
]

# Every Subject a student should be able to pick from the dropdown, even
# before any Topic exists under it yet. Keeps the UI honest ("no topics yet
# for Chemistry") instead of hiding subjects that simply haven't been
# authored yet.
BASE_SUBJECTS = [
    "Astronomy",
    "Astronomy + Maths",
    "Astronomy + Physics",
    "Astronomy + Chemistry",
    "Mathematics",  # placeholder for future non-astronomy content
    "Physics",  # placeholder for future non-astronomy content
    "Chemistry",  # placeholder for future non-astronomy content
]


def ensure_base_subjects():
    """Guarantees every subject in BASE_SUBJECTS exists as a row, even with
    zero topics. Safe to run on every startup - only ever adds missing rows,
    never removes or modifies existing ones. This is what makes the Subject
    dropdown always show Mathematics/Physics/Chemistry/Astronomy, even for
    ones that don't have any authored topics yet."""
    existing = {s.name for s in Subject.query.all()}
    for name in BASE_SUBJECTS:
        if name not in existing:
            db.session.add(Subject(name=name))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()  # another worker won the race - harmless


def create_admin_if_configured():
    """Create an admin account from ADMIN_NAME/ADMIN_EMAIL/ADMIN_PASSWORD
    env vars, if set and that account doesn't already exist. No-op otherwise."""
    name = os.environ.get("ADMIN_NAME")
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")

    if not all([name, email, password]):
        return  # not configured - silently skip, this is expected for most restarts

    email = email.strip().lower()

    if User.query.filter_by(email=email).first():
        return  # already exists, nothing to do

    admin = User(name=name.strip(), email=email, role="admin")
    admin.set_password(password)
    db.session.add(admin)
    try:
        db.session.commit()
        print(f"[bootstrap] Admin account created: {email}")
    except IntegrityError:
        # Two workers started at the same instant and both tried to create it - harmless.
        db.session.rollback()


def load_seed_file(filepath):
    """Load one seed JSON file into the DB. If a topic already exists,
    replaces its questions (used for local dev re-seeding after edits)."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    for subject_data in data["subjects"]:
        subject = Subject.query.filter_by(name=subject_data["name"]).first()
        if not subject:
            subject = Subject(name=subject_data["name"])
            db.session.add(subject)
            db.session.flush()

        for topic_data in subject_data["topics"]:
            topic = Topic.query.filter_by(
                subject_id=subject.id, name=topic_data["name"]
            ).first()

            def topic_kwargs(td):
                return {
                    "description": td.get("description", ""),
                    "content_tier": td.get("content_tier"),
                    "motivation_text": td.get("motivation_text"),
                    "curiosity_questions_json": (
                        json.dumps(td["curiosity_questions"])
                        if td.get("curiosity_questions")
                        else None
                    ),
                    "concept_explanation_json": (
                        json.dumps(td["concept_explanation"])
                        if td.get("concept_explanation")
                        else None
                    ),
                    "topic_diagram_svg": td.get("topic_diagram_svg"),
                    "gallery_images_json": (
                        json.dumps(td["gallery_images"])
                        if td.get("gallery_images")
                        else None
                    ),
                    "references_json": (
                        json.dumps(td["references"]) if td.get("references") else None
                    ),
                    "space_mission_title": td.get("space_mission_title"),
                    "space_mission_text": td.get("space_mission_text"),
                    "space_mission_url": td.get("space_mission_url"),
                    "mission_fun_fact": td.get("mission_fun_fact"),
                    "challenge_question_text": td.get("challenge_question_text"),
                    "challenge_answer_text": td.get("challenge_answer_text"),
                    "challenge_reasoning_text": td.get("challenge_reasoning_text"),
                }

            if topic:
                Question.query.filter_by(topic_id=topic.id).delete()
                FlashCard.query.filter_by(topic_id=topic.id).delete()
                db.session.flush()
                for key, value in topic_kwargs(topic_data).items():
                    setattr(topic, key, value)
            else:
                topic = Topic(
                    subject_id=subject.id,
                    name=topic_data["name"],
                    class_level=topic_data["class_level"],
                    **topic_kwargs(topic_data),
                )
                db.session.add(topic)
                db.session.flush()

            for i, fc_data in enumerate(topic_data.get("flashcards", [])):
                db.session.add(
                    FlashCard(
                        topic_id=topic.id,
                        front_text=fc_data["front"],
                        back_text=fc_data["back"],
                        order_index=i,
                    )
                )

            for q_data in topic_data["questions"]:
                question = Question(
                    topic_id=topic.id,
                    question_text=q_data["question_text"],
                    difficulty=q_data.get("difficulty", "medium"),
                    hint_text=q_data.get("hint_text", ""),
                    explanation_text=q_data.get("explanation_text", ""),
                    diagram_svg=q_data.get("diagram_svg"),
                    image_url=q_data.get("image_url"),
                    image_caption=q_data.get("image_caption"),
                    image_credit=q_data.get("image_credit"),
                    is_challenge=q_data.get("is_challenge", False),
                    question_type=q_data.get("question_type"),
                )
                db.session.add(question)
                db.session.flush()

                for opt_data in q_data["options"]:
                    db.session.add(
                        Option(
                            question_id=question.id,
                            option_text=opt_data["text"],
                            is_correct=opt_data["is_correct"],
                        )
                    )

    db.session.commit()


def seed_new_topics_from_env():
    """Loads seed files into the DB even on a non-empty database - this is
    how new topics get added to production without shell access. Set the
    SEED_NEW_FILES env var to either:
      - a comma-separated list of specific filenames, or
      - the special value "all" to reload every file in SEED_FILES
    ...then redeploy once, then remove the env var again. Safe to re-run on
    ANY file, new or already-loaded: load_seed_file() matches by name and
    replaces that topic's questions/flashcards, it never creates duplicates
    and it NEVER touches the users table - admin and student accounts are
    always completely unaffected by this."""
    raw = os.environ.get("SEED_NEW_FILES", "").strip()
    if not raw:
        return  # not configured - the normal case on almost every restart

    if raw.lower() == "all":
        filenames = SEED_FILES
    else:
        filenames = [f.strip() for f in raw.split(",") if f.strip()]

    for filename in filenames:
        filepath = os.path.join(SEED_DIR, filename)
        if not os.path.exists(filepath):
            print(
                f"[bootstrap] SEED_NEW_FILES referenced '{filename}' but it doesn't exist - skipped."
            )
            continue
        try:
            load_seed_file(filepath)
            print(f"[bootstrap] SEED_NEW_FILES loaded {filename}")
        except IntegrityError:
            db.session.rollback()
            print(f"[bootstrap] Skipped {filename} - already loaded by another worker.")


def seed_questions_if_empty():
    """Auto-load the seed question bank ONLY if the DB has zero subjects.
    Safe to call on every startup - never overwrites existing production data.
    Also safe if called concurrently by multiple workers: if another worker
    wins the race and commits first, this one backs off cleanly instead of
    crashing the whole process."""
    if Subject.query.first():
        return  # already seeded at some point - never touch it again automatically

    for filename in SEED_FILES:
        filepath = os.path.join(SEED_DIR, filename)
        if os.path.exists(filepath):
            try:
                load_seed_file(filepath)
                print(f"[bootstrap] Seeded questions from {filename}")
            except IntegrityError:
                # Another worker won the race and already seeded this data.
                db.session.rollback()
                print(
                    f"[bootstrap] Skipped {filename} - already seeded by another worker."
                )
                return
