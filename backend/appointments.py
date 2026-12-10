
from datetime import datetime
from backend.database import get_connection, fetch_all


# =================================
# GET ALL APPOINTMENTS
# =================================

def get_appointments():

    return fetch_all("""
        SELECT
            a.appointment_id,
            a.patient_id,
            p.name AS patient_name,
            a.doctor_id,
            d.name AS doctor_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status,
            COALESCE(q.priority, 'Normal') AS priority
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        LEFT JOIN patient_queue q
            ON a.appointment_id = q.appointment_id
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """)


# =================================
# SEARCH APPOINTMENTS
# =================================

def search_appointments(search_text=""):

    search_text = search_text.strip()

    if not search_text:
        return get_appointments()

    pattern = f"%{search_text}%"

    return fetch_all("""
        SELECT
            a.appointment_id,
            a.patient_id,
            p.name AS patient_name,
            a.doctor_id,
            d.name AS doctor_name,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status,
            COALESCE(q.priority, 'Normal') AS priority
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        LEFT JOIN patient_queue q
            ON a.appointment_id = q.appointment_id
        WHERE CAST(a.appointment_id AS TEXT) LIKE ?
           OR p.name LIKE ?
           OR d.name LIKE ?
           OR a.appointment_date LIKE ?
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """, (pattern, pattern, pattern, pattern))


# =================================
# VALIDATE APPOINTMENT DATE/TIME
# =================================

def validate_appointment_datetime(appointment_date, appointment_time):

    try:
        appointment_datetime = datetime.strptime(
            appointment_date + " " + appointment_time,
            "%Y-%m-%d %H:%M"
        )

        if appointment_datetime < datetime.now():
            return False

        return True

    except ValueError:
        return False


# =================================
# ADD APPOINTMENT
# =================================

