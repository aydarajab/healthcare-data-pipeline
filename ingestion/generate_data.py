"""
generate_data.py
Generates synthetic healthcare data: patients, encounters, diagnoses.
All data is completely fictional and for demonstration only.
"""

import csv
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# ── Config ──────────────────────────────────────────────────────────────────
NUM_PATIENTS   = 500
NUM_ENCOUNTERS = 2000
OUTPUT_DIR     = Path(__file__).parent.parent / "data" / "raw"

FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer",
    "Michael", "Linda", "William", "Barbara", "David", "Susan",
    "Richard", "Jessica", "Joseph", "Sarah", "Thomas", "Karen",
    "Charles", "Lisa", "Christopher", "Nancy", "Daniel", "Betty",
]
LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
    "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez",
    "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore",
]
GENDERS       = ["M", "F", "Other", "Unknown"]
GENDER_W      = [0.48, 0.48, 0.02, 0.02]
BLOOD_TYPES   = ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]
STATES        = ["NY", "CA", "TX", "FL", "IL", "PA", "OH", "GA", "NC", "MI"]
ETHNICITIES   = ["White", "Black", "Hispanic", "Asian", "Other", "Unknown"]

ENCOUNTER_TYPES = ["inpatient", "outpatient", "emergency", "telehealth", "preventive"]
ENCOUNTER_W     = [0.15, 0.45, 0.15, 0.15, 0.10]

ICD10_CODES = {
    "E11.9":  ("Type 2 diabetes mellitus without complications",   "Endocrine"),
    "I10":    ("Essential (primary) hypertension",                 "Cardiovascular"),
    "J06.9":  ("Acute upper respiratory infection, unspecified",   "Respiratory"),
    "M79.3":  ("Panniculitis, unspecified",                        "Musculoskeletal"),
    "F41.1":  ("Generalized anxiety disorder",                     "Mental Health"),
    "K21.0":  ("Gastro-esophageal reflux disease with oesophagitis","Gastrointestinal"),
    "Z00.00": ("Encounter for general adult medical examination",   "Preventive"),
    "N39.0":  ("Urinary tract infection, site not specified",      "Genitourinary"),
    "I25.10": ("Atherosclerotic heart disease",                     "Cardiovascular"),
    "J45.909":("Unspecified asthma, uncomplicated",                "Respiratory"),
    "E78.5":  ("Hyperlipidemia, unspecified",                      "Endocrine"),
    "M54.5":  ("Low back pain",                                    "Musculoskeletal"),
    "F32.9":  ("Major depressive disorder, single episode",        "Mental Health"),
    "Z23":    ("Encounter for immunization",                       "Preventive"),
    "G43.909":("Migraine, unspecified",                            "Neurological"),
}

PROVIDERS = [
    ("Dr. Alice Nguyen",   "Family Medicine"),
    ("Dr. Brian Patel",    "Internal Medicine"),
    ("Dr. Carol Osei",     "Cardiology"),
    ("Dr. David Romero",   "Emergency Medicine"),
    ("Dr. Eva Chen",       "Psychiatry"),
    ("Dr. Frank Williams", "Pulmonology"),
    ("Dr. Grace Kim",      "Endocrinology"),
]


def random_date(start_year=1940, end_year=2005):
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))


def random_encounter_date():
    start = datetime(2020, 1, 1)
    end   = datetime(2024, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))


# ── Generate Patients ────────────────────────────────────────────────────────
def generate_patients():
    patients = []
    for _ in range(NUM_PATIENTS):
        dob       = random_date()
        age       = (datetime.now() - dob).days // 365
        gender    = random.choices(GENDERS, weights=GENDER_W)[0]
        ethnicity = random.choice(ETHNICITIES)
        patients.append({
            "patient_id":  str(uuid.uuid4()),
            "first_name":  random.choice(FIRST_NAMES),
            "last_name":   random.choice(LAST_NAMES),
            "date_of_birth": dob.strftime("%Y-%m-%d"),
            "age":         age,
            "gender":      gender,
            "ethnicity":   ethnicity,
            "blood_type":  random.choice(BLOOD_TYPES),
            "state":       random.choice(STATES),
            "zip_code":    f"{random.randint(10000, 99999)}",
            "insurance_type": random.choice(
                ["Private", "Medicare", "Medicaid", "Uninsured", "VA"]
            ),
            "created_at":  datetime.now().isoformat(),
        })
    return patients


# ── Generate Encounters ──────────────────────────────────────────────────────
def generate_encounters(patients):
    encounters = []
    patient_ids = [p["patient_id"] for p in patients]
    for _ in range(NUM_ENCOUNTERS):
        enc_date    = random_encounter_date()
        duration_m  = random.randint(10, 480)
        enc_type    = random.choices(ENCOUNTER_TYPES, weights=ENCOUNTER_W)[0]
        provider    = random.choice(PROVIDERS)
        base_cost   = {"inpatient": 8000, "outpatient": 350, "emergency": 2500,
                       "telehealth": 120, "preventive": 200}[enc_type]
        cost        = round(base_cost * random.uniform(0.7, 2.5), 2)
        encounters.append({
            "encounter_id":   str(uuid.uuid4()),
            "patient_id":     random.choice(patient_ids),
            "encounter_date": enc_date.strftime("%Y-%m-%d"),
            "encounter_type": enc_type,
            "provider_name":  provider[0],
            "specialty":      provider[1],
            "duration_minutes": duration_m,
            "facility_type":  random.choice(
                ["Hospital", "Clinic", "Urgent Care", "Telehealth Platform"]
            ),
            "admission_date": enc_date.strftime("%Y-%m-%d") if enc_type == "inpatient" else None,
            "discharge_date": (enc_date + timedelta(days=random.randint(1, 10))).strftime("%Y-%m-%d")
                              if enc_type == "inpatient" else None,
            "total_cost_usd": cost,
            "paid_amount_usd": round(cost * random.uniform(0.5, 1.0), 2),
            "created_at":     datetime.now().isoformat(),
        })
    return encounters


# ── Generate Diagnoses ───────────────────────────────────────────────────────
def generate_diagnoses(encounters):
    diagnoses  = []
    codes      = list(ICD10_CODES.keys())
    for enc in encounters:
        num_dx = random.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
        chosen = random.sample(codes, k=min(num_dx, len(codes)))
        for rank, code in enumerate(chosen, start=1):
            desc, category = ICD10_CODES[code]
            diagnoses.append({
                "diagnosis_id":     str(uuid.uuid4()),
                "encounter_id":     enc["encounter_id"],
                "patient_id":       enc["patient_id"],
                "icd10_code":       code,
                "description":      desc,
                "category":         category,
                "diagnosis_rank":   rank,
                "severity":         random.choice(["mild", "moderate", "severe"]),
                "chronic_flag":     random.choice([True, False]),
                "resolved_flag":    random.choice([True, False]),
                "diagnosed_date":   enc["encounter_date"],
                "created_at":       datetime.now().isoformat(),
            })
    return diagnoses


# ── Write CSVs ───────────────────────────────────────────────────────────────
def write_csv(records, filename):
    if not records:
        return
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)
    print(f"  ✅ Wrote {len(records):,} rows → {path}")


if __name__ == "__main__":
    print("🏥 Generating synthetic healthcare data...")
    patients   = generate_patients()
    encounters = generate_encounters(patients)
    diagnoses  = generate_diagnoses(encounters)

    write_csv(patients,   "patients.csv")
    write_csv(encounters, "encounters.csv")
    write_csv(diagnoses,  "diagnoses.csv")
    print("✅ Done.")
