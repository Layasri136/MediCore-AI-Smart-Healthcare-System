

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB = BASE_DIR / "healthcare.db"


def get_connection():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                patient_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                blood_group TEXT,
                address TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                phone TEXT UNIQUE,
                email TEXT,
                availability TEXT DEFAULT 'Available'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                reason TEXT,
                status TEXT DEFAULT 'Scheduled',
                FOREIGN KEY(patient_id) REFERENCES patients(patient_id),
                FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS treatments (
                treatment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                treatment TEXT NOT NULL,
                doctor TEXT,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS medical_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                doctor_id INTEGER,
                diagnosis TEXT NOT NULL,
                prescription TEXT,
                notes TEXT,
                record_date TEXT NOT NULL,
                FOREIGN KEY(patient_id) REFERENCES patients(patient_id),
                FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                quantity INTEGER NOT NULL,
                price REAL DEFAULT 0,
                expiry_date TEXT,
                supplier TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS doctor_availability (
                availability_id INTEGER PRIMARY KEY AUTOINCREMENT,
                doctor_id INTEGER NOT NULL,
                day_of_week TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                status TEXT DEFAULT 'Available',
                available_date TEXT,
                FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS patient_queue (
                queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                appointment_id INTEGER,
                priority TEXT NOT NULL DEFAULT 'Normal',
                queue_status TEXT NOT NULL DEFAULT 'Waiting',
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS patient_visits (
                visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT NOT NULL,
                condition_name TEXT NOT NULL,
                visit_date TEXT NOT NULL,
                notes TEXT
            )
        """)


def fetch_all(query, values=()):
    with get_connection() as conn:
        return conn.execute(query, values).fetchall()


def execute_query(query, values=()):
    with get_connection() as conn:
        cursor = conn.execute(query, values)
        return cursor.rowcount
