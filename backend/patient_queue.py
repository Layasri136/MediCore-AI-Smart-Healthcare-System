
from backend.database import get_connection, fetch_all


def get_patient_queue():
    return fetch_all("""
        SELECT
            q.queue_id,
            q.patient_id,
            p.name AS patient_name,
            q.appointment_id,
            q.priority,
            q.queue_status,
            q.created_at
        FROM patient_queue q
        JOIN patients p ON q.patient_id = p.patient_id
        ORDER BY
            CASE q.queue_status
                WHEN 'Waiting' THEN 1
                WHEN 'Serving' THEN 2
                ELSE 3
            END,
            CASE q.priority
                WHEN 'Emergency' THEN 1
                ELSE 2
            END,
            q.created_at ASC
    """)


def process_next_patient():

    try:
        with get_connection() as conn:

            # Finish the currently serving patient before processing next
            serving = conn.execute("""
                SELECT queue_id
                FROM patient_queue
                WHERE queue_status = 'Serving'
            """).fetchone()

            if serving:
                return False, "A patient is already being served."

            next_patient = conn.execute("""
                SELECT queue_id
                FROM patient_queue
                WHERE queue_status = 'Waiting'
                ORDER BY
                    CASE priority
                        WHEN 'Emergency' THEN 1
                        ELSE 2
                    END,
                    created_at ASC,
                    queue_id ASC
                LIMIT 1
            """).fetchone()

            if not next_patient:
                return False, "No patients are waiting."

            conn.execute("""
                UPDATE patient_queue
                SET queue_status = 'Serving'
                WHERE queue_id = ?
            """, (next_patient["queue_id"],))

        return True, "Next patient is now being served."

    except Exception as error:
        return False, f"Unable to process queue: {error}"


def complete_serving_patient():

    try:
        with get_connection() as conn:

            result = conn.execute("""
                SELECT queue_id, appointment_id
                FROM patient_queue
                WHERE queue_status = 'Serving'
                LIMIT 1
            """).fetchone()

            if not result:
                return False, "There is no patient currently being served."

            conn.execute("""
                UPDATE patient_queue
                SET queue_status = 'Completed'
                WHERE queue_id = ?
            """, (result["queue_id"],))

            if result["appointment_id"]:
                conn.execute("""
                    UPDATE appointments
                    SET status = 'Completed'
                    WHERE appointment_id = ?
                """, (result["appointment_id"],))

        return True, "Patient service completed."

    except Exception as error:
        return False, f"Unable to complete service: {error}"
