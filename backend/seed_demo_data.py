
from backend.database import get_connection
from datetime import datetime


def insert_patient(conn, data):
    existing = conn.execute(
        "SELECT patient_id FROM patients WHERE phone = ?",
        (data[4],)
    ).fetchone()

    if existing:
        return existing["patient_id"]

    patient_id = data[0]
    suffix = 1

    while conn.execute(
        "SELECT patient_id FROM patients WHERE patient_id = ?",
        (patient_id,)
    ).fetchone():
        patient_id = f"DEMO-P{suffix:03d}"
        suffix += 1

    conn.execute("""
        INSERT INTO patients
        (patient_id, name, age, gender, phone, blood_group, address)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (patient_id, *data[1:]))

    return patient_id


def insert_doctor(conn, data):
    existing = conn.execute(
        "SELECT doctor_id FROM doctors WHERE phone = ?",
        (data[2],)
    ).fetchone()

    if existing:
        return existing["doctor_id"]

    cursor = conn.execute("""
        INSERT INTO doctors
        (name, specialization, phone, email, availability)
        VALUES (?, ?, ?, ?, ?)
    """, data)

    return cursor.lastrowid


def insert_appointment(conn, data):
    existing = conn.execute("""
        SELECT appointment_id FROM appointments
        WHERE patient_id = ? AND doctor_id = ?
        AND appointment_date = ? AND appointment_time = ?
    """, data[:4]).fetchone()

    if existing:
        return existing["appointment_id"]

    cursor = conn.execute("""
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date,
         appointment_time, reason, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)

    return cursor.lastrowid


def insert_queue(conn, patient_id, appointment_id, priority):
    existing = conn.execute(
        "SELECT queue_id FROM patient_queue WHERE appointment_id = ?",
        (appointment_id,)
    ).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO patient_queue
        (patient_id, appointment_id, priority,
         queue_status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        patient_id,
        appointment_id,
        priority,
        "Waiting",
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))


def insert_record(conn, data):
    existing = conn.execute("""
        SELECT record_id FROM medical_records
        WHERE patient_id = ? AND diagnosis = ? AND record_date = ?
    """, (data[0], data[2], data[5])).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO medical_records
        (patient_id, doctor_id, diagnosis,
         prescription, notes, record_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)


def insert_visit(conn, data):
    existing = conn.execute("""
        SELECT visit_id FROM patient_visits
        WHERE patient_id = ? AND condition_name = ? AND visit_date = ?
    """, (data[0], data[1], data[2])).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO patient_visits
        (patient_id, condition_name, visit_date, notes)
        VALUES (?, ?, ?, ?)
    """, data)


def insert_treatment(conn, data):
    existing = conn.execute("""
        SELECT treatment_id FROM treatments
        WHERE patient_id = ? AND treatment = ? AND created_at = ?
    """, (data[0], data[1], data[4])).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO treatments
        (patient_id, treatment, doctor, status,
         created_at, completed_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)


def insert_availability(conn, data):
    existing = conn.execute("""
        SELECT availability_id FROM doctor_availability
        WHERE doctor_id = ? AND day_of_week = ?
        AND start_time = ? AND available_date = ?
    """, (data[0], data[1], data[2], data[5])).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO doctor_availability
        (doctor_id, day_of_week, start_time,
         end_time, status, available_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)


def insert_medicine(conn, data):
    existing = conn.execute("""
        SELECT medicine_id FROM medicines
        WHERE name = ? AND supplier = ?
    """, (data[0], data[5])).fetchone()

    if existing:
        return

    conn.execute("""
        INSERT INTO medicines
        (name, category, quantity, price, expiry_date, supplier)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)


