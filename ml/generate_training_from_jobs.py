"""
Generate ML training data from company job descriptions in seed.sql.
Extracts required skills from job_roles table and creates training examples.
"""
import json
import re
from pathlib import Path
from catalog import (COURSES, GOALS, GOAL_ADJUST, ROLES, SKILL_LABELS, SKILLS)
from rules import (MIL_IDS, MIL, featurize, normalize_profile, rule_select, required_levels)

# Job roles from seed.sql mapped to skill requirements
# Based on actual company job descriptions

JOB_ROLE_SKILLS = {
    # BNY - Analyst Trainee
    'role_bny_at': {
        'skills': {'programming': 3, 'dsa': 3, 'sql': 2, 'communication': 3, 'aptitude': 2, 'projects': 2},
        'role': 'sde',
        'goal': 'product_company',
        'weekly_hours': 12,
        'readiness': 55,
        'description': 'BNY Analyst Trainee - Java, Python, SQL, Problem Solving'
    },
    # Cognizant - Programmer Analyst
    'role_cognizant_pa': {
        'skills': {'programming': 3, 'dsa': 2, 'sql': 2, 'communication': 2, 'aptitude': 2, 'projects': 2},
        'role': 'sde',
        'goal': 'service_company',
        'weekly_hours': 10,
        'readiness': 45,
        'description': 'Cognizant Programmer Analyst - DSA, OOP, Programming, SQL'
    },
    # Tudip - Digital (Development)
    'role_tudip_dev': {
        'skills': {'programming': 2, 'dsa': 2, 'web_basics': 2, 'fullstack': 1, 'communication': 2, 'projects': 2},
        'role': 'web_developer',
        'goal': 'product_company',
        'weekly_hours': 11,
        'readiness': 40,
        'description': 'Tudip Digital Development - Coding Skills, Aptitude, Communication'
    },
    # X-Byte - Junior Developer (Python) - Data Analyst track
    'role_xbyte_py': {
        'skills': {'programming': 3, 'sql': 3, 'statistics': 2, 'communication': 2, 'projects': 2},
        'role': 'data_analyst',
        'goal': 'service_company',
        'weekly_hours': 14,
        'readiness': 50,
        'description': 'X-Byte Junior Developer - Python, MySQL, MSSQL, DSA, OOP'
    },
    # X-Byte - Associate Project Coordinator
    'role_xbyte_apc': {
        'skills': {'programming': 1, 'communication': 3, 'aptitude': 3, 'projects': 2, 'extracurricular': 2},
        'role': 'pm_coordinator',
        'goal': 'service_company',
        'weekly_hours': 8,
        'readiness': 45,
        'description': 'X-Byte Associate Project Coordinator - Project Coordination, Documentation, Communication'
    },
    # Josh Technology - SDE
    'role_josh_sde': {
        'skills': {'programming': 3, 'dsa': 3, 'communication': 2, 'projects': 2, 'system_design': 1},
        'role': 'sde',
        'goal': 'product_company',
        'weekly_hours': 15,
        'readiness': 60,
        'description': 'Josh Technology Software Developer - DSA, Problem Solving, Communication'
    },
    # Josh Technology - Front End Developer
    'role_josh_fe': {
        'skills': {'programming': 2, 'web_basics': 3, 'fullstack': 2, 'communication': 2, 'projects': 2},
        'role': 'web_developer',
        'goal': 'product_company',
        'weekly_hours': 13,
        'readiness': 55,
        'description': 'Josh Technology Front End Developer - HTML5, CSS, JavaScript, Problem Solving'
    },
    # Josh Technology - QA Analyst
    'role_josh_qa': {
        'skills': {'programming': 2, 'sql': 2, 'web_basics': 2, 'communication': 2, 'projects': 1},
        'role': 'qa_testing',
        'goal': 'product_company',
        'weekly_hours': 10,
        'readiness': 40,
        'description': 'Josh Technology QA Analyst - HTML, CSS, SQL, APIs, Programming Basics'
    },
    # PwC - Specialist - Risk & Cyber Security
    'role_pwc_spec': {
        'skills': {'programming': 2, 'web_basics': 1, 'sql': 2, 'git': 2, 'cloud': 2, 'communication': 3, 'aptitude': 2},
        'role': 'cybersecurity',
        'goal': 'service_company',
        'weekly_hours': 12,
        'readiness': 45,
        'description': 'PwC Cybersecurity Specialist - Information Security, Report Writing, Communication'
    },
    # Techrays - Programmer Analyst
    'role_techrays_pa': {
        'skills': {'programming': 2, 'dsa': 2, 'web_basics': 2, 'fullstack': 1, 'communication': 2, 'projects': 2},
        'role': 'web_developer',
        'goal': 'service_company',
        'weekly_hours': 11,
        'readiness': 48,
        'description': 'Techrays Programmer Analyst - Programming, Problem Solving, Communication'
    },
    # NVIDIA - N.EX.T Hardware Engineering
    'role_nvidia_ncg': {
        'skills': {'programming': 3, 'dsa': 2, 'system_design': 2, 'cloud': 2, 'communication': 2, 'projects': 2},
        'role': 'cloud_devops',
        'goal': 'product_company',
        'weekly_hours': 16,
        'readiness': 58,
        'description': 'NVIDIA N.EX.T Hardware - Problem Solving, Analytical Skills, Hardware Fundamentals'
    },
    # DronaHQ - Full Stack Developer
    'role_dronahq_fsd': {
        'skills': {'programming': 2, 'dsa': 1, 'web_basics': 3, 'fullstack': 3, 'sql': 2, 'git': 2, 'projects': 2},
        'role': 'web_developer',
        'goal': 'product_company',
        'weekly_hours': 14,
        'readiness': 52,
        'description': 'DronaHQ Full Stack Developer - HTML, CSS, JavaScript, OOP, Node.js, MongoDB/MySQL'
    },
    # DronaHQ - AI Engineer
    'role_dronahq_ai': {
        'skills': {'programming': 3, 'statistics': 3, 'ml_basics': 3, 'sql': 2, 'cloud': 1, 'projects': 2},
        'role': 'ml_engineer',
        'goal': 'product_company',
        'weekly_hours': 15,
        'readiness': 55,
        'description': 'DronaHQ AI Engineer - Python, ML/DL/NLP, Scikit-learn/TensorFlow/PyTorch'
    }
}


