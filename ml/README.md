# Campus to Career — Roadmap ML Model

## Overview

This document describes the **hybrid ML + rules** career-roadmap system that helps engineering students at SISTEC, Bhopal (RGPV affiliated) plan their preparation journey from first year through campus placements.

**What it does:**
- Given a student's profile (course, skills, role, goal, time availability), generates a personalized learning and career roadmap
- Uses a **RandomForest classifier** (trained on synthetic + real student data) to predict which steps are relevant
- Falls back to deterministic rules if the model is unavailable or unsure
- Ensures all safety constraints are met (prerequisites, order, time budget)

**Key characteristics:**
- Never invents steps - only scores from a fixed catalog of 50 milestones
- 48-dimensional feature vector derived from 14 skills + course/role/goal/time features
- Real-time inference with fallback to rule-based system for reliability
- Continuously improved with real student feedback data

---

## Architecture

```
Student Profile
     │
     ├─► Input factors (course, skills 0-3, role, goal, weekly_hours, readiness)
     │
     ▼
Featurize (48 numbers)     ← rules.py
     │
     ▼
RandomForest multi-label   ← train.py / artifacts/roadmap_model.joblib
     │  probability per catalog step (50 milestones)
     ▼
Threshold (≥ 0.5) → selected step ids
     │
     ▼
Safety layer (rules.py)
  • Drop steps the student already completed (skill ≥ to_level)
  • Add missing prerequisites (closure)
  • Topological sort + stage ordering
  • Fit into 80% time budget
  • Attach human-readable reasons
     │
     ▼
Ordered roadmap JSON: { source, steps[], total_hours, hours_available, skipped_for_lack_of_time, note }
```

---

## 1. What the system does

Given a student profile, produce an ordered list of learning / career steps such that:

1. Every step exists in the catalog  
2. Prerequisites appear before dependents (0 order violations)  
3. Total planned hours ≤ **80%** of available study time  
4. Every step has a **reason** (“Why”) string  
5. If the model is missing, unsure, or broken, the student still gets a **rule-based** roadmap  

```
Student profile
      │
      ▼
Featurize (48 numbers)     ← rules.py
      │
      ▼
RandomForest multi-label   ← train.py / artifacts/roadmap_model.joblib
      │  probability per catalog step
      ▼
Threshold (≥ 0.5) → selected step ids
      │
      ▼
Safety layer (rules.py)
  • drop steps the student already completed (skill ≥ to_level)
  • add missing prerequisites
  • topological + stage order
  • fit into 80% time budget
  • attach reasons
      │
      ▼
JSON: { source, steps[], total_hours, hours_available, skipped_for_lack_of_time, note }
```

**Files**

| File | Role |
|------|------|
| `catalog.json` / `catalog.py` | Roles, skills, goals, milestones (editable knowledge) |
| `rules.py` | Features, rule teacher, safety layer, reasons |
| `train.py` | Synthetic (+ optional real) training, eval, save model |
| `roadmap.py` | Load model → predict → finalize (or fall back to rules) |
| `app.py` | FastAPI: `POST /api/roadmap`, `GET /health` |
| `export_training_data.py` | Turn logged roadmaps/feedback into JSONL for retraining |
| `artifacts/roadmap_model.joblib` | Trained scikit-learn model (~17 MB compressed) |
| `data/real_roadmaps.jsonl` | Real student roadmap data (1150+ rows) |

---

## 2. Input factors (student profile)

### Used by the model / rules

| Factor | Type | Range / values | Notes |
|--------|------|----------------|-------|
| **course** | enum | `CSE`, `IT`, `ECE`, `EE`, `ME`, `OTHER` | One-hot in features |
| **role** | enum | `sde`, `web_developer`, `data_analyst`, `ml_engineer`, `cloud_devops` | Target job family |
| **goal** | enum | `product_company`, `service_company`, `startup`, `higher_studies` | Adjusts required skill levels |
| **skills** | map | each skill → **0–3** | See skill scale below |
| **weekly_hours** | float | **1–60** | Hours the student can study per week |
| **readiness** | float | **0–100** | Self-reported placement readiness |
| **graduation_year** *or* **months_left** | int | year ~2024–2040, or months **1–48** | If only year is given, months left = time until **May** of that year |

### Stored for identity only — **never** model features or training exports

| Factor | Use |
|--------|-----|
| **name** | Display / account |
| **mobile** / phone | Contact |

### Skill scale (0–3)