def seed_demo_data():

    with get_connection() as conn:

        print("\nAdding 6 patients...")

        patient_data = [
            ("DEMO-P001", "Aarav Sharma", 25, "Male",
             "9876500001", "O+", "Bengaluru"),
            ("DEMO-P002", "Meera Nair", 32, "Female",
             "9876500002", "B+", "Mysuru"),
            ("DEMO-P003", "Rohan Kumar", 28, "Male",
             "9876500006", "A+", "Bengaluru"),
            ("DEMO-P004", "Sneha Reddy", 24, "Female",
             "9876500007", "AB+", "Hyderabad"),
            ("DEMO-P005", "Arjun Patel", 40, "Male",
             "9876500008", "O-", "Chennai"),
            ("DEMO-P006", "Kavya Rao", 35, "Female",
             "9876500009", "B-", "Mangaluru")
        ]

        patients = [
            insert_patient(conn, p) for p in patient_data
        ]

        print("6 patient entries processed.")

        print("\nAdding 6 doctors...")

        doctor_data = [
            ("Dr. Ananya Rao", "General Medicine",
             "9876500010", "ananya@medicore.demo", "Available"),
            ("Dr. Rahul Menon", "Cardiology",
             "9876500011", "rahul@medicore.demo", "Available"),
            ("Dr. Priya Sharma", "Dermatology",
             "9876500012", "priya@medicore.demo", "Unavailable"),
            ("Dr. Vikram Singh", "Orthopedics",
             "9876500013", "vikram@medicore.demo", "Available"),
            ("Dr. Neha Iyer", "Pediatrics",
             "9876500014", "neha@medicore.demo", "Available"),
            ("Dr. Kiran Das", "Neurology",
             "9876500015", "kiran@medicore.demo", "Available")
        ]

        doctors = [
            insert_doctor(conn, d) for d in doctor_data
        ]

        print("6 doctor entries processed.")

        print("\nAdding 6 appointments and queue entries...")

        appointment_data = [
            (patients[0], doctors[0], "2026-12-12",
             "10:00 AM", "General checkup", "Scheduled"),
            (patients[1], doctors[1], "2026-12-12",
             "11:00 AM", "Routine consultation", "Scheduled"),
            (patients[2], doctors[2], "2026-12-13",
             "09:00 AM", "Skin consultation", "Scheduled"),
            (patients[3], doctors[3], "2026-12-13",
             "10:30 AM", "Orthopedic consultation", "Scheduled"),
            (patients[4], doctors[4], "2026-12-14",
             "11:00 AM", "General consultation", "Scheduled"),
            (patients[5], doctors[5], "2026-12-14",
             "12:00 PM", "Neurology consultation", "Scheduled")
        ]

        priorities = [
            "Normal", "Normal", "Emergency",
            "Normal", "Emergency", "Normal"
        ]

        for appointment, priority in zip(
            appointment_data, priorities
        ):
            appointment_id = insert_appointment(conn, appointment)

            insert_queue(
                conn, appointment[0], appointment_id, priority
            )

        print("6 appointment and queue entries processed.")

        print("\nAdding 6 medical records...")

        diagnoses = [
            "Seasonal allergy",
            "General health checkup",
            "Skin irritation",
            "Joint discomfort",
            "Routine assessment",
            "Headache assessment"
        ]

        for i in range(6):
            insert_record(conn, (
                patients[i],
                doctors[i],
                diagnoses[i],
                "Demo record - no medication advice",
                "Sample academic demonstration record",
                "2026-12-05"
            ))

        print("6 medical record entries processed.")

        print("\nAdding 6 patient visits...")

        conditions = [
            "Seasonal allergy",
            "General checkup",
            "Skin irritation",
            "Joint discomfort",
            "Routine checkup",
            "Headache assessment"
        ]

        for i in range(6):
            insert_visit(conn, (
                patients[i],
                conditions[i],
                "2026-12-05",
                "Sample patient visit"
            ))

        print("6 patient visit entries processed.")

        print("\nAdding 6 treatments...")

        treatment_data = [
            ("General consultation", "Dr. Ananya Rao", "Completed",
             "2026-12-05 09:00:00", "2026-12-05 09:30:00"),
            ("Routine assessment", "Dr. Rahul Menon", "Pending",
             "2026-12-05 10:00:00", None),
            ("Skin assessment", "Dr. Priya Sharma", "In Progress",
             "2026-12-05 11:00:00", None),
            ("Orthopedic assessment", "Dr. Vikram Singh", "Completed",
             "2026-12-05 12:00:00", "2026-12-05 12:30:00"),
            ("General assessment", "Dr. Neha Iyer", "Pending",
             "2026-12-05 13:00:00", None),
            ("Neurology assessment", "Dr. Kiran Das", "In Progress",
             "2026-12-05 14:00:00", None)
        ]

        for i, treatment in enumerate(treatment_data):
            insert_treatment(conn, (
                patients[i],
                *treatment
            ))

        print("6 treatment entries processed.")

        print("\nAdding 6 doctor availability entries...")

        for i in range(6):
            insert_availability(conn, (
                doctors[i],
                "Saturday",
                "09:00 AM",
                "01:00 PM",
                "Available" if i != 2 else "Unavailable",
                "2026-12-12"
            ))

        print("6 availability entries processed.")

        print("\nAdding 6 medicines...")

        medicine_data = [
            ("Paracetamol 500mg", "Tablet", 100, 2,
             "2028-12-31", "ABC Pharma"),
            ("Vitamin C 500mg", "Tablet", 50, 5,
             "2028-10-15", "HealthCare Distributors"),
            ("Cetirizine 10mg", "Tablet", 8, 3,
             "2028-09-20", "MediSupply"),
            ("Antiseptic Solution", "Liquid", 5, 45,
             "2028-11-30", "LifeCare Pharma"),
            ("ORS Sachet", "Powder", 75, 20,
             "2028-08-25", "Wellness Suppliers"),
            ("Cotton Bandage", "Medical Supply", 2, 15,
             "2029-01-31", "City Medical Store")
        ]

        for medicine in medicine_data:
            insert_medicine(conn, medicine)

        print("6 medicine entries processed.")

        print("\n======================================")
        print(" MEDICORE AI - DEMO DATA SUMMARY")
        print("======================================")

        tables = [
            "patients",
            "doctors",
            "appointments",
            "patient_queue",
            "medical_records",
            "patient_visits",
            "treatments",
            "doctor_availability",
            "medicines"
        ]

        for table in tables:
            count = conn.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} total records")

        print("\nDemo data setup completed!")


if __name__ == "__main__":
    seed_demo_data()
