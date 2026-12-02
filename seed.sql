-- =========================================================
-- Campus to Career (RGPV / SISTec) - Genuine Seed Data
-- Derived from README.md + Campus Placement JDs (2025-2027)
-- =========================================================

-- 1. Users (matches README demo accounts + coordinator/admin)
INSERT INTO "users" ("id", "email", "password_hash", "name", "role", "is_onboarded", "created_at", "updated_at") VALUES
  ('usr_student_aarav', 'student@college.edu', '$2b$10$demoHashForAaravSeedOnly000000000000000000000000000001', 'Aarav Sharma', 'STUDENT', true, NOW(), NOW()),
  ('usr_student_newbie', 'newbie@college.edu', '$2b$10$demoHashForNewbieSeedOnly00000000000000000000000000002', 'Riya Verma', 'STUDENT', false, NOW(), NOW()),
  ('usr_coord_meera', 'sarah.c@college.edu', '$2b$10$demoHashForCoordSeedOnly000000000000000000000000000003', 'Prof. Meera Joshi', 'COORDINATOR', true, NOW(), NOW()),
  ('usr_admin_root', 'admin@college.edu', '$2b$10$demoHashForAdminSeedOnly00000000000000000000000000000004', 'Campus TPO Admin', 'ADMIN', true, NOW(), NOW())
ON CONFLICT ("email") DO NOTHING;

-- 2. Student Profile (Aarav Sharma, Year 2 CSE, RGPV/SISTec, CGPA 8.7, Score 78)
INSERT INTO "student_profiles" (
  "id", "user_id", "full_name", "phone", "college", "campus_code", "branch",
  "current_year", "graduation_year", "cgpa", "tenth_percentage", "twelfth_percentage",
  "active_backlogs", "boat_registered", "pan_name_verified", "has_passport_or_voter_id",
  "skills", "target_role", "domains", "talents", "career_goal", "weekly_hours",
  "readiness", "skill_levels", "skill_assessments", "profile_completion",
  "development_score", "placement_eligible", "created_at", "updated_at"
) VALUES (
  'prof_aarav_01',
  'usr_student_aarav',
  'Aarav Sharma',
  '+91-9826000001',
  'Sagar Institute of Science and Technology (SISTec)',
  'SISTec-R',
  'CSE',
  2,
  2028,
  8.7,
  88.4,
  85.2,
  0,
  false,
  true,
  true,
  ARRAY['JavaScript', 'TypeScript', 'React', 'Node.js', 'SQL', 'Git', 'DSA'],
  'sde',
  ARRAY['Full Stack Web', 'Backend & APIs', 'Cloud & DevOps'],
  ARRAY['Hackathons', 'Technical Blogging'],
  'PRODUCT_COMPANY',
  14,
  68,
  '{"programming":3,"dsa":2,"web_basics":3,"fullstack":2,"sql":2,"git":2,"statistics":1,"ml_basics":1,"system_design":1,"cloud":1,"aptitude":2,"communication":2,"projects":2,"extracurricular":2}'::jsonb,
  '{"dsa":{"scorePct":75,"mappedLevel":2,"source":"quiz"},"sql":{"scorePct":67,"mappedLevel":2,"source":"quiz"}}'::jsonb,
  92,
  78,
  true,
  NOW(),
  NOW()
) ON CONFLICT ("user_id") DO NOTHING;