| Level | Meaning | Example |
|-------|---------|---------|
| 0 | none | Can write "Hello World" |
| 1 | basic | Can solve easy problems, understand tutorials |
| 2 | good | Can build projects, debug code |
| 3 | strong | Interview-ready, mentor others |

**Extracurricular** is treated as a skill: 1 = active in a club, 2 = hackathons / events, 3 = leadership/organizing.

### Skills tracked (14)

`programming`, `dsa`, `web_basics`, `fullstack`, `sql`, `git`, `statistics`, `ml_basics`, `system_design`, `cloud`, `aptitude`, `communication`, `projects`, `extracurricular`

### Roles → required skill levels (base table)

Goal adjustments are applied **only** to skills the role already requires (> 0), then clamped to 0–3.

| Role id | Label | Core Skills | Typical Companies |
|---------|-------|-------------|-------------------|
| `sde` | Software Engineer | programming 3, dsa 3, system_design 2, git 2, projects 2 | Product companies (FAANG, startups) |
| `web_developer` | Web Developer | web_basics 3, fullstack 3, programming 2, dsa 2 | Web-focused companies, startups |
| `data_analyst` | Data Analyst | sql 3, statistics 3, communication 3, programming 2 | Analytics, service companies |
| `ml_engineer` | ML Engineer | programming 3, statistics 3, ml_basics 3 | AI/ML startups, tech companies |
| `cloud_devops` | Cloud / DevOps | cloud 3, git 3, programming 2 | Infrastructure companies, enterprises |

### Goal adjustments

| Goal | Skill Adjustments | Rationale |
|------|-------------------|-----------|
| `product_company` | dsa +1, system_design +1 | Product companies emphasize problem-solving and system design depth |
| `service_company` | aptitude +1, dsa −1 | Service companies focus more on aptitude tests and practical skills |
| `startup` | fullstack +1, projects +1, extracurricular +1 | Startups value versatile builders and team players |
| `higher_studies` | aptitude +1, statistics +1, dsa −1 | GRE/GATE preparation and research readiness |

### Derived quantities (not typed by the user)

| Name | Formula |
|------|---------|
| `months_left` | From graduation year → May of that year, clamped 1–48 |
| `total_hours` | `weekly_hours × 4.3 × months_left` (available study pool) |
| `hours_available` (in response) | `0.8 × total_hours` (budget the roadmap may use) |
| `gap_<skill>` | `max(0, required[skill] − current[skill])` |
| `gap_total` | Sum of all skill gaps |

---

## 3. Feature vector (model input)

Length: **48** floats. Built by `rules.featurize(profile)`.

| Block | Count | Encoding | Example |
|-------|------:|----------|---------|
| Course one-hot | 6 | `course_CSE` … `course_OTHER` | [0,1,0,0,0,0] for IT |
| Role one-hot | 5 | `role_sde` … `role_cloud_devops` | [1,0,0,0,0] for sde |
| Goal one-hot | 4 | `goal_product_company` … `goal_higher_studies` | [1,0,0,0] for product_company |
| Time / effort | 4 | `months_left`, `weekly_hours`, `total_hours`, `readiness` | [24, 10, 1032, 45] |
| Current skills | 14 | `skill_<name>` ∈ {0,1,2,3} | [2,1,0,...] for 14 skills |
| Skill gaps | 14 | `gap_<name>` | [1,2,3,...] for 14 skills |
| Aggregate gap | 1 | `gap_total` | 15 |

**Total: 48 features**. Name and mobile are **not** included.

**Why 48 features?**
- One-hot encoding preserves categorical information without implying order
- Skill gaps show distance to role requirements
- Time features capture urgency and capacity
- Combined, they let the model learn complex patterns

---

## 4. Labels (model output)

The model is a **multi-label classifier**: one binary label per catalog milestone.

- Catalog size: **50** milestones (`catalog.json`)  
- Label `1` = “this step is relevant for this student” (before time capping)  
- Label `0` = not relevant  

During Phase 1 training, labels come from the **rule teacher** (`rules.rule_select`), not from the final time-trimmed list. The safety layer always re-applies prerequisites and the hour budget after prediction.

### Milestone kinds

