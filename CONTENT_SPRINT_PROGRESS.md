# Content Sprint Progress — Non-Astronomy Track

Tracks the 75 CBSE Class 11 & 12 chapters (Mathematics, Physics, Chemistry) being built as standalone, non-astronomy topics under the plain `Mathematics` / `Physics` / `Chemistry` subjects — 6 chapters per day, 12 days total.

This file is maintained directly by Claude across sessions (no memory carries over between chats, so this is the actual source of truth for what's done and what's next). To resume: open this project and say "let's do Day N."

**Legend:** 🟢 Strong / 🟡 Medium = JEE relevance tier · ✅ = built, seeded, and tested · `[ ]` = pending

---

## Progress: 75 / 75 — SPRINT COMPLETE 🎉

Already built, before this sprint began (not counted against any day below):
- ✅ Math — Permutations and Combinations 🟢
- ✅ Physics — Work, Energy and Power 🟢
- ✅ Chemistry — States of Matter (Gas Laws) 🟡

---

## 🔧 STANDING FOLLOW-UP ACTIONS (pending — content sprint itself is done, these are separate)

### 1. Duplicate-question audit (all 75 topics)
A recurring pattern surfaced from around Day 9 onward: a mid-list question (usually testing the topic's single deepest insight) ends up semantically duplicating the `is_challenge` question at the end of the same topic — same core insight, just reworded. This was caught and fixed live in every topic from Day 9 through Day 12, but topics from **Day 1–8 were built before this check became a habit and have NOT been swept for this issue**.
- **Action:** Re-open each of the 75 seed JSON files, compare every question against its own topic's `challenge_question_text`/`is_challenge` question for semantic (not just exact-string) overlap, and replace any duplicate with a genuinely distinct question.
- **Priority order:** Day 1–8 topics first (48 topics, never checked); Day 9–12 topics (27 topics) as a lower-priority re-verification pass, since these were already caught once.
- **Also worth checking while in there:** malformed options (missing `is_correct` key) — this was caught and fixed programmatically a few times in Day 12 topics specifically; worth a quick `is_correct` presence/count validation sweep across all 75 files as part of the same pass.

### 2. Reference quality refactor (all 75 topics)
Per the reference-quality standards established mid-sprint:
- Replace the bogus `ncert.nic.in/textbook.php` portal link (used as a placeholder NCERT citation in early topics) with the actual direct chapter PDF where one can be found — e.g. the pattern discovered for Magnetism and Matter (`ncert.nic.in/textbook/pdf/leph105.pdf`). Later topics still mostly used the portal link too, since finding the exact per-chapter PDF wasn't consistently prioritized — worth applying broadly now.
- Verify all reference URLs are still live and pointing to the correct content (dead/moved links).
- Check for genuine source diversity — some early topics leaned on the same 3–4 rotating sites (LibreTexts, Vedantu, BYJU'S) more than ideal; diversify where a topic's reference list looks repetitive across the full 75.
- Target: 4+ well-researched, genuinely distinct references per topic by the end of this pass.

**Neither of these blocks the content from being usable now** — both are quality-polish passes on top of a functionally complete 75/75 library. Tackle whenever convenient; no dependency on picking up in any particular order relative to each other.

---

## Day 1 — Class 11 ✅ COMPLETE
- ✅ Math — Sets 🟡
- ✅ Math — Relations and Functions 🟢
- ✅ Physics — Physical World 🟡
- ✅ Physics — Units and Measurements 🟡
- ✅ Chemistry — Some Basic Concepts of Chemistry 🟢
- ✅ Chemistry — Structure of Atom 🟢

## Day 2 — Class 11 ✅ COMPLETE
- ✅ Math — Trigonometric Functions 🟢
- ✅ Math — Complex Numbers & Quadratic Equations 🟢
- ✅ Physics — Motion in a Straight Line 🟢
- ✅ Physics — Motion in a Plane 🟢
- ✅ Chemistry — Classification of Elements & Periodicity 🟢
- ✅ Chemistry — Chemical Bonding and Molecular Structure 🟢

## Day 3 — Class 11 ✅ COMPLETE
- ✅ Math — Linear Inequalities 🟡
- ✅ Math — Binomial Theorem 🟢
- ✅ Physics — Laws of Motion 🟢
- ✅ Physics — System of Particles & Rotational Motion 🟢
- ✅ Chemistry — Chemical Thermodynamics 🟢
- ✅ Chemistry — Equilibrium 🟢

## Day 4 — Class 11 ✅ COMPLETE
- ✅ Math — Sequences and Series 🟢
- ✅ Math — Straight Lines 🟢
- ✅ Physics — Gravitation 🟡
- ✅ Physics — Mechanical Properties of Solids 🟡
- ✅ Chemistry — Organic Chemistry - Basic Principles 🟢
- ✅ Chemistry — Hydrocarbons 🟡

## Day 5 — Class 11 ✅ COMPLETE
- ✅ Math — Conic Sections 🟢
- ✅ Math — Intro to 3D Geometry 🟡
- ✅ Physics — Mechanical Properties of Fluids 🟡
- ✅ Physics — Thermal Properties of Matter 🟡
- ✅ Physics — Thermodynamics 🟢
- ✅ Physics — Kinetic Theory 🟡

## Day 6 — Class 11 ✅ COMPLETE — CLASS 11 FULLY COMPLETE (35/35)
- ✅ Math — Limits and Derivatives 🟢
- ✅ Math — Statistics 🟡
- ✅ Math — Probability 🟢
- ✅ Physics — Oscillations 🟢
- ✅ Physics — Waves 🟢

*(5 items — Class 11 has 35 total chapters; 6/day × 6 days = 36 slots, so Day 6 naturally runs one short.)*

---

## Day 7 — Class 12 ✅ COMPLETE
- ✅ Math — Relations and Functions 🟡
- ✅ Math — Inverse Trigonometric Functions 🟡
- ✅ Physics — Electric Charges and Fields 🟢
- ✅ Physics — Electrostatic Potential & Capacitance 🟢
- ✅ Chemistry — Solutions 🟡
- ✅ Chemistry — Electrochemistry 🟡

## Day 8 — Class 12 ✅ COMPLETE
- ✅ Math — Matrices 🟢
- ✅ Math — Determinants 🟢
- ✅ Physics — Current Electricity 🟢
- ✅ Physics — Moving Charges and Magnetism 🟢
- ✅ Chemistry — Chemical Kinetics 🟡
- ✅ Chemistry — d and f Block Elements 🟢

## Day 9 — Class 12 ✅ COMPLETE
- ✅ Math — Continuity and Differentiability 🟢
- ✅ Math — Application of Derivatives 🟢
- ✅ Physics — Magnetism and Matter 🟡
- ✅ Physics — Electromagnetic Induction 🟢
- ✅ Chemistry — Coordination Compounds 🟢
- ✅ Chemistry — Haloalkanes and Haloarenes 🟡

## Day 10 — Class 12 ✅ COMPLETE
- ✅ Math — Integrals 🟢
- ✅ Math — Application of Integrals 🟢
- ✅ Physics — Alternating Current 🟡
- ✅ Physics — Electromagnetic Waves 🟡
- ✅ Chemistry — Alcohols, Phenols and Ethers 🟡
- ✅ Chemistry — Aldehydes, Ketones and Carboxylic Acids 🟢

## Day 11 — Class 12 ✅ COMPLETE
- ✅ Math — Differential Equations 🟢
- ✅ Math — Vectors 🟢
- ✅ Physics — Ray Optics and Optical Instruments 🟢
- ✅ Physics — Wave Optics 🟢
- ✅ Chemistry — Amines 🟡
- ✅ Chemistry — Biomolecules 🟡

## Day 12 — Class 12 ✅ COMPLETE — CLASS 12 FULLY COMPLETE, SPRINT COMPLETE
- ✅ Math — Three-Dimensional Geometry 🟢
- ✅ Math — Linear Programming 🟡
- ✅ Math — Probability (Class 12) 🟢
- ✅ Physics — Dual Nature of Radiation and Matter 🟢
- ✅ Physics — Atoms 🟢
- ✅ Physics — Nuclei 🟢
- ✅ Physics — Semiconductor Electronics 🟢

*(7 items — absorbs the one slot Day 6 ran short, keeping the 12-day total exactly at 72 pending + 3 pre-built = 75.)*

---

## Reference style guide (applies to all 75 topics)
Every topic gets: 1 NCERT citation, 1 Wikipedia citation, plus subject-appropriate "best-fit" external sources chosen per topic rather than the same rotation every time — e.g. Paul's Online Math Notes for calculus, HyperPhysics for physics, LibreTexts for chemistry, Vedantu/BYJU'S for CBSE-specific notes, GeeksforGeeks for combinatorics, etc.

## Seed file naming convention
`mathematics_<topic_slug>.json`, `physics_<topic_slug>.json`, `chemistry_<topic_slug>.json` — no `astronomy_` prefix, since these are standalone, non-astronomy topics living under the plain Mathematics/Physics/Chemistry subjects.

## Content quality bar (same as every other topic in this project)
15-25 questions (20+ recommended for these core subjects), 5 flashcards, 5 curiosity questions, 4 concept-explanation steps, a self-authored SVG diagram, a mix of `question_type` tags (fun_fact/application/tricky/standard), and an integrity check (exact question count, 4 options/1 correct per question) before it's considered done and checked off above.