-- 3. Company Drives & Job Roles (from provided JDs: BNY, Cognizant, Tudip, X-Byte, Josh Tech, PwC, Techrays, NVIDIA, DronaHQ)
INSERT INTO "company_drives" (
  "id", "company_name", "legal_entity_name", "industry", "company_size", "headquarters",
  "website_url", "batch_year", "drive_date", "reg_starts_at", "reg_ends_at", "venue_or_mode",
  "registration_portal", "min_cgpa", "min_percentage_all", "max_active_backlogs",
  "female_only", "boat_not_allowed", "eligible_courses", "selection_rounds", "required_docs", "compliance_notes", "created_at"
) VALUES
  (
    'drv_bny_2026', 'BNY', 'The Bank of New York Mellon Corporation', 'Banking / Financial Services / Investment',
    '10,000+', 'New York, NY (India: Pune & Chennai)', 'https://www.bny.com', 2026,
    '2026-03-14T00:00:00Z', '2026-03-03T15:00:00Z', '2026-03-10T18:00:00Z', 'Online / Pune & Chennai',
    'POD', 7.0, 70.0, 0, true, true,
    ARRAY['B.Tech CSE (SISTec-R)', 'B.Tech CSE (SISTec-E)', 'B.Tech CSE (SISTec GN)', 'B.Tech AIDS (SISTec GN)', 'B.Tech AIML (SISTec-R)', 'B.Tech IoT (SISTec-E/R)', 'B.Tech Cyber Security (SISTec GN)'],
    '["Round 1: Online coding assessment (48h window, Mar 14-15, 2026)", "Round 2: Advanced coding & SQL/MCQs (Mar 21-22, 2026, webcam required)", "Round 3: Final Interview (Mar 27, 2026 onwards)"]'::jsonb,
    '{"registration":["Name","Email","Password via auth email"],"interview":["Functional webcam & browser access"],"onboarding":["BOAT non-registration declaration"]}'::jsonb,
    'Female candidates only; no prior BOAT registration; no standing backlogs; 7.0 CGPA / 70% across 10th, 12th, and UG.',
    NOW()
  ),
  (
    'drv_cognizant_2025', 'Cognizant', 'Cognizant Technology Solutions Corporation', 'IT Services & IT Consulting',
    '10,001+', 'Teaneck, New Jersey, USA', 'https://www.cognizant.com', 2025,
    '2025-04-17T00:00:00Z', '2025-04-13T13:00:00Z', '2025-04-15T16:00:00Z', 'Superset / Pan-India Offices',
    'Superset', 6.0, 60.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech ECE', 'B.Tech EE'],
    '["Round 1: Communication assessment (Apr 17, 2025)", "Round 2: Aptitude & Technical assessment (Apr 21-22, 2025)", "Round 3: Technical Interview (May 2025)"]'::jsonb,
    '{"registration":["Resume with passport photo","Industry certificate (if available)"],"interview":["College ID","10th/12th/UG marksheets & degree docs"],"onboarding":["PAN card (exact name match)","Voter ID or Passport"]}'::jsonb,
    'Minimum 60% in X, XII, Diploma, UG (59.9% rounding not allowed); no standing arrears; Indian nationals/OCIs.',
    NOW()
  ),
  (
    'drv_tudip_2026', 'Tudip Technologies', 'Tudip Technologies Pvt. Ltd.', 'IT Product & Services',
    '501 - 2,000', 'Pune, Maharashtra', 'http://www.tudip.com/', 2026,
    '2026-01-16T09:30:00Z', '2026-01-06T13:00:00Z', '2026-01-09T17:00:00Z', 'SISTec Campus (Role: Pune)',
    'POD', NULL, NULL, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech Cyber Security'],
    '["Pre-Placement Talk", "Aptitude Test", "Coding Round", "Technical Interview", "HR Interview"]'::jsonb,
    '{"drive":["2 copies of updated resume","Any 2 IDs (Aadhaar/PAN/College ID)","Formal attire mandatory"]}'::jsonb,
    'Formal attire mandatory on SISTec campus; registered students only.',
    NOW()
  ),
  (
    'drv_xbyte_2026', 'X-Byte Enterprise Solutions', 'XByte Technolabs Private Limited', 'IT Services & Consulting',
    '201 - 500', 'Ahmedabad, India & Atlanta, GA', 'https://www.xbytesolutions.com/', 2026,
    '2026-01-01T00:00:00Z', '2025-11-20T16:00:00Z', '2025-11-23T18:00:00Z', 'Ahmedabad, Gujarat (WFO)',
    'POD', NULL, 60.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech Cyber Security', 'CSE/IT Allied'],
    '["Resume Screening", "Aptitude + Logical + Technical Test", "Role Test (30 MCQs >50% + Python practical or Written test)", "Technical Interview", "HR & Final Interview"]'::jsonb,
    '{"onboarding":["1.5-year service bond: original 10th/12th marksheet or Rs. 60,000 cheque / 2x monthly salary"]}'::jsonb,
    '60% in graduation, no active backlogs; candidates may apply to only one position; 1.5-year bond.',
    NOW()
  ),
  (
    'drv_josh_2027', 'Josh Technology Group', 'JTG E-Business Software Pvt. Ltd.', 'IT Product & Services',
    '101 - 500', 'Gurugram, Haryana', 'http://www.joshtechnology.group.com', 2027,
    '2026-12-01T00:00:00Z', '2026-09-25T13:00:00Z', '2026-09-26T16:00:00Z', 'Gurugram / Gurgaon (WFO)',
    'POD', NULL, 70.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech ECE', 'B.Tech Cyber Security'],
    '["Online Assessment I", "Online Assessment II", "Technical Interview I", "Technical Interview II", "Technical Interview III"]'::jsonb,
    '{"onboarding":["Signed security cheque of INR 1,00,000 for 6-month internship + 6-month FTE bond"]}'::jsonb,
    '70% throughout academics; 6-month internship + full-time role with INR 1,00,000 bond/cheque security.',
    NOW()
  ),
  (
    'drv_pwc_2025', 'PwC India', 'PricewaterhouseCoopers India', 'Business Consulting & Risk/Cyber Advisory',
    '10,001+', 'Kolkata (Pan-India offices incl. Bhopal)', 'http://www.pwc.in', 2025,
    '2025-05-01T00:00:00Z', '2025-04-28T16:00:00Z', '2025-04-30T23:00:00Z', 'Pan-India (Superset)',
    'Superset', NULL, 60.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech ECE', 'B.Tech Cyber Security'],
    '["Eligibility Check", "Registration", "Online Assessment", "Business Discussion", "Offer Letter"]'::jsonb,
    '{"registration":["Superset profile & academic records"]}'::jsonb,
    '60% throughout academics with no active backlog.',
    NOW()
  ),
  (
    'drv_techrays_2027', 'Techrays Labs', 'Techrays Labs Private Limited', 'IT Services & Product Engineering',
    '101 - 500', 'Ahmedabad, Gujarat', 'https://techrayslabs.com/', 2027,
    '2027-01-01T00:00:00Z', '2026-11-17T13:30:00Z', '2026-11-18T14:00:00Z', 'Remote Internship -> Ahmedabad On-Site',
    'POD', 6.0, 60.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech Cyber Security'],
    '["Aptitude Test", "Technical & Logical Test (Coding)", "Personal Interview"]'::jsonb,
    '{"onboarding":["Academic certificates & ID verification"]}'::jsonb,
    'Minimum 60% / 6.0 CGPA from 10th onwards with no backlogs; Jan-Jun 2027 remote internship (no stipend), Jul-Dec 2027 on-site probation (INR 22,220/mo), Jan 2028 FTE (4.00-4.50 LPA).',
    NOW()
  ),
  (
    'drv_nvidia_2026', 'NVIDIA', 'NVIDIA Corporation', 'Technology / Accelerated Computing & AI',
    '10,000+', 'Santa Clara, CA (India: Bengaluru)', 'https://www.nvidia.com', 2026,
    '2026-04-12T20:30:00Z', '2026-03-26T15:00:00Z', '2026-04-01T17:00:00Z', 'HackerRank / Bengaluru',
    'POD', 7.5, NULL, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech ECE', 'B.Tech Cyber Security'],
    '["N.EX.T Basic Test on HackerRank (Apr 12, 2026)", "N.EX.T Advanced Hardware Test on HackerRank (Apr 19, 2026)", "Technical Interview I - Virtual (Apr 27-29, 2026)", "Technical Interview II - In-Person (May 10, 2026 onwards)"]'::jsonb,
    '{"assessment":["HackerRank proctored test; zero malpractice policy"]}'::jsonb,
    'CGPA 7.5 and above; strong problem-solving and hardware/systems fundamentals.',
    NOW()
  ),
  (
    'drv_dronahq_2026', 'Deltecs Infotech (DronaHQ)', 'Deltecs Infotech Pvt. Ltd.', 'Software Development / Low-Code Platform',
    '101 - 500', 'Mumbai, Maharashtra', 'https://www.dronahq.com', 2026,
    '2025-08-20T00:00:00Z', '2025-08-13T16:00:00Z', '2025-08-17T18:00:00Z', 'Remote (WFH) / Mumbai',
    'POD', NULL, 65.0, 0, false, false,
    ARRAY['B.Tech CSE', 'B.Tech AIDS', 'B.Tech AIML', 'B.Tech IoT', 'B.Tech ECE', 'B.Tech Cyber Security'],
    '["Online Screening (Aptitude + Technical)", "Online Screening Test", "Company Presentation & Q&A", "Technical Interview", "HR Interview"]'::jsonb,
    '{"onboarding":["10th, 12th/Diploma, and Graduation marksheets"]}'::jsonb,
    '65% and above in X, XII/Diploma, and Graduation with no active backlogs; 6-month WFH internship at INR 10,000/month + performance-based PPO.',
    NOW()
  )
