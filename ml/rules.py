"""
rules.py  -  everything that is NOT machine learning:
  * turning a student profile into numbers (features)
  * rule-based roadmap (teacher + fallback)
  * safety steps applied to ANY roadmap (prerequisites, order, time limit)
  * human-readable reason for every step

TODO(SHAP): replace or augment template reasons with SHAP feature attributions later.
"""
from __future__ import annotations

import heapq
import math
from datetime import date

from catalog import (COURSES, GOALS, GOAL_ADJUST, LEVELS, MILESTONES, ROLES,
                     SKILL_LABELS, SKILLS)

MIL = {m["id"]: m for m in MILESTONES}
MIL_IDS = [m["id"] for m in MILESTONES]
ROLE_KEYS = list(ROLES.keys())
TIME_BUDGET_SHARE = 0.8  # use at most 80% of the student's available hours


def refresh_indexes() -> None:
    """Call after catalog.reload_catalog() so rules see the new milestones."""
    global MIL, MIL_IDS, ROLE_KEYS
    from catalog import MILESTONES as MS, ROLES as RS
    MIL = {m["id"]: m for m in MS}
    MIL_IDS = [m["id"] for m in MS]
    ROLE_KEYS = list(RS.keys())


# ---------------------------------------------------------------- profile
def months_left_from_year(grad_year, today=None):
    """Assumes graduation in May of the graduation year."""
    today = today or date.today()
    months = (grad_year - today.year) * 12 + (5 - today.month)
    return max(1, min(48, months))


def normalize_profile(profile):
    p = dict(profile)
    if "months_left" not in p:
        p["months_left"] = months_left_from_year(p["graduation_year"])
    p["skills"] = {s: int(p.get("skills", {}).get(s, 0)) for s in SKILLS}
    p["weekly_hours"] = max(1, float(p["weekly_hours"]))
    p["readiness"] = float(p.get("readiness", 0))
    # Support for completed step IDs (to mark steps as done without changing skill levels)
    p["completed_ids"] = list(p.get("completed_ids", []))
    return p


def required_levels(role, goal):
    req = dict(ROLES[role]["required"])
    for skill, delta in GOAL_ADJUST.get(goal, {}).items():
        if req[skill] > 0:
            req[skill] = max(0, min(3, req[skill] + delta))
    return req


def total_hours(p):
    return p["weekly_hours"] * 4.3 * p["months_left"]


# ---------------------------------------------------------------- features
def feature_names():
    names = [f"course_{c}" for c in COURSES]
    names += [f"role_{r}" for r in ROLE_KEYS]
    names += [f"goal_{g}" for g in GOALS]
    names += ["months_left", "weekly_hours", "total_hours", "readiness"]
    names += [f"skill_{s}" for s in SKILLS]
    names += [f"gap_{s}" for s in SKILLS]
    names += ["gap_total"]
    return names


def featurize(p):
    req = required_levels(p["role"], p["goal"])
    gaps = [max(0, req[s] - p["skills"][s]) for s in SKILLS]
    row = [1.0 if p["course"] == c else 0.0 for c in COURSES]
    row += [1.0 if p["role"] == r else 0.0 for r in ROLE_KEYS]
    row += [1.0 if p["goal"] == g else 0.0 for g in GOALS]
    row += [p["months_left"], p["weekly_hours"], total_hours(p), p["readiness"]]
    row += [p["skills"][s] for s in SKILLS]
    row += gaps
    row += [sum(gaps)]
    return row


# ---------------------------------------------------------------- rules
def is_done(mid, p):
    """Check if a step is done: either skill level >= required, or in completed_ids."""
    m = MIL[mid]
    skills = p["skills"]
    
    # Skill steps: check skill level
    if m["skill"] is not None:
        return skills.get(m["skill"], 0) >= m["to_level"]
    
    # Placement steps: check if in completed_ids
    return mid in p.get("completed_ids", [])


