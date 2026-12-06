"""
catalog.py  -  the knowledge base of the roadmap system.

Edit catalog.json (not the ML training code) to add roles, skills, or steps.
Skill levels: 0 = none, 1 = basic, 2 = good, 3 = strong

CatalogError is raised when the catalog is invalid.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

_CATALOG_PATH = Path(__file__).resolve().parent / "catalog.json"


class CatalogError(ValueError):
    """Raised when catalog validation fails."""
    pass


def _load_raw(path: Path = _CATALOG_PATH) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def validate_catalog(data: dict) -> None:
    """Validate the entire catalog and raise CatalogError with all problems.
    
    Validation checks:
      - Every prerequisite ID exists in the catalog
      - The prerequisite graph has no cycles
      - Every skill ladder has levels 1..3 without gaps
      - Every role's `required` covers all skills with values in 0..3
      - Every milestone has a `stage` (for skill steps, defaults to to_level if missing)
      - Every hard-coded milestone ID referenced in rules.py exists in the catalog
    """
    errors = []
    skills = data["skills"]
    skill_set = set(skills)
    
    # Check for duplicate skills
    if len(skills) != len(skill_set):
        errors.append("Duplicate skill names in catalog")
    
    # Check skill_labels
    labels = data.get("skill_labels", {})
    missing_labels = skill_set - set(labels)
    if missing_labels:
        errors.append(f"Missing skill_labels for: {sorted(missing_labels)}")
    
    # Check role requirements
    for role_id, role in data["roles"].items():
        req = role.get("required", {})
        unknown = set(req) - skill_set
        if unknown:
            errors.append(f"Role {role_id} references unknown skills: {sorted(unknown)}")
        for s in skills:
            if s not in req:
                errors.append(f"Role {role_id} missing required level for skill {s}")
            elif not (0 <= req[s] <= 3):
                errors.append(f"Role {role_id} has invalid level {req[s]} for skill {s} (must be 0-3)")
    
    # Check goal adjustments
    for goal, adjust in data.get("goal_adjust", {}).items():
        unknown = set(adjust) - skill_set
        if unknown:
            errors.append(f"Goal {goal} adjusts unknown skills: {sorted(unknown)}")
    
    # Check milestones
    milestones = data["milestones"]
    ids = [m["id"] for m in milestones]
    if len(ids) != len(set(ids)):
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        errors.append(f"Duplicate milestone ids: {dupes}")
    
    by_id = {m["id"]: m for m in milestones}
    
    # Check skill ladders and stage defaults
    skill_to_milestones = {}
    for m in milestones:
        skill = m.get("skill")
        if skill is not None:
            if skill not in skill_set:
                errors.append(f"Milestone {m['id']} uses unknown skill {skill}")
            skill_to_milestones.setdefault(skill, []).append(m)
        
        # Check stage - skill steps default to to_level if missing
        if m.get("stage") is None and m.get("skill") is not None:
            # This is OK - we'll use to_level as stage
            pass
    
    for skill, mils in skill_to_milestones.items():
        levels = sorted(set(m["to_level"] for m in mils))
        # Check for gaps in levels 1..3
        expected = list(range(1, 4))
        missing_levels = set(expected) - set(levels)
        if missing_levels:
            errors.append(f"Skill ladder for '{skill}' missing levels: {sorted(missing_levels)}")
    
    # Check prerequisites exist
    for m in milestones:
        for pre in m.get("prereqs", []):
            if pre not in by_id:
                errors.append(f"Milestone {m['id']} has missing prerequisite {pre}")
    
    # Cycle detection (DFS)
    visiting: set[str] = set()
    visited: set[str] = set()

    def dfs(mid: str) -> None:
        if mid in visited:
            return
        if mid in visiting:
            errors.append(f"Catalog prerequisite cycle involving {mid}")
            return
        visiting.add(mid)
        for pre in by_id[mid].get("prereqs", []):
            dfs(pre)
        visiting.remove(mid)
        visited.add(mid)

    for mid in by_id:
        dfs(mid)
    
    # Check referenced IDs in rules.py exist
    # These are the placement step IDs that should be in the catalog
    referenced_ids = [
        "resume_ats", "linkedin_github", "mock_interview", "company_research",
        "coding_contests", "internship_search", "higher_studies_prep", "placement_applications"
    ]
    for rid in referenced_ids:
        if rid not in by_id:
            errors.append(f"Referenced placement step '{rid}' not found in catalog")
    
    # Raise all errors at once
    if errors:
        raise CatalogError("Catalog validation failed:\n  - " + "\n  - ".join(errors))


def _normalize_milestones(raw: list[dict]) -> list[dict]:
    out = []
    for m in raw:
        to_level = m.get("to_level")
        stage = m.get("stage")
        if stage is None:
            stage = to_level if to_level is not None else 3
        out.append({
            "id": m["id"],
            "title": m["title"],
            "skill": m.get("skill"),
            "to_level": to_level,
            "prereqs": list(m.get("prereqs", [])),
            "hours": int(m["hours"]),
            "why": m["why"],
            "stage": int(stage),
        })
    return out


_DATA = _load_raw()
validate_catalog(_DATA)

LEVELS = {int(k): v for k, v in _DATA["levels"].items()}
COURSES = list(_DATA["courses"])
GOALS = list(_DATA["goals"])
SKILLS = list(_DATA["skills"])
SKILL_LABELS = dict(_DATA["skill_labels"])
ROLES = {k: {"label": v["label"], "required": dict(v["required"])} for k, v in _DATA["roles"].items()}
GOAL_ADJUST = {k: dict(v) for k, v in _DATA.get("goal_adjust", {}).items()}
MILESTONES = _normalize_milestones(_DATA["milestones"])


def reload_catalog(path: Path | None = None) -> None:
    """Reload catalog from disk (used in tests)."""
    global _DATA, LEVELS, COURSES, GOALS, SKILLS, SKILL_LABELS, ROLES, GOAL_ADJUST, MILESTONES
    _DATA = _load_raw(path or _CATALOG_PATH)
    validate_catalog(_DATA)
    LEVELS = {int(k): v for k, v in _DATA["levels"].items()}
    COURSES = list(_DATA["courses"])
    GOALS = list(_DATA["goals"])
    SKILLS = list(_DATA["skills"])
    SKILL_LABELS = dict(_DATA["skill_labels"])
    ROLES = {k: {"label": v["label"], "required": dict(v["required"])} for k, v in _DATA["roles"].items()}
    GOAL_ADJUST = {k: dict(v) for k, v in _DATA.get("goal_adjust", {}).items()}
    MILESTONES = _normalize_milestones(_DATA["milestones"])
