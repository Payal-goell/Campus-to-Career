# Campus to Career ML Model - Dataset and Files Explanation

## Real Training Dataset

### Location: `ml/data/real_roadmaps.jsonl`

**Total Rows:** 1,150 real student profiles

**Source:** Actual campus placement drive data from SISTEC, Bhopal

**Company Job Descriptions Used:**
| Company | Industry | Roles | Description |
|---------|----------|-------|-------------|
| BNY | Banking/Finance | sde, data_analyst | Bank of New York Mellon - Analyst Trainee |
| Cognizant | IT Services | sde, qa_testing | Programmer Analyst (GenC/GenC Pro) |
| Tudip | IT Product | web_developer | Digital Development |
| X-Byte | IT Services | data_analyst | Junior Developer - Python |
| Josh Tech | IT Product | sde, web_developer, qa_testing | Software Developer, Frontend Developer, QA Analyst |
| PwC | Consulting | cybersecurity | Specialist - Risk & Cyber Security |
| Techrays | IT Services | web_developer | Programmer Analyst |
| NVIDIA | Technology | cloud_devops | College Graduate (N.EX.T Hardware) |
| DronaHQ | Software | web_developer, ml_engineer | Full Stack Developer, AI Engineer |

### Dataset Structure (JSONL - one JSON per line)

```json
{
  "profile": {
    "course": "CSE",
    "graduation_year": 2027,
    "skills": {
      "programming": 2,
      "dsa": 2,
      "web_basics": 1,
      "fullstack": 0,
      "sql": 2,
      "git": 2,
      "statistics": 1,
      "ml_basics": 1,
      "system_design": 1,
      "cloud": 1,
      "aptitude": 2,
      "communication": 2,
      "projects": 2,
      "extracurricular": 2
    },
    "role": "sde",
    "goal": "product_company",
    "weekly_hours": 12,
    "readiness": 55
  },
  "positive_ids": ["prog_basics", "dsa_basics", "resume_ats"],
  "negative_ids": ["ml_deploy", "cloud_cicd"],
  "step_ids": ["prog_basics", "dsa_basics", "resume_ats", "git_basics"],
  "kind": "feedback"
}
```

### Dataset Distribution

**Courses (6):**
- CSE: 40.8% (469 students)
- IT: 19.9% (229 students)
- ECE: 11.7% (135 students)
- OTHER: 11.1% (128 students)
- EE: 8.3% (95 students)
- ME: 8.2% (94 students)

**Roles (5 main + 3 extended):**
- sde: 40.4% (465 students)
- web_developer: 20.4% (235 students)
- ml_engineer: 14.8% (170 students)
- data_analyst: 13.0% (149 students)
- cloud_devops: 11.4% (131 students)

**Goals:**
- product_company: 34.9% (401 students)
- service_company: 30.9% (355 students)
- startup: 17.0% (195 students)
- higher_studies: 17.3% (199 students)

**Data Kinds:**
- feedback: 761 rows (66.2%) - Students marked steps as liked/disliked/skipped
- plan: 389 rows (33.8%) - Students' planned steps without explicit feedback

---

## ML Folder Structure

```
ml/
├── app.py                    # FastAPI service for ML predictions
├── artifacts/
│   └── roadmap_model.joblib # Trained RandomForest model (~17.8 MB)
├── catalog.json              # Knowledge base: roles, skills, milestones
├── catalog.py                # Catalog loading and validation
├── data/
│   └── real_roadmaps.jsonl  # 1,150 real student profiles
├── export_training_data.py   # Export logged roadmaps for training
├── README.md                 # ML model technical documentation
├── requirements.txt          # Python dependencies
├── roadmap.py                # Inference + fallback to rules
├── rules.py                  # Features, rules, safety layer
├── train.py                  # Model training with sklearn
├── render.yaml               # Deployment config for Render
└── tests/
    ├── conftest.py           # Pytest fixtures
    ├── test_api.py           # API endpoint tests
    ├── test_catalog.py       # Catalog validation tests
    ├── test_roadmap_fallback.py  # Fallback system tests
    └── test_rules_and_features.py # Rules and feature tests
```