def rule_select(p):
    """Rule engine: which steps does this student need? (before safety steps)"""
    req = required_levels(p["role"], p["goal"])
    sel = set()
    for m in MILESTONES:
        s = m["skill"]
        if s is None:
            continue
        cur = p["skills"][s]
        if cur < m["to_level"] <= req[s]:
            if m["to_level"] == 3 and p["readiness"] < 40:
                continue  # beginners get advanced steps in a later refresh
            sel.add(m["id"])

    ml, r, goal, role = p["months_left"], p["readiness"], p["goal"], p["role"]
    if ml <= 18:
        sel.add("resume_ats")
    if 6 <= ml <= 24:
        sel.add("linkedin_github")
    if r >= 50 or ml <= 8:
        sel.add("mock_interview")
    if ml <= 8 and r >= 40 and goal != "higher_studies":
        sel.add("company_research")
    if goal == "higher_studies":
        sel.add("higher_studies_prep")

    # Career steps carried over from the TypeScript journey templates
    # coding_contests inflation fix: only add if role needs DSA level >= 2
    if ml >= 3 and req.get("dsa", 0) >= 2:
        sel.add("coding_contests")
    if ml >= 6 and p["skills"]["programming"] < 3:
        sel.add("proj_mini")
    if req.get("programming", 0) >= 2 and p["skills"]["programming"] >= 1:
        sel.add("git_basics")
    # web_js: added for web_developer roles or when sde needs web_basics >= 2
    if role == "web_developer" or (role == "sde" and req.get("web_basics", 0) >= 2):
        sel.add("web_js")
    if ml <= 18 and req.get("projects", 0) >= 2:
        sel.add("proj_major")

    return sel


# ---------------------------------------------------------------- safety steps
def _closure(selected, skills):
    """Add every missing prerequisite (skipping what the student already knows)."""
    out, stack = set(), list(selected)
    while stack:
        mid = stack.pop()
        if mid in out:
            continue
        out.add(mid)
        for pre in MIL[mid]["prereqs"]:
            if not is_done(pre, skills) and pre not in out:
                stack.append(pre)
    return out


def _order(ids, p, scores=None):
    """Topological order: prerequisites first, higher-priority steps first.
    
    Args:
        ids: set of step IDs to order
        p: normalized profile
        scores: optional dict[mid, float] with model probabilities for priority
    """
    ml = p["months_left"]

    def priority(mid):
        """Calculate step priority: higher = should come first."""
        score = scores.get(mid, 1.0) if scores else 1.0
        m = MIL[mid]
        
        # Gap factor: larger gap = higher priority
        gap = 1
        if m["skill"]:
            req = required_levels(p["role"], p["goal"])[m["skill"]]
            gap = max(1, req - p["skills"].get(m["skill"], 0))
        
        # Goal weight
        goal_weight = 1.0
        if ml <= 8 and m["skill"] is None:
            # Placement-readiness steps
            goal_weight = 1.25
        if m["id"] == "higher_studies_prep" and p["goal"] != "higher_studies":
            goal_weight = 0.5
        
        return score * gap * goal_weight / max(1, m["hours"])

    def key(mid):
        priority_score = -priority(mid)  # Negative because heapq is min-heap
        stage = MIL[mid]["stage"]
        if mid in ("resume_ats", "mock_interview", "placement_applications"):
            if ml <= 6:
                stage = 0
            elif ml <= 12:
                stage = 2
        return (priority_score, stage, MIL_IDS.index(mid))

    indeg = {m: sum(1 for pre in MIL[m]["prereqs"] if pre in ids) for m in ids}
    heap = [(key(m), m) for m in ids if indeg[m] == 0]
    heapq.heapify(heap)
    result = []
    while heap:
        _, mid = heapq.heappop(heap)
        result.append(mid)
        for other in ids:
            if mid in MIL[other]["prereqs"]:
                indeg[other] -= 1
                if indeg[other] == 0:
                    heapq.heappush(heap, (key(other), other))
    return result


def finalize(p, selected, scores=None):
    """selected (from rules OR model) -> (kept_ordered, auto_added, dropped_for_time, note)
    
    Args:
        p: normalized profile
        selected: set of step IDs selected by rules/model
        scores: optional dict[mid, float] with model probabilities for priority
    """
    skills = p["skills"]
    completed_ids = p.get("completed_ids", [])
    selected = {m for m in selected if m in MIL and not is_done(m, p)}
    full = _closure(selected, p)
    ordered = _order(full, p, scores)

    budget = TIME_BUDGET_SHARE * total_hours(p)
    kept, used = [], 0.0
    dropped = []
    
    # Reserve up to 20% of budget for placement steps when months_left <= 12
    placement_budget = 0.2 * budget if p["months_left"] <= 12 else 0
    placement_used = 0.0
    
    for mid in ordered:
        m = MIL[mid]
        prereqs_ok = all(is_done(pre, p) or pre in kept for pre in m["prereqs"])
        
        if prereqs_ok and used + m["hours"] <= budget:
            # Check if this is a placement step (skill is None)
            is_placement = m["skill"] is None
            
            # For placement steps, also check placement_budget
            if is_placement:
                if placement_used + m["hours"] <= placement_budget or placement_budget <= 0:
                    kept.append(mid)
                    used += m["hours"]
                    placement_used += m["hours"]
                else:
                    dropped.append(mid)
            else:
                kept.append(mid)
                used += m["hours"]
        else:
            dropped.append(mid)
    
    dropped = [m for m in ordered if m not in kept]
    
    # Generate feasibility note if needed
    note = None
    if p["months_left"] <= 12:
        # Calculate hours needed to meet role requirements
        req = required_levels(p["role"], p["goal"])
        needed_hours = 0
        for m in MILESTONES:
            if m["skill"] and m["to_level"] <= req.get(m["skill"], 0):
                if not is_done(m["id"], p) and m["id"] not in kept:
                    needed_hours += m["hours"]
        
        if needed_hours > budget * 0.8 and needed_hours > 0:
            role_label = ROLES[p["role"]]["label"]
            note = f"Meeting the {role_label} requirements needs about {needed_hours} hours; you have about {int(budget)} available."
    
    return kept, full - selected, dropped, note