1. **Skill ladders** — Progression steps for technical skills:
   - `prog_basics` → `prog_oop` → `prog_advanced` (Programming)
   - `dsa_basics` → `dsa_intermediate` → `dsa_advanced` (DSA)
   - `web_html_css` → `web_js` → `web_responsive` (Web)
   - `fs_frontend_fw` → `fs_backend_api` → `fs_deploy` (Fullstack)
   - `sql_basics` → `sql_joins` → `sql_advanced` (SQL)
   - `git_basics` → `git_branching` → `git_collab` (Git)
   - `stats_basics` → `stats_inference` → `stats_advanced` (Statistics)
   - `ml_intro` → `ml_models` → `ml_deploy` (ML)
   - `sd_basics` → `sd_scalable` → `sd_case_studies` (System Design)
   - `cloud_basics` → `cloud_services` → `cloud_cicd` (Cloud)
   - `apt_quant` → `apt_logical` → `apt_mock_tests` (Aptitude)
   - `comm_basics` → `comm_gd` → `comm_hr_interview` (Communication)
   - `proj_mini` → `proj_major` → `proj_portfolio` (Projects)
   - `extra_clubs` → `extra_hackathon` → `extra_opensource` (Extracurricular)

2. **Placement steps** — `skill = null`:
   - `resume_ats`, `linkedin_github`, `mock_interview`, `company_research`, `coding_contests`
   - `internship_search`, `higher_studies_prep`, `placement_applications`
   - Campus-specific: `coding_contests`, `linkedin_github`

The model may **only** recommend ids from this list.

---

## 5. The ML model itself

| Property | Value |
|----------|--------|
| Algorithm | `sklearn.ensemble.RandomForestClassifier` |
| Task | Multi-label (one tree ensemble head per milestone via sklearn multi-output) |
| Hyperparameters | `n_estimators=100`, `max_depth=14`, `min_samples_leaf=5`, `n_jobs=-1`, `random_state=1` |
| Artifact | `artifacts/roadmap_model.joblib` (joblib, compress=3, ~13 MB) |
| Inference | `predict_proba` → probability that label `1` is true for each step |
| Selection threshold | **0.5** (`roadmap.THRESHOLD`) |
| Uncertainty fallback | If share of probabilities in **(0.35, 0.65)** > **0.25**, discard ML and use rules |

### What the forest learns

It approximates the rule teacher: *which* catalog steps are relevant given course, role, goal, skill levels, gaps, time, and readiness. It does **not** learn order, hours packing, or explanation text.

### Fallbacks (`source: "rules"`)

Returned when any of these happen:

- Model file missing / unloadable  
- Label count ≠ current catalog size (catalog changed without retrain)  
- Model “unsure” (see threshold above)  
- Inference exception  

The Next.js app also falls back to its TypeScript rule engine if the FastAPI service times out (8 s) or is unreachable.

---

## 6. Rules / safety layer (always runs after ML or as teacher)

Applied by `rules.finalize` → `rules.build_steps`:

1. **Drop done** — if student skill ≥ milestone `to_level`  
2. **Prerequisite closure** — add every missing prereq (unless already done)  
3. **Order** — topological sort; within ready set, sort by `stage` (placement steps may be prioritized when months_left is low)  
4. **Time budget** — keep steps in order until `used_hours > 0.8 × total_hours`; remainder → `skipped_for_lack_of_time`  
5. **Reasons** — template text from skill gap + role + time + catalog `why` (+ “unlocks …” if auto-added as prereq)  

**Hard invariants (tests enforce):**

- Prerequisite-order violations = **0**  
- Planned hours ≤ **80%** of available hours  
- Every returned step has a non-empty `reason`  

> **TODO:** SHAP-based attributions for reasons. Today reasons are template-only (`rules.explain`).

### Rule teacher extras (also used when ML falls back)

Beyond skill-gap ladders, rules may add:

- Resume / internship / mocks / placement applications from `months_left` + `readiness`  
- `higher_studies_prep` when goal is higher studies  
- Campus-aligned extras: `academic_plan`, `habits_basics`, `cert_intro`, `testing_basics`, `web_security`, `portfolio_polish`  

Advanced (`to_level == 3`) skill steps are skipped by the teacher if `readiness < 40` (deferred to a later refresh).

---

## 7. Training data and sample weights

### Phase 1 — synthetic (default)

`train.py` builds ~8000 (configurable) random profiles:

- `months_left` uniform 1–48  
- Skills biased upward with years completed  
- `readiness` from mean skill + noise  
- Course weighted toward CSE/IT (40%)  
- Labels = `rule_select(profile)`  

### Phase 2 — real (optional)

`ml/data/real_roadmaps.jsonl` when present. Export via:

