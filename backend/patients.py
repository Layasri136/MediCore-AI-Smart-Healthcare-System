
import re
from backend.database import get_connection, fetch_all


def validate_patient_name(name):
    return bool(re.fullmatch(r"[A-Za-z ]{2,60}", name.strip()))


def validate_phone(phone):
    return bool(
        re.fullmatch(r"(?:\+91[- ]?)?[6-9]\d{9}", phone.strip())
    )


def get_patients():
    return fetch_all("""
        SELECT patient_id, name, age, gender,
               phone, blood_group, address
        FROM patients
        ORDER BY patient_id DESC
    """)


def register_patient(data):

    name = data.get("name", "").strip()
    age_text = data.get("age", "").strip()
    gender = data.get("gender", "").strip()
    phone = data.get("phone", "").strip()
    blood_group = data.get("blood_group", "").strip()
    address = data.get("address", "").strip()

    if not all([name, age_text, gender, phone, address]):
        return False, "Please fill in all required fields."

    if not validate_patient_name(name):
        return False, "Enter a valid patient name."

    if not validate_phone(phone):
        return False, "Enter a valid 10-digit Indian phone number."

    try:
        age = int(age_text)
        if not 1 <= age <= 120:
            return False, "Age must be between 1 and 120."
    except ValueError:
        return False, "Age must be a valid number."

    try:
        with get_connection() as conn:

            existing = conn.execute(
                "SELECT patient_id FROM patients WHERE phone = ?",
                (phone,)
            ).fetchone()

            if existing:
                return False, "This phone number is already registered."

            rows = conn.execute("""
                SELECT patient_id FROM patients
                WHERE patient_id LIKE 'P%'
            """).fetchall()

            numbers = [
                int(row["patient_id"][1:])
                for row in rows
                if row["patient_id"][1:].isdigit()
            ]

            next_number = max(numbers, default=0) + 1
            patient_id = f"P{next_number:04d}"

            conn.execute("""
                INSERT INTO patients (
                    patient_id, name, age, gender,
                    phone, blood_group, address
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                patient_id, name, age, gender,
                phone, blood_group, address
            ))

        return True, f"Patient registered successfully. ID: {patient_id}"

    except Exception as error:
        return False, f"Unable to register patient: {error}"
    
def search_patients(search_text=""):

    if not search_text:
        return get_patients()

    return fetch_all("""
        SELECT patient_id, name, age, gender,
               phone, blood_group, address
        FROM patients
        WHERE patient_id LIKE ?
           OR name LIKE ?
           OR phone LIKE ?
        ORDER BY patient_id DESC
    """, (
        f"%{search_text}%",
        f"%{search_text}%",
        f"%{search_text}%"
    ))


def update_patient(patient_id, data):

    name = data.get("name", "").strip()
    age = data.get("age", "").strip()
    gender = data.get("gender", "").strip()
    phone = data.get("phone", "").strip()
    blood_group = data.get("blood_group", "").strip()
    address = data.get("address", "").strip()

    if not all([name, age, gender, phone, address]):
        return False, "Please fill in all required fields."

    if not validate_patient_name(name):
        return False, "Enter a valid patient name."

    if not validate_phone(phone):
        return False, "Enter a valid 10-digit phone number."

    try:
        age = int(age)
        if age < 1 or age > 120:
            return False, "Age must be between 1 and 120."
    except ValueError:
        return False, "Enter a valid age."

    try:
        with get_connection() as conn:

            duplicate = conn.execute("""
                SELECT patient_id FROM patients
                WHERE phone = ? AND patient_id != ?
            """, (phone, patient_id)).fetchone()

            if duplicate:
                return False, "Phone number already belongs to another patient."

            conn.execute("""
                UPDATE patients
                SET name=?, age=?, gender=?, phone=?,
                    blood_group=?, address=?
                WHERE patient_id=?
            """, (
                name, age, gender, phone,
                blood_group, address, patient_id
            ))

        return True, "Patient updated successfully."

    except Exception as error:
        return False, f"Unable to update patient: {error}"
def delete_patient(patient_id):
    try:
        with get_connection() as conn:

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id=?",
                (patient_id,)
            ).fetchone()

            if not patient:
                return False, "Patient not found."

            tables = [
                "patient_queue",
                "patient_visits",
                "treatments",
                "medical_records",
                "appointments"
            ]

            for table in tables:
                conn.execute(
                    f"DELETE FROM {table} WHERE patient_id=?",
                    (patient_id,)
                )

            conn.execute(
                "DELETE FROM patients WHERE patient_id=?",
                (patient_id,)
            )

        return True, "Patient deleted successfully."

    except Exception as error:
        return False, f"Unable to delete patient: {error}"