def count_violations(ordered, p):
    """How many steps appear before one of their prerequisites? (must be 0)"""
    bad = 0
    for i, mid in enumerate(ordered):
        for pre in MIL[mid]["prereqs"]:
            if not is_done(pre, p) and pre not in ordered[:i]:
                bad += 1
    return bad


# ---------------------------------------------------------------- reasons
def explain(mid, p, needed_for=None):
    m = MIL[mid]
    parts = []
    role_name = ROLES[p["role"]]["label"]
    
    if needed_for:
        parts.append(f"This must come first because it unlocks \"{MIL[needed_for]['title']}\".")
    elif m["skill"]:
        req = required_levels(p["role"], p["goal"])[m["skill"]]
        cur = p["skills"][m["skill"]]
        label = SKILL_LABELS[m["skill"]]
        to_level = m["to_level"]
        
        # Fix: if to_level > role required, use neutral sentence
        if to_level > req:
            parts.append(
                f"Your {label} level is {LEVELS[cur]}; this step supports your plan "
                f"beyond what {role_name} requires."
            )
        else:
            parts.append(
                f"Your {label} level is {LEVELS[cur]} and {role_name} needs {LEVELS[req]}; "
                f"this step takes you to {LEVELS[to_level]}."
            )
    elif m["skill"] is None:  # Placement steps
        if mid == "resume_ats":
            parts.append(f"You have about {p['months_left']} months left before placement season. Your resume decides if you even get a first call.")
        elif mid == "linkedin_github":
            parts.append(f"You have about {p['months_left']} months left to prepare your online presence. Recruiters check these before interviews.")
        elif mid == "mock_interview":
            parts.append(f"You have about {p['months_left']} months left and readiness {p['readiness']:.0f}/100. Practice under real conditions before the real thing.")
        elif mid == "company_research":
            parts.append(f"You have about {p['months_left']} months left. Know where you're applying and why you want to join.")
        elif mid == "coding_contests":
            parts.append(f"Contest performance demonstrates problem-solving skills.")
        elif mid == "internship_search":
            parts.append(f"You have about {p['months_left']} months left to secure an internship, which is the strongest route to full-time offers.")
        elif mid == "higher_studies_prep":
            parts.append("Your goal is higher studies, so exam preparation starts early.")
        elif mid == "placement_applications":
            parts.append(f"Placement season is the time to apply widely.")
        else:
            parts.append(m["why"])
    else:
        parts.append(m["why"])
    
    weeks = math.ceil(m["hours"] / max(1.0, p["weekly_hours"]))
    unit = "week" if weeks == 1 else "weeks"
    parts.append(f"About {m['hours']} hours, roughly {weeks} {unit} at {p['weekly_hours']:.0f} h/week.")
    return " ".join(parts)


def build_steps(p, selected, source, scores=None):
    kept, added, dropped, note = finalize(p, selected, scores)
    steps = []
    for i, mid in enumerate(kept, 1):
        needed_for = None
        if mid in added:
            needed_for = next((o for o in kept if mid in MIL[o]["prereqs"]), None)
        steps.append({
            "step": i, "id": mid, "title": MIL[mid]["title"],
            "hours": MIL[mid]["hours"], "reason": explain(mid, p, needed_for),
            "added_as_prerequisite": mid in added,
        })
    return {
        "source": source,
        "steps": steps,
        "total_hours": sum(s["hours"] for s in steps),
        "hours_available": round(TIME_BUDGET_SHARE * total_hours(p)),
        "skipped_for_lack_of_time": [MIL[m]["title"] for m in dropped],
        "note": note,
    }


def rule_roadmap(p):
    return build_steps(p, rule_select(p), source="rules")