ON CONFLICT ("id") DO NOTHING;

INSERT INTO "job_roles" (
  "id", "drive_id", "title", "role_category", "work_mode", "locations",
  "compensation_type", "internship_months", "stipend_monthly_inr", "probation_stipend_inr",
  "fixed_ctc_inr", "max_ctc_inr", "bonus_breakdown", "bond_type", "bond_months",
  "bond_amount_inr", "bond_details", "joining_window", "responsibilities", "required_skills", "preferred_skills", "created_at"
) VALUES
  ('role_bny_at', 'drv_bny_2026', 'Analyst Trainee', 'sde', 'WFO', ARRAY['Pune', 'Chennai'], 'FULL_TIME', NULL, NULL, NULL, 2200000, 2200000, '{"prizes":["Winner INR 1,00,000","2 Runners-up INR 50,000 each","2 Second Runners-up INR 25,000 each","10 Consolation INR 10,000 each"]}'::jsonb, 'NONE', NULL, NULL, NULL, '2026-08-12', ARRAY['Design, develop, test, and automate software across SDLC', 'Write design specs and scalable solutions in agile teams'], ARRAY['Java 8+', 'Python', 'SQL', 'Problem Solving'], ARRAY['SDLC', 'Agile', 'Communication'], NOW()),
  ('role_cog_pa', 'drv_cognizant_2025', 'Programmer Analyst (GenC / GenC Next / GenC Pro)', 'sde', 'WFO', ARRAY['India'], 'FULL_TIME', NULL, NULL, NULL, 400000, 675000, '{"tiers":{"GenC":"4.00 LPA","GenC Pro":"5.40 LPA","GenC Next":"6.75 LPA"}}'::jsonb, 'NONE', NULL, NULL, NULL, '2025 Batch', ARRAY['Develop, maintain, test, debug, and deploy code', 'Create low-level design and test scenarios in Agile SDLC'], ARRAY['DSA', 'OOP', 'Programming', 'SQL'], ARRAY['Java', 'Spring Boot', 'Python', '.NET', 'AWS/Azure/GCP', 'SAP/Salesforce/ServiceNow'], NOW()),
  ('role_tudip_dev', 'drv_tudip_2026', 'Digital (Development)', 'web_developer', 'WFO', ARRAY['Pune'], 'FULL_TIME', NULL, NULL, NULL, 400000, 400000, NULL, 'NONE', NULL, NULL, NULL, '2026 Batch', ARRAY['Develop web/software applications with strong coding and problem solving'], ARRAY['Coding Skills', 'Aptitude', 'Communication'], ARRAY['Web Development', 'Cloud/IoT'], NOW()),
  ('role_xbyte_py', 'drv_xbyte_2026', 'Junior Developer - Python', 'data_analyst', 'WFO', ARRAY['Ahmedabad'], 'INTERNSHIP_PLUS_FTE', 1, 6000, NULL, 190000, 300000, NULL, 'BOTH', 18, 60000, '1.5-year service agreement; original 10th/12th marksheet or Rs. 60,000 cheque / 2x monthly salary', 'January 2026', ARRAY['Build scalable Python data scraping solutions', 'Integrate MySQL/MSSQL and implement OOP/multi-processing'], ARRAY['Python', 'MySQL', 'MSSQL', 'DSA', 'OOP'], ARRAY['Requests', 'BeautifulSoup', 'Scrapy', 'Selenium', 'Pandas'], NOW()),
  ('role_xbyte_apc', 'drv_xbyte_2026', 'Associate Project Coordinator', 'pm_coordinator', 'WFO', ARRAY['Ahmedabad'], 'INTERNSHIP_PLUS_FTE', 3, 6000, NULL, 240000, 360000, NULL, 'BOTH', 18, 60000, '1.5-year service agreement; original 10th/12th marksheet or Rs. 60,000 cheque / 2x monthly salary', 'January 2026', ARRAY['Coordinate stakeholders and dev teams, track scope, schedules, and documentation'], ARRAY['Project Coordination', 'Documentation', 'Communication'], ARRAY['Agile Tracking', 'Client Communication'], NOW()),
  ('role_josh_sde', 'drv_josh_2027', 'Software Developer (Internship + Full-Time)', 'sde', 'WFO', ARRAY['Gurugram'], 'INTERNSHIP_PLUS_FTE', 6, 27500, NULL, 1100000, 1388000, '{"performanceBonus":88000,"year1Bonus":80000,"year2Bonus":120000,"total":1388000}'::jsonb, 'MONETARY_CHEQUE', 12, 100000, 'INR 1,00,000 security cheque; liable if leaving before 6 months FTE or during internship', 'Dec 2026 / Jan 2027', ARRAY['Design algorithms, implement modules, deploy to staging/prod, and track WBS'], ARRAY['DSA', 'Problem Solving', 'Communication'], ARRAY['Java', 'Ruby/Rails', 'Django', 'PostgreSQL', 'MySQL', 'CouchDB'], NOW()),
  ('role_josh_fe', 'drv_josh_2027', 'Front End Developer (Internship + Full-Time)', 'web_developer', 'WFO', ARRAY['Gurugram'], 'INTERNSHIP_PLUS_FTE', 6, 27500, NULL, 935000, 1184800, '{"performanceBonus":74800,"year1Bonus":70000,"year2Bonus":105000,"total":1184800}'::jsonb, 'MONETARY_CHEQUE', 12, 100000, 'INR 1,00,000 security cheque; liable if leaving before 6 months FTE or during internship', 'Dec 2026 / Jan 2027', ARRAY['Build reusable frontend components, unit tests, and WBS estimates'], ARRAY['HTML5', 'CSS', 'JavaScript', 'Problem Solving'], ARRAY['ReactJS', 'AngularJS', 'SASS/LESS', 'Bootstrap', 'React Native'], NOW()),
  ('role_josh_qa', 'drv_josh_2027', 'Software Quality Analyst (Internship + Full-Time)', 'qa_testing', 'WFO', ARRAY['Gurugram'], 'INTERNSHIP_PLUS_FTE', 6, 22500, NULL, 450000, 561000, '{"performanceBonus":36000,"year1Bonus":30000,"year2Bonus":45000,"total":561000}'::jsonb, 'MONETARY_CHEQUE', 12, 100000, 'INR 1,00,000 security cheque; liable if leaving before 6 months FTE or during internship', 'Dec 2026 / Jan 2027', ARRAY['Write manual test plans/cases across web and mobile, track defects to closure'], ARRAY['HTML', 'CSS', 'SQL', 'APIs', 'Programming Basics'], ARRAY['AWS', 'Git', 'Heroku'], NOW()),
  ('role_pwc_spec', 'drv_pwc_2025', 'Specialist - Risk & Cyber Security', 'cybersecurity', 'WFO', ARRAY['India'], 'FULL_TIME', NULL, NULL, NULL, 450000, 450000, NULL, 'NONE', NULL, NULL, NULL, '2025 Batch', ARRAY['Assist in cybersecurity strategy, governance, risk/compliance assessments, and audit reporting'], ARRAY['Information Security', 'Report Writing', 'Communication'], ARRAY['Cyber Security Standards', 'Cloud Security', 'IAM', 'MS Office'], NOW()),
  ('role_techrays_pa', 'drv_techrays_2027', 'Programmer Analyst (Internship + Full-Time)', 'web_developer', 'INTERNSHIP_PLUS_FTE', 6, 0, 22220, 400000, 450000, '{"internship":"Jan-Jun 2027 WFH (No stipend)","probation":"Jul-Dec 2027 On-site (INR 22,220/mo)","fte":"Jan 2028 On-site (4.00-4.50 LPA)"}'::jsonb, 'NONE', NULL, NULL, NULL, 'Jan 2027 Intern / Jan 2028 FTE', ARRAY['Design, build, test, and maintain software systems and technical specs'], ARRAY['Programming', 'Problem Solving', 'Communication'], ARRAY['React', 'Next.js', 'Node.js', 'Laravel', 'Vue'], NOW()),
  ('role_nvidia_ncg', 'drv_nvidia_2026', 'College Graduate (N.EX.T - Hardware Engineering)', 'cloud_devops', 'WFO', ARRAY['Bengaluru'], 'FULL_TIME', NULL, NULL, NULL, 780000, 780000, NULL, 'NONE', NULL, NULL, NULL, '2026 Batch', ARRAY['Hardware engineering and problem solving in accelerated computing / AI infrastructure'], ARRAY['Problem Solving', 'Analytical Skills', 'Hardware Fundamentals'], ARRAY['Computer Architecture', 'Digital Logic', 'C/C++'], NOW()),
  ('role_dronahq_fsd', 'drv_dronahq_2026', 'Full Stack Developer (FSD)', 'web_developer', 'INTERNSHIP_PLUS_FTE', 6, 10000, NULL, 400000, 500000, NULL, 'NONE', NULL, NULL, NULL, 'Aug 2025', ARRAY['Build full-stack web apps with HTML/CSS/JS, Node.js, MongoDB/MySQL, AWS/Azure, and Git'], ARRAY['HTML', 'CSS', 'JavaScript', 'OOP', 'Node.js', 'MongoDB/MySQL', 'Git'], ARRAY['AWS', 'Azure', 'LLM/ChatGPT Integration'], NOW()),
  ('role_dronahq_ai', 'drv_dronahq_2026', 'AI Engineer', 'ml_engineer', 'INTERNSHIP_PLUS_FTE', 6, 10000, NULL, 400000, 500000, NULL, 'NONE', NULL, NULL, NULL, 'Aug 2025', ARRAY['Design, preprocess, train, optimize, and deploy ML/DL/NLP models'], ARRAY['Python', 'R or JavaScript', 'ML/DL/NLP', 'Scikit-learn/TensorFlow/PyTorch'], ARRAY['AWS/GCP/Azure', 'Hadoop/Spark'], NOW())
ON CONFLICT ("id") DO NOTHING;
