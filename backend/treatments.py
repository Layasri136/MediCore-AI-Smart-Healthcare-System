
from datetime import datetime
from backend.database import get_connection, fetch_all


# ==========================================
# GET TREATMENTS
# ==========================================

def get_treatments(status="All"):

    query = """
        SELECT
            t.treatment_id,
            t.patient_id,
            p.name AS patient_name,
            t.treatment,
            t.doctor,
            t.status,
            t.created_at,
            t.completed_at
        FROM treatments t
        JOIN patients p ON t.patient_id = p.patient_id
    """

    if status in ["Pending", "In Progress", "Completed"]:
        query += " WHERE t.status = ?"
        query += " ORDER BY t.treatment_id DESC"
        return fetch_all(query, (status,))

    query += " ORDER BY t.treatment_id DESC"
    return fetch_all(query)


# ==========================================
# ADD TREATMENT
# ==========================================

def add_treatment(data):

    patient_id = data.get("patient_id", "").strip()
    treatment = data.get("treatment", "").strip()
    doctor = data.get("doctor", "").strip()
    status = data.get("status", "Pending").strip()

    if not patient_id or not treatment:
        return False, "Patient and treatment description are required."

    if status not in ["Pending", "In Progress", "Completed"]:
        return False, "Select a valid treatment status."

    try:

        with get_connection() as conn:

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (patient_id,)
            ).fetchone()

            if not patient:
                return False, "Patient not found."

            created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

            completed_at = (
                created_at if status == "Completed" else None
            )

            conn.execute("""
                INSERT INTO treatments (
                    patient_id,
                    treatment,
                    doctor,
                    status,
                    created_at,
                    completed_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                patient_id,
                treatment,
                doctor,
                status,
                created_at,
                completed_at
            ))

        return True, "Treatment added successfully."

    except Exception as error:
        return False, f"Unable to add treatment: {error}"


# ==========================================
# UPDATE TREATMENT
# ==========================================

def update_treatment(treatment_id, status):

    if status not in ["Pending", "In Progress", "Completed"]:
        return False, "Invalid treatment status."

    try:

        with get_connection() as conn:

            existing = conn.execute(
                "SELECT treatment_id FROM treatments WHERE treatment_id = ?",
                (treatment_id,)
            ).fetchone()

            if not existing:
                return False, "Treatment not found."

            completed_at = (
                datetime.now().strftime("%Y-%m-%d %H:%M")
                if status == "Completed" else None
            )

            conn.execute("""
                UPDATE treatments
                SET status = ?, completed_at = ?
                WHERE treatment_id = ?
            """, (
                status,
                completed_at,
                treatment_id
            ))

        return True, "Treatment status updated."

    except Exception as error:
        return False, f"Unable to update treatment: {error}"


# ==========================================
# DELETE TREATMENT
# ==========================================

def delete_treatment(treatment_id):

    try:

        with get_connection() as conn:

            existing = conn.execute(
                "SELECT treatment_id FROM treatments WHERE treatment_id = ?",
                (treatment_id,)
            ).fetchone()

            if not existing:
                return False, "Treatment not found."

            conn.execute(
                "DELETE FROM treatments WHERE treatment_id = ?",
                (treatment_id,)
            )

        return True, "Treatment deleted successfully."

    except Exception as error:
        return False, f"Unable to delete treatment: {error}"