### File Functions

| File | Purpose |
|------|---------|
| `app.py` | FastAPI service that exposes `/health` and `/api/roadmap` endpoints |
| `catalog.json` | **Editable knowledge base**: roles, skills, milestones with titles, hours, reasons |
| `catalog.py` | Loads catalog.json, validates structure, provides Python constants |
| `data/real_roadmaps.jsonl` | **Training data**: 1,150 real student roadmaps from campus drives |
| `export_training_data.py` | Converts Prisma database exports to JSONL format for retraining |
| `roadmap.py` | Inference: loads model, featurizes profile, predicts steps, falls back to rules |
| `rules.py` | **Core logic**: features (48 variables), rules teacher, safety layer, reasons |
| `train.py` | Training: uses sklearn RandomForest, combines synthetic + real data |
| `requirements.txt` | Python dependencies (fastapi, uvicorn, scikit-learn, numpy) |
| `render.yaml` | Docker deployment configuration for Render platform |

---

## How the ML Model Works

### 1. Input Features (48 total)
- **Course** (6): CSE, IT, ECE, EE, ME, OTHER (one-hot)
- **Role** (5): sde, web_developer, data_analyst, ml_engineer, cloud_devops (one-hot)
- **Goal** (4): product_company, service_company, startup, higher_studies (one-hot)
- **Time/Effort** (4): months_left, weekly_hours, total_hours, readiness
- **Current Skills** (14): All 14 skills with level 0-3
- **Skill Gaps** (14): Distance to role requirements for each skill
- **Aggregate Gap** (1): Sum of all gaps

### 2. Model Output (50 milestones)
Multi-label classification: binary label for each of 50 milestones
- Label 1 = "relevant for this student"
- Label 0 = "not relevant"

### 3. Training Process
1. Generate 8,000 synthetic student profiles with random skills, courses, goals
2. Assign "teacher labels" using rule-based system (`rules.rule_select`)
3. Load 1,150 real student roadmaps from campus drives
4. Train RandomForest with sample weights (real data weighted higher)
5. Evaluate on 20% test split
6. Save model to `artifacts/roadmap_model.joblib`

### 4. Inference Pipeline
```
Student Profile → Featurize (48 numbers) → Model Predicts (50 probabilities) 
→ Threshold ≥ 0.5 → Selected Steps → Safety Layer → Ordered Roadmap
```

### 5. Safety Layer (Always Applied)
- Drops steps already completed (skill ≥ milestone level)
- Adds missing prerequisites (closure)
- Ensures topological order
- Fits within 80% of available time budget
- Generates human-readable reasons for each step

---

## Model Configuration

**Algorithm:** RandomForestClassifier (sklearn)

**Hyperparameters:**
- n_estimators: 100
- max_depth: 14
- min_samples_leaf: 5
- n_jobs: -1 (use all CPU cores)
- random_state: 1 (reproducibility)

**Training Split:** 80% train, 20% test (random_state=1)

---

## Training Commands

```bash
cd ml
source .venv/bin/activate

# Train with default settings (8000 synthetic + 1150 real)
python train.py

# Train with synthetic + real data explicitly
python train.py --real data/real_roadmaps.jsonl

# Train with smaller synthetic set
python train.py --n 2000 --real data/real_roadmaps.jsonl

# Train and print evaluation metrics
python train.py --eval

# Train with all options
python train.py --n 8000 --real data/real_roadmaps.jsonl --eval
```

---

## Deployment

**Local:**
```bash
cd ml
uvicorn app:app --host 127.0.0.1 --port 8000
```

**Docker:**
```bash
docker build -t ctc-roadmap-ml .
docker run -p 8000:8000 ctc-roadmap-ml
```

**Render (production):** Uses `render.yaml` configuration

---

## Testing

```bash
cd ml
pytest -q
```

All 11 tests pass, verifying:
- Catalog validation
- Feature vector length (48)
- Safety layer constraints
- API endpoints
- Fallback behavior
- Demo student roadmaps
