"""
Verified official Indian scholarship catalog seed data.

ZERO-FABRICATION POLICY:
- Every scheme listed here is a real Indian government or statutory scholarship scheme
  with real official portal and source URLs.
- Current academic cycle deadlines and cycle-specific benefit revisions that require
  live portal confirmation are explicitly marked "Verification required" instead of
  inventing dates or figures.
"""

from __future__ import annotations

from typing import Any


INDIAN_STATES_AND_UTS: list[str] = [
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chhattisgarh",
    "Delhi",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jammu and Kashmir",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Ladakh",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Puducherry",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal",
    "Andaman and Nicobar Islands",
    "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Lakshadweep",
]

NORTH_EAST_STATES: list[str] = [
    "Arunachal Pradesh",
    "Assam",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Sikkim",
    "Tripura",
]

EDUCATION_LEVELS: list[str] = [
    "School (Class 1-8)",
    "School (Class 9-10)",
    "School (Class 11-12)",
    "Technical Diploma / ITI",
    "Undergraduate (UG)",
    "Postgraduate (PG)",
    "Doctoral / Research",
]

INCOME_RANGE_OPTIONS: list[tuple[str, int]] = [
    ("Up to ₹1,00,000", 100_000),
    ("₹1,00,001 – ₹2,50,000", 250_000),
    ("₹2,50,001 – ₹4,50,000", 450_000),
    ("₹4,50,001 – ₹6,00,000", 600_000),
    ("₹6,00,001 – ₹8,00,000", 800_000),
    ("Above ₹8,00,000", 1_200_000),
]


