from backend.database import fetch_all


def build_patient_report(patient_id):

    patient = fetch_all("""
        SELECT *
        FROM patients
        WHERE patient_id = ?
    """, (patient_id,))

    if not patient:
        return None

    appointments = fetch_all("""
        SELECT a.*, d.name AS doctor_name
        FROM appointments a
        LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE a.patient_id = ?
        ORDER BY a.appointment_date DESC
    """, (patient_id,))

    records = fetch_all("""
        SELECT *
        FROM medical_records
        WHERE patient_id = ?
        ORDER BY record_date DESC
    """, (patient_id,))

    visits = fetch_all("""
        SELECT *
        FROM patient_visits
        WHERE patient_id = ?
        ORDER BY visit_date DESC
    """, (patient_id,))

    treatments = fetch_all("""
        SELECT *
        FROM treatments
        WHERE patient_id = ?
        ORDER BY created_at DESC
    """, (patient_id,))

    return {
        "patient": dict(patient[0]),
        "appointments": [dict(row) for row in appointments],
        "medical_records": [dict(row) for row in records],
        "visits": [dict(row) for row in visits],
        "treatments": [dict(row) for row in treatments]
    }