def add_appointment(data):

    patient_id = data.get("patient_id", "").strip()
    doctor_id = data.get("doctor_id", "").strip()
    appointment_date = data.get("appointment_date", "").strip()
    appointment_time = data.get("appointment_time", "").strip()
    reason = data.get("reason", "").strip()
    priority = data.get("priority", "Normal").strip()

    if not all([
        patient_id, doctor_id, appointment_date,
        appointment_time, reason
    ]):
        return False, "Please complete all required fields."

    if priority not in ["Normal", "Emergency"]:
        return False, "Select a valid priority."

    if not validate_appointment_datetime(
        appointment_date, appointment_time
    ):
        return False, "Enter a valid future appointment date and time."

    try:
        with get_connection() as conn:

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (patient_id,)
            ).fetchone()

            doctor = conn.execute("""
                SELECT doctor_id, availability
                FROM doctors
                WHERE doctor_id = ?
            """, (doctor_id,)).fetchone()

            if not patient:
                return False, "Selected patient was not found."

            if not doctor:
                return False, "Selected doctor was not found."

            if doctor["availability"] != "Available":
                return False, "This doctor is currently unavailable."

            conflict = conn.execute("""
                SELECT appointment_id
                FROM appointments
                WHERE doctor_id = ?
                  AND appointment_date = ?
                  AND appointment_time = ?
                  AND status = 'Scheduled'
            """, (
                doctor_id, appointment_date, appointment_time
            )).fetchone()

            if conflict:
                return False, "This doctor already has an appointment at that time."

            cursor = conn.execute("""
                INSERT INTO appointments (
                    patient_id, doctor_id, appointment_date,
                    appointment_time, reason, status
                )
                VALUES (?, ?, ?, ?, ?, 'Scheduled')
            """, (
                patient_id, doctor_id, appointment_date,
                appointment_time, reason
            ))

            appointment_id = cursor.lastrowid

            conn.execute("""
                INSERT INTO patient_queue (
                    patient_id, appointment_id,
                    priority, queue_status, created_at
                )
                VALUES (?, ?, ?, 'Waiting', ?)
            """, (
                patient_id,
                appointment_id,
                priority,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

        return True, "Appointment scheduled and patient added to the queue."

    except Exception as error:
        return False, f"Unable to schedule appointment: {error}"


# =================================
# UPDATE APPOINTMENT
# =================================

def update_appointment(appointment_id, data):

    patient_id = data.get("patient_id", "").strip()
    doctor_id = data.get("doctor_id", "").strip()
    appointment_date = data.get("appointment_date", "").strip()
    appointment_time = data.get("appointment_time", "").strip()
    reason = data.get("reason", "").strip()
    priority = data.get("priority", "Normal").strip()

    if not all([
        patient_id, doctor_id, appointment_date,
        appointment_time, reason
    ]):
        return False, "Please complete all required fields."

    if priority not in ["Normal", "Emergency"]:
        return False, "Select a valid priority."

    if not validate_appointment_datetime(
        appointment_date, appointment_time
    ):
        return False, "Enter a valid future appointment date and time."

    try:
        with get_connection() as conn:

            existing = conn.execute("""
                SELECT appointment_id, status
                FROM appointments
                WHERE appointment_id = ?
            """, (appointment_id,)).fetchone()

            if not existing:
                return False, "Appointment not found."

            if existing["status"] != "Scheduled":
                return False, "Only scheduled appointments can be edited."

            patient = conn.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (patient_id,)
            ).fetchone()

            doctor = conn.execute("""
                SELECT doctor_id, availability
                FROM doctors
                WHERE doctor_id = ?
            """, (doctor_id,)).fetchone()

            if not patient:
                return False, "Selected patient was not found."

            if not doctor:
                return False, "Selected doctor was not found."

            if doctor["availability"] != "Available":
                return False, "This doctor is currently unavailable."

            conflict = conn.execute("""
                SELECT appointment_id
                FROM appointments
                WHERE doctor_id = ?
                  AND appointment_date = ?
                  AND appointment_time = ?
                  AND status = 'Scheduled'
                  AND appointment_id != ?
            """, (
                doctor_id, appointment_date,
                appointment_time, appointment_id
            )).fetchone()

            if conflict:
                return False, "This doctor already has an appointment at that time."

            conn.execute("""
                UPDATE appointments
                SET patient_id = ?,
                    doctor_id = ?,
                    appointment_date = ?,
                    appointment_time = ?,
                    reason = ?
                WHERE appointment_id = ?
            """, (
                patient_id, doctor_id, appointment_date,
                appointment_time, reason, appointment_id
            ))

            conn.execute("""
                UPDATE patient_queue
                SET patient_id = ?, priority = ?
                WHERE appointment_id = ?
                  AND queue_status = 'Waiting'
            """, (patient_id, priority, appointment_id))

        return True, "Appointment updated successfully."

    except Exception as error:
        return False, f"Unable to update appointment: {error}"


# =================================
# DELETE APPOINTMENT
# =================================

def delete_appointment(appointment_id):

    try:
        with get_connection() as conn:

            appointment = conn.execute("""
                SELECT 1
                FROM patient_queue
                WHERE appointment_id = ?
                  AND queue_status='Serving'
            """, (appointment_id,)).fetchone()

            if not appointment:
                return False, "Appointment not found."

            serving = conn.execute("""
                SELECT queue_id
                FROM patient_queue
                WHERE appointment_id = ?
                  AND queue_status = 'Serving'
            """, (appointment_id,)).fetchone()

            if serving:
                return False, "Cannot delete an appointment currently being served."

            conn.execute("""
                DELETE FROM patient_queue
                WHERE appointment_id = ?
            """, (appointment_id,))

            conn.execute("""
                DELETE FROM appointments
                WHERE appointment_id = ?
            """, (appointment_id,))

        return True, "Appointment deleted successfully."

    except Exception as error:
        return False, f"Unable to delete appointment: {error}"

