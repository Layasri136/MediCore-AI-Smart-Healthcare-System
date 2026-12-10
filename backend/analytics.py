from backend.database import fetch_all


def get_analytics():

    def count(query):
        result = fetch_all(query)
        return result[0]["total"] if result else 0

    stats = {
        "total_patients": count(
            "SELECT COUNT(*) AS total FROM patients"
        ),
        "total_doctors": count(
            "SELECT COUNT(*) AS total FROM doctors"
        ),
        "total_appointments": count(
            "SELECT COUNT(*) AS total FROM appointments"
        ),
        "total_visits": count(
            "SELECT COUNT(*) AS total FROM patient_visits"
        ),
        "total_treatments": count(
            "SELECT COUNT(*) AS total FROM treatments"
        ),
        "pending_treatments": count(
            "SELECT COUNT(*) AS total FROM treatments WHERE status='Pending'"
        ),
        "completed_treatments": count(
            "SELECT COUNT(*) AS total FROM treatments WHERE status='Completed'"
        ),
        "total_medicines": count(
            "SELECT COUNT(*) AS total FROM medicines"
        ),
        "low_stock": count(
            "SELECT COUNT(*) AS total FROM medicines WHERE quantity <= 10"
        )
    }

    appointment_stats = fetch_all("""
        SELECT status, COUNT(*) AS total
        FROM appointments
        GROUP BY status
    """)

    treatment_stats = fetch_all("""
        SELECT status, COUNT(*) AS total
        FROM treatments
        GROUP BY status
    """)

    common_conditions = fetch_all("""
        SELECT condition_name, COUNT(*) AS total
        FROM patient_visits
        GROUP BY condition_name
        ORDER BY total DESC
        LIMIT 5
    """)

    low_stock_medicines = fetch_all("""
        SELECT name, quantity
        FROM medicines
        WHERE quantity <= 10
        ORDER BY quantity ASC
        LIMIT 5
    """)

    return {
        "stats": stats,
        "appointment_stats": appointment_stats,
        "treatment_stats": treatment_stats,
        "common_conditions": common_conditions,
        "low_stock_medicines": low_stock_medicines
    }