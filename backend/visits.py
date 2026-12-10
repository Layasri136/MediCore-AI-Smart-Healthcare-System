
from datetime import date
from backend.database import get_connection, fetch_all


def record_patient_visit(data):

    patient_id = data.get("patient_id", "").strip()
    condition_name = data.get("condition_name", "").strip()
    notes = data.get("notes", "").strip()

    if not patient_id or not condition_name:
        return False, "Patient and condition are required."

    try:
        with get_connection() as conn:

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (patient_id,)
            ).fetchone()

            if not patient:
                return False, "Selected patient was not found."

            conn.execute("""
                INSERT INTO patient_visits (
                    patient_id, condition_name, visit_date, notes
                )
                VALUES (?, ?, ?, ?)
            """, (
                patient_id,
                condition_name,
                date.today().strftime("%Y-%m-%d"),
                notes
            ))

        return True, "Patient visit recorded successfully."

    except Exception as error:
        return False, f"Unable to record visit: {error}"


def get_patient_visits():
    return fetch_all("""
        SELECT
            v.visit_id,
            v.patient_id,
            p.name AS patient_name,
            v.condition_name,
            v.visit_date,
            v.notes
        FROM patient_visits v
        JOIN patients p ON v.patient_id = p.patient_id
        ORDER BY v.visit_id DESC
    """)


def get_visit_statistics():
    conditions = fetch_all("""
        SELECT condition_name, COUNT(*) AS total
        FROM patient_visits
        GROUP BY condition_name
        ORDER BY total DESC
    """)

    total = fetch_all("""
        SELECT COUNT(*) AS total FROM patient_visits
    """)[0]["total"]

    return conditions, total
