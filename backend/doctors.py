
import re
from backend.database import get_connection, fetch_all


# ================================
# VALIDATION
# ================================

def validate_doctor_name(name):
    return bool(re.fullmatch(r"[A-Za-z ]{2,60}", name.strip()))


def validate_phone(phone):
    return bool(re.fullmatch(r"(?:\+91[- ]?)?[6-9]\d{9}", phone.strip()))


def validate_email(email):
    if not email:
        return True
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email))


# ================================
# GET ALL DOCTORS
# ================================

def get_doctors():
    return fetch_all("""
        SELECT doctor_id, name, specialization,
               phone, email, availability
        FROM doctors
        ORDER BY doctor_id DESC
    """)


# ================================
# SEARCH DOCTORS
# ================================

def search_doctors(search_text=""):

    search_text = search_text.strip()

    if not search_text:
        return get_doctors()

    pattern = f"%{search_text}%"

    return fetch_all("""
        SELECT doctor_id, name, specialization,
               phone, email, availability
        FROM doctors
        WHERE CAST(doctor_id AS TEXT) LIKE ?
           OR name LIKE ?
           OR specialization LIKE ?
           OR phone LIKE ?
        ORDER BY doctor_id DESC
    """, (pattern, pattern, pattern, pattern))


# ================================
# ADD DOCTOR
# ================================

def add_doctor(data):

    name = data.get("name", "").strip()
    specialization = data.get("specialization", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    availability = data.get("availability", "Available").strip()

    if not all([name, specialization, phone]):
        return False, "Please fill in all required fields."

    if not validate_doctor_name(name):
        return False, "Enter a valid doctor name."

    if not validate_phone(phone):
        return False, "Enter a valid 10-digit Indian phone number."

    if not validate_email(email):
        return False, "Enter a valid email address."

    if availability not in ["Available", "Unavailable"]:
        return False, "Select a valid availability status."

    try:
        with get_connection() as conn:

            existing = conn.execute(
                "SELECT doctor_id FROM doctors WHERE phone = ?",
                (phone,)
            ).fetchone()

            if existing:
                return False, "This phone number is already registered."

            conn.execute("""
                INSERT INTO doctors (
                    name, specialization, phone,
                    email, availability
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                name, specialization, phone,
                email, availability
            ))

        return True, "Doctor added successfully."

    except Exception as error:
        return False, f"Unable to add doctor: {error}"


# ================================
# UPDATE DOCTOR
# ================================

def update_doctor(doctor_id, data):

    name = data.get("name", "").strip()
    specialization = data.get("specialization", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    availability = data.get("availability", "").strip()

    if not all([name, specialization, phone, availability]):
        return False, "Please fill in all required fields."

    if not validate_doctor_name(name):
        return False, "Enter a valid doctor name."

    if not validate_phone(phone):
        return False, "Enter a valid 10-digit Indian phone number."

    if not validate_email(email):
        return False, "Enter a valid email address."

    if availability not in ["Available", "Unavailable"]:
        return False, "Select a valid availability status."

    try:
        with get_connection() as conn:

            doctor = conn.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (doctor_id,)
            ).fetchone()

            if not doctor:
                return False, "Doctor not found."

            duplicate = conn.execute("""
                SELECT doctor_id FROM doctors
                WHERE phone = ? AND doctor_id != ?
            """, (phone, doctor_id)).fetchone()

            if duplicate:
                return False, "This phone number is already registered."

            conn.execute("""
                UPDATE doctors
                SET name = ?,
                    specialization = ?,
                    phone = ?,
                    email = ?,
                    availability = ?
                WHERE doctor_id = ?
            """, (
                name, specialization, phone,
                email, availability, doctor_id
            ))

        return True, "Doctor updated successfully."

    except Exception as error:
        return False, f"Unable to update doctor: {error}"


# ================================
# DELETE DOCTOR
# ================================

def delete_doctor(doctor_id):

    try:
        with get_connection() as conn:

            doctor = conn.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (doctor_id,)
            ).fetchone()

            if not doctor:
                return False, "Doctor not found."

            appointment = conn.execute(
                "SELECT 1 FROM appointments WHERE doctor_id = ? LIMIT 1",
                (doctor_id,)
            ).fetchone()

            if appointment:
                return False, (
                    "Cannot delete this doctor because appointment "
                    "records are linked to them."
                )

            conn.execute(
                "DELETE FROM doctors WHERE doctor_id = ?",
                (doctor_id,)
            )

        return True, "Doctor deleted successfully."

    except Exception as error:
        return False, f"Unable to delete doctor: {error}"