def generate_training_from_jobs():
    """Generate training data from job descriptions."""
    output = []
    
    for job_id, job in JOB_ROLE_SKILLS.items():
        # Create profile based on job requirements
        skills = {s: job['skills'].get(s, 0) for s in SKILLS}
        profile = {
            "course": "CSE",  # Most jobs are for CSE
            "graduation_year": 2026,  # Mix of 2025-2027
            "skills": skills,
            "role": job['role'],
            "goal": job['goal'],
            "weekly_hours": job['weekly_hours'],
            "readiness": job['readiness']
        }
        
        # Normalize profile
        p = normalize_profile(profile)
        
        # Get required levels for this role/goal
        req = required_levels(p['role'], p['goal'])
        
        # Determine positive steps (skills below required level)
        positive_ids = set()
        negative_ids = set()
        step_ids = set()
        
        for mid in MIL_IDS:
            m = MIL[mid]
            s = m['skill']
            if s is None:
                # Placement steps
                if 'resume' in mid or 'linkedin' in mid:
                    positive_ids.add(mid)
                elif 'mock' in mid or 'company_research' in mid:
                    positive_ids.add(mid)
                elif 'internship' in mid or 'placement' in mid:
                    if p['readiness'] >= 40:
                        positive_ids.add(mid)
                continue
            
            cur = p['skills'].get(s, 0)
            target = m['to_level']
            
            if cur < target <= req.get(s, 0):
                positive_ids.add(mid)
                step_ids.add(mid)
            elif cur >= target:
                # Already at or above required level
                negative_ids.add(mid)
            else:
                # Above role requirement, not needed
                negative_ids.add(mid)
        
        # Remove negative from step_ids if present
        step_ids = step_ids - negative_ids
        
        # Add some noise - occasionally include steps that aren't strictly needed
        if len(step_ids) < 5:
            # Student is very early stage, add basic steps
            for mid in ['prog_basics', 'dsa_basics', 'git_basics', 'sql_basics']:
                if mid not in step_ids and mid not in negative_ids:
                    positive_ids.add(mid)
                    step_ids.add(mid)
        
        output.append({
            "profile": {
                "course": p['course'],
                "graduation_year": profile['graduation_year'],
                "skills": {s: p['skills'][s] for s in SKILLS},
                "role": p['role'],
                "goal": p['goal'],
                "weekly_hours": p['weekly_hours'],
                "readiness": p['readiness']
            },
            "positive_ids": sorted(list(positive_ids)),
            "negative_ids": sorted(list(negative_ids)),
            "step_ids": sorted(list(step_ids)),
            "kind": "expert",
            "description": job['description']
        })
    
    return output


if __name__ == "__main__":
    output = generate_training_from_jobs()
    
    output_path = Path("/Users/payalgoel/Desktop/Campus to Career/ml/data/real_roadmaps.jsonl")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with output_path.open('w', encoding='utf-8') as f:
        for row in output:
            f.write(json.dumps(row) + '\n')
    
    print(f"Generated {len(output)} training examples from job descriptions")
    print(f"Saved to: {output_path}")
    
    # Print summary
    print("\nJob roles covered:")
    for row in output:
        job_desc = row.get('description', '')
        profile = row.get('profile', {})
        role = profile.get('role', 'unknown')
        print(f"  - {role}: {len(row['positive_ids'])} positive, {len(row['negative_ids'])} negative steps")