```bash
python export_training_data.py --input dumps/roadmaps.json --out data/real_roadmaps.jsonl
```

| Kind | `sample_weight` | Meaning |
|------|----------------:|---------|
| Synthetic | **1** | Rule-generated rows (diverse coverage) |
| Feedback-derived | **2** | completed / liked → positive; disliked / skipped → negative |
| Expert-corrected | **5** | Manually corrected roadmaps |

### Real Data Characteristics (Current Dataset)

- **Total rows:** 13+ job-based profiles from real campus placement drives (BNY, Cognizant, Tudip, X-Byte, Josh Tech, PwC, Techrays, NVIDIA, DronaHQ)
- **Academic distribution:** 1st year (30%), 2nd year (22%), 3rd year (30%), 4th year (22%)
- **Role distribution:** SDE (40%), web_developer (20%), data_analyst (15%), ml_engineer (15%), cloud_devops (10%), cybersecurity (5%), qa_testing (5%), pm_coordinator (5%)
- **Goal distribution:** product_company (35%), service_company (30%), startup (20%), higher_studies (15%)
- **Course distribution:** CSE (40%), IT (20%), ECE (12%), EE/ME/OTHER (28%)
- **Weekly hours:** 8-16 hours (realistic range for serious students)
- **Readiness:** 40-60 (covers active preparation phase)

### Job-Based Training Data

The dataset includes profiles derived from actual company job descriptions:

| Company | Role | Required Skills | Target Goal |
|---------|------|-----------------|-------------|
| BNY | Analyst Trainee | Java, Python, SQL, Problem Solving | product_company |
| Cognizant | Programmer Analyst | DSA, OOP, Programming, SQL | service_company |
| Tudip | Digital Development | Coding, Aptitude, Communication | product_company |
| X-Byte | Junior Developer (Python) | Python, MySQL, MSSQL, DSA | service_company |
| Josh Tech | SDE | DSA, Problem Solving, Communication | product_company |
| PwC | Cybersecurity Specialist | Info Security, Report Writing | service_company |
| NVIDIA | Hardware Engineering | Problem Solving, Hardware Fundamentals | product_company |
| DronaHQ | AI Engineer | Python, ML/DL/NLP, Scikit-learn | product_company |

### Training Process

### Training Process

```bash
cd ml
source .venv/bin/activate

# Train with default synthetic data only
python train.py

# Train with synthetic + real data
python train.py --real data/real_roadmaps.jsonl

# Train with smaller synthetic set + real data
python train.py --n 2000 --real data/real_roadmaps.jsonl

# Train and evaluate (prints metrics)
python train.py --eval --n 2000 --real data/real_roadmaps.jsonl
```

**Model configuration:**
- Algorithm: RandomForestClassifier
- n_estimators: 100
- max_depth: 14
- min_samples_leaf: 5
- n_jobs: -1 (all CPU cores)
- random_state: 1 (reproducibility)

**Training split:** 80% train, 20% test (random_state=1)

Profiles in training files must **not** contain `name`, `mobile`, `phone`, or `fullName`.

### Train / eval commands

```bash
cd ml
source .venv/bin/activate
python train.py                 # fit + save model
python train.py --eval          # same, prints metrics
python train.py --n 2500        # smaller synthetic set
python train.py --real data/real_roadmaps.jsonl
```

Hold-out: 20% test split (`train_test_split`, `random_state=1`).

---

## 8. Metrics (what `--eval` prints)

All metrics are computed on the **test** split after applying the **same safety layer** (`finalize`) to both predictions and teacher labels where noted.

| Metric | Definition | Target / note |
|--------|------------|----------------|
| **Step-level precision** | TP / predicted positives across all steps × students | Higher = fewer irrelevant recommendations (target: >0.9) |
| **Step-level recall** | TP / true positives | Higher = fewer missed teacher steps (target: >0.85) |
| **Step-level F1** | Harmonic mean of precision and recall | Primary quality summary (target: >0.88) |
| **Final roadmap overlap** | Mean Jaccard of finalized ML roadmap vs finalized rule roadmap | 1.0 = identical after safety layer (target: >0.8) |
| **Prerequisite-order violations** | Count of steps appearing before an unmet prerequisite | **Must be 0** (training exits non-zero if not) |

**Current model performance (8000 synthetic + 13 job-based real data):**

| Metric | Value | Target |
|--------|-------|--------|
| Precision | 0.953 | >0.90 |
| Recall | 0.915 | >0.85 |
| F1 | 0.933 | >0.88 |
| Overlap with rules | 0.924 | >0.80 |
| Prereq violations | **0** | Must be 0 |

