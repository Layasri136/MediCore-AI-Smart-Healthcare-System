
from datetime import datetime
from backend.database import get_connection, fetch_all


def get_medical_records():
    return fetch_all("""
        SELECT
            m.record_id,
            m.patient_id,
            p.name AS patient_name,
            m.doctor_id,
            d.name AS doctor_name,
            m.diagnosis,
            m.prescription,
            m.notes,
            m.record_date
        FROM medical_records m
        JOIN patients p ON m.patient_id = p.patient_id
        LEFT JOIN doctors d ON m.doctor_id = d.doctor_id
        ORDER BY m.record_id DESC
    """)


def add_medical_record(data):

    patient_id = data.get("patient_id", "").strip()
    doctor_id = data.get("doctor_id", "").strip()
    diagnosis = data.get("diagnosis", "").strip()
    prescription = data.get("prescription", "").strip()
    notes = data.get("notes", "").strip()

    if not all([patient_id, doctor_id, diagnosis]):
        return False, "Patient, doctor and diagnosis are required."

    try:
        with get_connection() as conn:

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (patient_id,)
            ).fetchone()

            doctor = conn.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (doctor_id,)
            ).fetchone()

            if not patient:
                return False, "Patient not found."

            if not doctor:
                return False, "Doctor not found."

            conn.execute("""
                INSERT INTO medical_records (
                    patient_id, doctor_id, diagnosis,
                    prescription, notes, record_date
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                patient_id,
                doctor_id,
                diagnosis,
                prescription,
                notes,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            ))

        return True, "Medical record saved successfully."

    except Exception as error:
        return False, f"Unable to save medical record: {error}"


def search_medical_records(search_text):

    search_text = search_text.strip()

    if not search_text:
        return get_medical_records()

    if search_text.isdigit():
        return fetch_all("""
            SELECT
                m.record_id, m.patient_id,
                p.name AS patient_name,
                m.doctor_id, d.name AS doctor_name,
                m.diagnosis, m.prescription,
                m.notes, m.record_date
            FROM medical_records m
            JOIN patients p ON m.patient_id = p.patient_id
            LEFT JOIN doctors d ON m.doctor_id = d.doctor_id
            WHERE m.record_id = ?
        """, (int(search_text),))

    return fetch_all("""
        SELECT
            m.record_id, m.patient_id,
            p.name AS patient_name,
            m.doctor_id, d.name AS doctor_name,
            m.diagnosis, m.prescription,
            m.notes, m.record_date
        FROM medical_records m
        JOIN patients p ON m.patient_id = p.patient_id
        LEFT JOIN doctors d ON m.doctor_id = d.doctor_id
        WHERE p.name LIKE ? OR m.diagnosis LIKE ?
        ORDER BY m.record_id DESC
    """, (f"%{search_text}%", f"%{search_text}%"))