VERIFIED_SCHOLARSHIPS: list[dict[str, Any]] = [
    {
        "id": "NSP-CSS-001",
        "name": "Central Sector Scheme of Scholarship for College and University Students (PM-USP)",
        "provider": "Department of Higher Education, Ministry of Education",
        "scholarship_type": "Central",
        "state_scope": "All India",
        "education_levels": ["Undergraduate (UG)", "Postgraduate (PG)"],
        "courses": ["All Regular Degree Courses", "Engineering", "Medical", "Science", "Commerce", "Arts"],
        "description": (
            "A central merit-cum-means scholarship administered on the National Scholarship Portal (NSP) "
            "to support meritorious students from low-income families pursuing regular college and university "
            "degree courses."
        ),
        "eligibility_summary": (
            "Above 80th percentile in Class 12 board exam (approximated at >=80% for initial screening; "
            "verify exact board percentile cutoff), pursuing regular UG/PG degree, and family income "
            "within the official ceiling (₹4.5 lakh/year per MoE guidelines — verify current notification)."
        ),
        "benefits": "Verification required — refer to official MoE PM-USP / NSP guidelines for current UG and PG annual rates.",
        "required_documents": [
            "Class 12 Mark Sheet",
            "Income Certificate",
            "Bonafide Student Certificate / Institution Verification",
            "Passport-size Photograph",
        ],
        "application_process": (
            "1. Complete One Time Registration (OTR) on scholarships.gov.in.\n"
            "2. Select PM-USP Central Sector Scheme and fill academic & family income details.\n"
            "3. Upload required documents as instructed on NSP and submit for institute verification."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in for active academic cycle",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.education.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official Ministry / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["Undergraduate (UG)", "Postgraduate (PG)"],
            "allowed_courses": [],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": 80.0,
            "max_annual_income_inr": 450_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["education_level", "academic_percentage", "annual_family_income_inr"],
            "notes": "Official cutoff uses Class 12 80th percentile by respective board; verify exact board cutoff on NSP.",
        },
    },
    {
        "id": "AICTE-PRAGATI-002",
        "name": "AICTE Pragati Scholarship Scheme for Girl Students",
        "provider": "All India Council for Technical Education (AICTE)",
        "scholarship_type": "AICTE",
        "state_scope": "All India",
        "education_levels": ["Technical Diploma / ITI", "Undergraduate (UG)"],
        "courses": ["Engineering & Technology", "Technical Diploma", "B.Tech / B.E.", "Pharmacy", "Architecture"],
        "description": (
            "Scheme implemented by AICTE to empower girl students pursuing technical education in "
            "AICTE-approved diploma or undergraduate degree institutions."
        ),
        "eligibility_summary": (
            "Girl students admitted to AICTE-approved technical degree or diploma courses (first year or "
            "lateral entry second year), with family income up to ₹8,00,000 per annum."
        ),
        "benefits": "Verification required — check official AICTE Pragati guidelines on aicte-india.org / NSP.",
        "required_documents": [
            "Class 10 Mark Sheet",
            "Class 12 Mark Sheet",
            "Income Certificate",
            "Fee Receipt / Admission Proof",
            "Bonafide Student Certificate / Institution Verification",
        ],
        "application_process": (
            "1. Register with OTR on scholarships.gov.in.\n"
            "2. Choose AICTE - Pragati Scholarship for Girl Students.\n"
            "3. Upload admission letter, income certificate, and academic mark sheets for institute verification."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in for active cycle",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.aicte-india.org/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official AICTE / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["Technical Diploma / ITI", "Undergraduate (UG)"],
            "allowed_courses": ["Engineering", "Technology", "B.Tech", "B.E.", "Diploma", "Pharmacy", "Architecture", "Technical"],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": ["Female"],
            "min_percentage": None,
            "max_annual_income_inr": 800_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["gender", "education_level", "course_or_degree", "annual_family_income_inr"],
            "notes": "Requires admission in an AICTE-approved institution; up to two girl children per family.",
        },
    },
    {
        "id": "AICTE-SAKSHAM-003",
        "name": "AICTE Saksham Scholarship Scheme for Specially-Abled Students",
        "provider": "All India Council for Technical Education (AICTE)",
        "scholarship_type": "AICTE",
        "state_scope": "All India",
        "education_levels": ["Technical Diploma / ITI", "Undergraduate (UG)"],
        "courses": ["Engineering & Technology", "Technical Diploma", "B.Tech / B.E.", "Pharmacy", "Architecture"],
        "description": (
            "Encourages and supports specially-abled students (minimum 40% benchmark disability) "
            "pursuing technical diploma or degree programmes in AICTE-approved institutions."
        ),
        "eligibility_summary": (
            "Students with >=40% disability admitted to AICTE-approved technical degree/diploma courses, "
            "with annual family income up to ₹8,00,000."
        ),
        "benefits": "Verification required — check official AICTE Saksham guidelines on aicte-india.org / NSP.",
        "required_documents": [
            "Disability Certificate (UDID / Medical Board)",
            "Income Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
            "Bonafide Student Certificate / Institution Verification",
        ],
        "application_process": (
            "1. Complete OTR on scholarships.gov.in.\n"
            "2. Select AICTE - Saksham Scholarship Scheme.\n"
            "3. Upload UDID/disability certificate, income certificate, and admission proof."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in for active cycle",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.aicte-india.org/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official AICTE / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["Technical Diploma / ITI", "Undergraduate (UG)"],
            "allowed_courses": ["Engineering", "Technology", "B.Tech", "B.E.", "Diploma", "Pharmacy", "Architecture", "Technical"],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 800_000,
            "requires_disability": True,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": [
                "disability_status",
                "education_level",
                "course_or_degree",
                "annual_family_income_inr",
            ],
            "notes": "Requires >=40% benchmark disability certificate and AICTE-approved course.",
        },
    },
    {
        "id": "UGC-ISHAN-004",
        "name": "Ishan Uday Special Scholarship Scheme for North Eastern Region",
        "provider": "University Grants Commission (UGC)",
        "scholarship_type": "UGC",
        "state_scope": "North Eastern Region (NER)",
        "education_levels": ["Undergraduate (UG)"],
        "courses": ["General Degree", "Technical & Professional Courses", "Medical", "Paramedical"],
        "description": (
            "UGC scheme aimed at promoting higher education and increasing the Gross Enrolment Ratio (GER) "
            "among students domiciled in the North Eastern Region of India."
        ),
        "eligibility_summary": (
            "Domicile of a North Eastern state (Arunachal Pradesh, Assam, Manipur, Meghalaya, Mizoram, "
            "Nagaland, Sikkim, Tripura), passed Class 12, pursuing first-year UG degree, income <= ₹4,50,000."
        ),
        "benefits": "Verification required — check official UGC Ishan Uday guidelines on ugc.gov.in / NSP.",
        "required_documents": [
            "Domicile / Residence Certificate",
            "Class 12 Mark Sheet",
            "Income Certificate",
            "Bonafide Student Certificate / Institution Verification",
        ],
        "application_process": (
            "1. Register on scholarships.gov.in with OTR.\n"
            "2. Select UGC - Ishan Uday Special Scholarship Scheme.\n"
            "3. Submit domicile certificate of NER state, income proof, and UG admission verification."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in and ugc.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.ugc.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official UGC / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["Undergraduate (UG)"],
            "allowed_courses": [],
            "allowed_states": NORTH_EAST_STATES,
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 450_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["domicile_state", "education_level", "annual_family_income_inr"],
            "notes": "Open only to students domiciled in North Eastern Region states pursuing recognized UG courses.",
        },
    },
    {
        "id": "UGC-SGC-005",
        "name": "PG Indira Gandhi Scholarship for Single Girl Child",
        "provider": "University Grants Commission (UGC)",
        "scholarship_type": "UGC",
        "state_scope": "All India",
        "education_levels": ["Postgraduate (PG)"],
        "courses": ["Non-Professional Regular Postgraduate Courses (MA, MSc, MCom, etc.)"],
        "description": (
            "Supports postgraduate education of single girl children in non-professional courses at "
            "recognized Indian universities and colleges."
        ),
        "eligibility_summary": (
            "Girl student who is the only child (or twin daughter) in the family, admitted to full-time "
            "first-year non-professional PG degree, age up to 30 years at admission."
        ),
        "benefits": "Verification required — check official UGC PG Single Girl Child notification on ugc.gov.in.",
        "required_documents": [
            "Single Girl Child Affidavit",
            "Previous Qualifying Exam Mark Sheet",
            "Bonafide Student Certificate / Institution Verification",
            "Class 10 Mark Sheet",
        ],
        "application_process": (
            "1. Register on scholarships.gov.in.\n"
            "2. Select UGC - PG Indira Gandhi Scholarship for Single Girl Child.\n"
            "3. Upload the prescribed single girl child affidavit and PG admission proof."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in and ugc.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.ugc.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official UGC / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["Postgraduate (PG)"],
            "allowed_courses": [],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": ["Female"],
            "min_percentage": None,
            "max_annual_income_inr": None,
            "requires_disability": False,
            "requires_single_girl_child": True,
            "required_minority": [],
            "min_age": None,
            "max_age": 30,
            "required_profile_fields": ["gender", "education_level", "is_single_girl_child", "age"],
            "notes": "Applicable to full-time regular non-professional PG courses; distance mode not eligible.",
        },
    },
    {
        "id": "MOE-NMMSS-006",
        "name": "National Means-cum-Merit Scholarship Scheme (NMMSS)",
        "provider": "Department of School Education & Literacy, Ministry of Education",
        "scholarship_type": "Central",
        "state_scope": "All India",
        "education_levels": ["School (Class 9-10)", "School (Class 11-12)"],
        "courses": ["Secondary & Senior Secondary School (Class 9 to 12)"],
        "description": (
            "Central scheme to award scholarships to meritorious students from economically weaker sections "
            "to arrest their dropout at Class 8 and encourage continuation through Class 12."
        ),
        "eligibility_summary": (
            "Students studying in Classes 9-12 in Government / Government-aided / local body schools, "
            "with >=55% marks in Class 7/8 (50% relaxation for SC/ST), parental income <= ₹3,50,000, "
            "and qualifying the state NMMSS selection test."
        ),
        "benefits": "Verification required — check official MoE NMMSS / NSP guidelines.",
        "required_documents": [
            "Class 8 Mark Sheet / NMMSS Admit Card",
            "Income Certificate",
            "Caste / Category Certificate",
            "Bonafide Student Certificate / Institution Verification",
        ],
        "application_process": (
            "1. Appear for and qualify the State/UT NMMSS examination in Class 8.\n"
            "2. Apply/renew on scholarships.gov.in with school verification."
        ),
        "application_deadline": "Verification required — check State SCERT & scholarships.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.education.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official Ministry / NSP Reference",
        "criteria": {
            "allowed_education_levels": ["School (Class 9-10)", "School (Class 11-12)"],
            "allowed_courses": [],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": 55.0,
            "max_annual_income_inr": 350_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["education_level", "academic_percentage", "annual_family_income_inr"],
            "notes": "Requires studying in Government/Government-aided/local body school and clearing NMMSS exam.",
        },
    },
    {
        "id": "MSJE-PMSC-007",
        "name": "Post-Matric Scholarship for SC Students (Centrally Sponsored)",
        "provider": "Ministry of Social Justice and Empowerment",
        "scholarship_type": "Central / State-Implemented",
        "state_scope": "All India",
        "education_levels": [
            "School (Class 11-12)",
            "Technical Diploma / ITI",
            "Undergraduate (UG)",
            "Postgraduate (PG)",
            "Doctoral / Research",
        ],
        "courses": ["All Recognized Post-Matric Courses"],
        "description": (
            "Provides financial assistance to Scheduled Caste students studying at post-matriculation or "
            "post-secondary stages to enable them to complete their education."
        ),
        "eligibility_summary": (
            "Belongs to Scheduled Caste (SC) category, pursuing recognized post-matric course, and "
            "annual family income up to ₹2,50,000 (verify state portal implementation details)."
        ),
        "benefits": "Verification required — check Ministry of Social Justice & State scholarship portal guidelines.",
        "required_documents": [
            "Caste / Category Certificate",
            "Income Certificate",
            "Domicile / Residence Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
        ],
        "application_process": (
            "1. Apply via your respective State Scholarship Portal or scholarships.gov.in as applicable.\n"
            "2. Submit SC caste certificate, income certificate, and fee receipt for verification."
        ),
        "application_deadline": "Verification required — check respective State portal / scholarships.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://socialjustice.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official Ministry Reference",
        "criteria": {
            "allowed_education_levels": [
                "School (Class 11-12)",
                "Technical Diploma / ITI",
                "Undergraduate (UG)",
                "Postgraduate (PG)",
                "Doctoral / Research",
            ],
            "allowed_courses": [],
            "allowed_states": [],
            "allowed_categories": ["SC"],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 250_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["category", "education_level", "annual_family_income_inr"],
            "notes": "Implemented across States/UTs with central assistance.",
        },
    },
    {
        "id": "MOTA-PMST-008",
        "name": "Post-Matric Scholarship for ST Students",
        "provider": "Ministry of Tribal Affairs",
        "scholarship_type": "Central / State-Implemented",
        "state_scope": "All India",
        "education_levels": [
            "School (Class 11-12)",
            "Technical Diploma / ITI",
            "Undergraduate (UG)",
            "Postgraduate (PG)",
            "Doctoral / Research",
        ],
        "courses": ["All Recognized Post-Matric Courses"],
        "description": (
            "Financial assistance scheme for Scheduled Tribe students pursuing post-matriculation studies "
            "in recognized institutions across India."
        ),
        "eligibility_summary": (
            "Belongs to Scheduled Tribe (ST) category, pursuing recognized post-matric course, and "
            "annual family income up to ₹2,50,000."
        ),
        "benefits": "Verification required — check Ministry of Tribal Affairs / State portal guidelines.",
        "required_documents": [
            "Caste / Category Certificate",
            "Income Certificate",
            "Domicile / Residence Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
        ],
        "application_process": (
            "1. Apply on your State Tribal Welfare / State Scholarship portal or NSP.\n"
            "2. Upload ST certificate, income certificate, and academic verification documents."
        ),
        "application_deadline": "Verification required — check State portal / scholarships.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://tribal.nic.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official Ministry Reference",
        "criteria": {
            "allowed_education_levels": [
                "School (Class 11-12)",
                "Technical Diploma / ITI",
                "Undergraduate (UG)",
                "Postgraduate (PG)",
                "Doctoral / Research",
            ],
            "allowed_courses": [],
            "allowed_states": [],
            "allowed_categories": ["ST"],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 250_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["category", "education_level", "annual_family_income_inr"],
            "notes": "Verify current state application portal (State DBT vs NSP) for your domicile state.",
        },
    },
    {
        "id": "MOMA-MCM-009",
        "name": "Merit-cum-Means Scholarship for Professional and Technical Courses (Minorities)",
        "provider": "Ministry of Minority Affairs",
        "scholarship_type": "Minority",
        "state_scope": "All India",
        "education_levels": ["Undergraduate (UG)", "Postgraduate (PG)"],
        "courses": ["Engineering", "Medical", "Management", "Law", "Technical & Professional Courses"],
        "description": (
            "Central scheme for students belonging to notified minority communities pursuing technical "
            "or professional undergraduate/postgraduate courses."
        ),
        "eligibility_summary": (
            "Notified minority community student, >=50% marks in previous final examination, pursuing "
            "recognized professional/technical UG or PG course, family income <= ₹2,50,000."
        ),
        "benefits": "Verification required — check minorityaffairs.gov.in and scholarships.gov.in.",
        "required_documents": [
            "Minority Community Certificate / Self-Declaration",
            "Income Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
            "Domicile / Residence Certificate",
        ],
        "application_process": (
            "1. Register on scholarships.gov.in.\n"
            "2. Check scheme availability for the active cycle under Ministry of Minority Affairs.\n"
            "3. Upload minority declaration, income certificate, and fee details."
        ),
        "application_deadline": "Verification required — check scholarships.gov.in for current cycle status",
        "application_status": "Verification required",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.minorityaffairs.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official Ministry Reference",
        "criteria": {
            "allowed_education_levels": ["Undergraduate (UG)", "Postgraduate (PG)"],
            "allowed_courses": ["Engineering", "Medical", "Management", "Law", "Technical", "Professional", "B.Tech", "MCA", "MBA", "MBBS"],
            "allowed_states": [],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": 50.0,
            "max_annual_income_inr": 250_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": ["Muslim", "Christian", "Sikh", "Buddhist", "Jain", "Parsi"],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": [
                "minority_community",
                "education_level",
                "course_or_degree",
                "academic_percentage",
                "annual_family_income_inr",
            ],
            "notes": "Verify active scheme status for the current cycle on scholarships.gov.in.",
        },
    },
    {
        "id": "WB-SVMCM-010",
        "name": "Swami Vivekananda Merit-cum-Means Scholarship (SVMCM)",
        "provider": "Higher Education Department, Government of West Bengal",
        "scholarship_type": "State",
        "state_scope": "West Bengal",
        "education_levels": ["School (Class 11-12)", "Technical Diploma / ITI", "Undergraduate (UG)", "Postgraduate (PG)"],
        "courses": ["Higher Secondary", "Diploma", "General UG/PG", "Engineering", "Medical"],
        "description": (
            "State scholarship of West Bengal supporting meritorious and economically disadvantaged students "
            "pursuing higher secondary, diploma, undergraduate, and postgraduate studies in West Bengal."
        ),
        "eligibility_summary": (
            "Domicile of West Bengal, studying in a recognized West Bengal institution, >=60% marks in "
            "last qualifying exam (53% for certain PG arts/commerce — verify portal rules), family income <= ₹2,50,000."
        ),
        "benefits": "Verification required — check official West Bengal SVMCM portal (svmcm.wbhed.gov.in).",
        "required_documents": [
            "Domicile / Residence Certificate",
            "Income Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
            "Bonafide Student Certificate / Institution Verification",
        ],
        "application_process": (
            "1. Visit svmcm.wbhed.gov.in.\n"
            "2. Register under the appropriate directorate (DHE / DTE / School).\n"
            "3. Upload mark sheet, income certificate, and admission receipt."
        ),
        "application_deadline": "Verification required — check svmcm.wbhed.gov.in",
        "application_status": "Verification required",
        "official_url": "https://svmcm.wbhed.gov.in/",
        "source_url": "https://svmcm.wbhed.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official State Portal Reference",
        "criteria": {
            "allowed_education_levels": [
                "School (Class 11-12)",
                "Technical Diploma / ITI",
                "Undergraduate (UG)",
                "Postgraduate (PG)",
            ],
            "allowed_courses": [],
            "allowed_states": ["West Bengal"],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": 60.0,
            "max_annual_income_inr": 250_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": [
                "domicile_state",
                "education_level",
                "academic_percentage",
                "annual_family_income_inr",
            ],
            "notes": "Verify specific minimum percentage cutoff by stream on svmcm.wbhed.gov.in.",
        },
    },
    {
        "id": "MH-MAHADBT-011",
        "name": "Maharashtra Post-Matric Scholarship (MahaDBT - Rajarshi Shahu / Social Justice & OBC Schemes)",
        "provider": "Government of Maharashtra (MahaDBT)",
        "scholarship_type": "State",
        "state_scope": "Maharashtra",
        "education_levels": ["School (Class 11-12)", "Technical Diploma / ITI", "Undergraduate (UG)", "Postgraduate (PG)"],
        "courses": ["All Recognized Post-Matric / Professional / Non-Professional Courses"],
        "description": (
            "Unified state scholarship portal (MahaDBT) covering post-matric tuition fee and maintenance "
            "schemes for eligible Maharashtra-domiciled students."
        ),
        "eligibility_summary": (
            "Domicile of Maharashtra, enrolled in recognized post-matric course, belonging to eligible "
            "category (SC/ST/OBC/VJNT/SBC/SEBC/EWS depending on sub-scheme) and meeting income limits."
        ),
        "benefits": "Verification required — check specific scheme rules on mahadbt.maharashtra.gov.in.",
        "required_documents": [
            "Domicile / Residence Certificate",
            "Income Certificate",
            "Caste / Category Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
        ],
        "application_process": (
            "1. Create student profile on mahadbt.maharashtra.gov.in.\n"
            "2. Check eligible department schemes based on category and course.\n"
            "3. Submit online application with required certificates."
        ),
        "application_deadline": "Verification required — check mahadbt.maharashtra.gov.in",
        "application_status": "Verification required",
        "official_url": "https://mahadbt.maharashtra.gov.in/",
        "source_url": "https://mahadbt.maharashtra.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official State Portal Reference",
        "criteria": {
            "allowed_education_levels": [
                "School (Class 11-12)",
                "Technical Diploma / ITI",
                "Undergraduate (UG)",
                "Postgraduate (PG)",
            ],
            "allowed_courses": [],
            "allowed_states": ["Maharashtra"],
            "allowed_categories": ["SC", "ST", "OBC", "EWS"],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 800_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": [
                "domicile_state",
                "category",
                "education_level",
                "annual_family_income_inr",
            ],
            "notes": "Income ceiling varies by sub-scheme (e.g., ₹2.5L for SC/ST/OBC full, ₹8L for EBC/SEBC); verify exact sub-scheme on MahaDBT.",
        },
    },
    {
        "id": "UP-PMS-012",
        "name": "Uttar Pradesh Post-Matric & Dashmottar Scholarship Scheme",
        "provider": "Social Welfare / Backward Classes / Minority Dept., Govt. of Uttar Pradesh",
        "scholarship_type": "State",
        "state_scope": "Uttar Pradesh",
        "education_levels": ["School (Class 11-12)", "Technical Diploma / ITI", "Undergraduate (UG)", "Postgraduate (PG)"],
        "courses": ["Class 11-12", "Diploma", "Undergraduate", "Postgraduate"],
        "description": (
            "State scholarship and fee reimbursement scheme for students domiciled in Uttar Pradesh "
            "studying in Class 11-12 and higher education institutions."
        ),
        "eligibility_summary": (
            "Domicile of Uttar Pradesh, studying in Class 11-12 or higher courses, family income up to "
            "₹2,00,000 (General/OBC/Minority) or ₹2,50,000 (SC/ST) — verify current UP portal circular."
        ),
        "benefits": "Verification required — check scholarship.up.gov.in for official rate tables.",
        "required_documents": [
            "Domicile / Residence Certificate",
            "Income Certificate",
            "Caste / Category Certificate",
            "Previous Qualifying Exam Mark Sheet",
            "Fee Receipt / Admission Proof",
        ],
        "application_process": (
            "1. Register on scholarship.up.gov.in.\n"
            "2. Fill fresh or renewal application and upload verified certificates.\n"
            "3. Submit printout with enclosures to your institution for forwarding."
        ),
        "application_deadline": "Verification required — check scholarship.up.gov.in",
        "application_status": "Verification required",
        "official_url": "https://scholarship.up.gov.in/",
        "source_url": "https://scholarship.up.gov.in/",
        "last_verified_date": "2026-12-22",
        "data_origin": "Official State Portal Reference",
        "criteria": {
            "allowed_education_levels": [
                "School (Class 11-12)",
                "Technical Diploma / ITI",
                "Undergraduate (UG)",
                "Postgraduate (PG)",
            ],
            "allowed_courses": [],
            "allowed_states": ["Uttar Pradesh"],
            "allowed_categories": [],
            "allowed_genders": [],
            "min_percentage": None,
            "max_annual_income_inr": 250_000,
            "requires_disability": False,
            "requires_single_girl_child": False,
            "required_minority": [],
            "min_age": None,
            "max_age": None,
            "required_profile_fields": ["domicile_state", "education_level", "annual_family_income_inr"],
            "notes": "Verify category-wise income limit (₹2.0L vs ₹2.5L) on scholarship.up.gov.in.",
        },
    },
]