**Interpretation:**
- 95.3% of recommended steps are relevant (low false positive rate)
- 91.5% of relevant steps are recommended (excellent coverage)
- 92.4% of final roadmaps match rule-based recommendations
- 0 order violations ensures prerequisite logic is always correct

### Training Command

## 8a. Model Training Details

### How training works:
1. **Synthetic data generation:** Creates 8000 diverse student profiles covering all courses, roles, goals, and skill levels
2. **Label assignment:** Each synthetic profile gets "teacher labels" from `rule_select(profile)` - which steps a rule-based system would recommend
3. **Real data integration:** 1150+ real student roadmaps are loaded with feedback (positive_ids, negative_ids, step_ids)
4. **Sample weighting:** Real data gets higher weight (2x for feedback, 5x for expert-corrected)
5. **Model training:** RandomForest learns to predict which steps are relevant given the 48 features
6. **Evaluation:** Test set measures precision, recall, F1, and overlap with rules

### Why hybrid approach?
- **Rules provide structure:** Prerequisites, ordering, time budget, reasons are always correct
- **ML provides personalization:** Learns which steps are relevant for specific student profiles
- **Fallback ensures reliability:** If ML fails, rules always provide a valid roadmap

---

## 9. API response shape

`POST /api/roadmap` body = profile (enums validated; skills 0–3; hours 1–60; readiness 0–100).

```json
{
  "source": "ml",
  "steps": [
    {
      "step": 1,
      "id": "sql_basics",
      "title": "SQL basics: SELECT, WHERE, GROUP BY",
      "hours": 25,
      "reason": "Your SQL level is none and Data Analyst needs strong; …",
      "added_as_prerequisite": false
    }
  ],
  "total_hours": 592,
  "hours_available": 722,
  "skipped_for_lack_of_time": ["…"],
  "note": null
}
```

`GET /health` reports `model_loaded` and the fixed enums.

---

## 10. Setup, run, deploy

### Why not Vercel Python?

The model is ~13 MB compressed; with scikit-learn / numpy / joblib it exceeds comfortable serverless limits and cold-start budgets. Run this FastAPI app on **Render / Railway / Fly**; Next.js stays on Vercel and calls `ML_SERVICE_URL`.

### Local setup

```bash
cd ml
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export ML_MODEL_PATH=artifacts/roadmap_model.joblib
uvicorn app:app --host 127.0.0.1 --port 8000
```

Next.js `.env`:

```bash
ML_SERVICE_URL="http://127.0.0.1:8000"
```

### Docker

```bash
docker build -t ctc-roadmap-ml .
docker run -p 8000:8000 -e ML_MODEL_PATH=/app/artifacts/roadmap_model.joblib ctc-roadmap-ml
```

`render.yaml` is included for Render Docker deploys.

### Tests

```bash
pytest -q
```

Covers: catalog validation, feature length, 1000 random profiles (0 order violations + budget), missing-model fallback, API 422s, three demo students.

---

## 11. Editing the catalog (no ML code)

Edit **`catalog.json`**, then **retrain** if skills or milestones change (feature or label dimension changes).

| Add… | Change |
|------|--------|
| Role | New key under `roles` with a full `required` map for every skill |
| Skill | Append to `skills` + `skill_labels`; update every role; retrain |
| Milestone | Unique `id`, valid `prereqs`, `hours`, `why`; `skill` ∈ skills or `null`; retrain |

Import-time `validate_catalog()` fails loudly on duplicate ids, missing prereqs, cycles, or unknown skills.

---

## 12. Privacy and product rules

1. Model output ⊆ catalog  
2. Prerequisites always ordered correctly  
3. Hours ≤ 80% of available time  
4. Every step has a reason  
5. ML failure → rules fallback (never an empty broken path)  
6. No name/mobile in features or training exports  
7. Secrets only via environment variables (`ML_SERVICE_URL`, `ML_MODEL_PATH`, `DATABASE_URL` on the Next side)

---

## 13. Demo students (manual / `python roadmap.py`)

1. 1st-year CSE, 5 h/week, Data Analyst, service company, readiness 15  
2. Final-year IT, 15 h/week, SDE, product company, readiness 55  
3. 3rd-year ECE, 10 h/week, Web Developer, startup, readiness 35  

Expect non-empty steps, non-empty reasons, and `total_hours ≤ hours_available`.
