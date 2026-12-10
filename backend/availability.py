
from datetime import datetime
from backend.database import get_connection, fetch_all


def get_availability():
    return fetch_all("""
        SELECT
            a.availability_id,
            a.doctor_id,
            d.name AS doctor_name,
            a.day_of_week,
            a.available_date,
            a.start_time,
            a.end_time,
            a.status
        FROM doctor_availability a
        JOIN doctors d ON a.doctor_id = d.doctor_id
        ORDER BY a.available_date DESC, a.start_time
    """)


def add_availability(data):

    doctor_id = data.get("doctor_id", "").strip()
    available_date = data.get("available_date", "").strip()
    start_time = data.get("start_time", "").strip()
    end_time = data.get("end_time", "").strip()

    if not all([doctor_id, available_date, start_time, end_time]):
        return False, "Please complete all availability fields."

    try:
        selected_date = datetime.strptime(
            available_date, "%Y-%m-%d"
        ).date()

        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        if selected_date < datetime.now().date():
            return False, "Past dates cannot be selected."

        if end <= start:
            return False, "End time must be later than start time."

    except ValueError:
        return False, "Enter valid date and time values."

    try:
        with get_connection() as conn:

            doctor = conn.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (doctor_id,)
            ).fetchone()

            if not doctor:
                return False, "Doctor not found."

            conflict = conn.execute("""
                SELECT availability_id
                FROM doctor_availability
                WHERE doctor_id = ?
                AND available_date = ?
                AND start_time < ?
                AND end_time > ?
            """, (
                doctor_id, available_date, end_time, start_time
            )).fetchone()

            if conflict:
                return False, "This availability overlaps an existing slot."

            day_name = selected_date.strftime("%A")

            conn.execute("""
                INSERT INTO doctor_availability (
                    doctor_id, day_of_week, start_time,
                    end_time, status, available_date
                )
                VALUES (?, ?, ?, ?, 'Available', ?)
            """, (
                doctor_id, day_name, start_time,
                end_time, available_date
            ))

        return True, "Doctor availability saved."

    except Exception as error:
        return False, f"Unable to save availability: {error}"


def delete_availability(availability_id):

    try:
        with get_connection() as conn:
            conn.execute("""
                DELETE FROM doctor_availability
                WHERE availability_id = ?
            """, (availability_id,))

        return True, "Availability deleted."

    except Exception as error:
        return False, f"Unable to delete availability: {error}"
