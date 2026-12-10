
# MediCore AI – Smart Healthcare and Patient Monitoring System

## 1. Project Overview

MediCore AI is a web-based Smart Healthcare and Patient Monitoring System developed to simplify and manage hospital operations through a centralized platform.

The application provides an organized way to manage patient information, doctors, appointments, medical records, treatments, medicine inventory and hospital activities.

It is developed using Python, Flask, SQLite, HTML, CSS and JavaScript.

## 2. Key Features

- **Dashboard:** Displays hospital statistics and an overview of activities.
- **Patient Management:** Register, search, update and manage patient details.
- **Doctor Management:** Maintain doctor profiles and specializations.
- **Appointment Management:** Schedule, search and manage appointments.
- **Emergency Patient Queue:** Prioritize emergency appointments.
- **Medical Records:** Maintain patient medical information.
- **Patient Visits:** Track patient visit details.
- **Treatment Management:** Record and manage patient treatments.
- **Doctor Availability:** Manage doctor availability.
- **Medicine Inventory:** Maintain medicine stock information.
- **Analytics:** View hospital statistics and summaries.
- **Patient Reports:** Generate and export patient reports in PDF, CSV, JSON and TXT formats.
- **Health Information:** Display health-related information.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| SQLite | Database management |
| HTML | Web page structure |
| CSS | Styling and responsive design |
| JavaScript | Client-side functionality |
| BeautifulSoup | HTML parsing and web data extraction |
| ReportLab | PDF report generation |

## 4. Project Structure

```text
Smart_Healthcare_System/
│
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── patients.py
│   ├── doctors.py
│   ├── appointments.py
│   ├── patient_queue.py
│   ├── medical_records.py
│   ├── treatments.py
│   ├── medicines.py
│   ├── availability.py
│   ├── visits.py
│   ├── analytics.py
│   ├── reports.py
│   └── health_information.py
│
├── frontend/
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
│
├── js/
├── static/
├── requirements.txt
├── README.md
└── .gitignore
```

## 5. Installation and Setup

### Prerequisites

- Python 3.x
- pip (Python package manager)
- Git

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project Folder

```bash
cd Smart_Healthcare_System2
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python -m backend.app
```

### Step 5: Open in Browser

Visit:

```text
http://127.0.0.1:5000/
```

## 6. Database

The application uses SQLite for storing and managing hospital-related information.

The database supports patient, doctor, appointment, medical record, treatment, medicine and other healthcare management operations.

The database file is excluded from the GitHub repository to avoid exposing private or sensitive information.

## 7. Project Objective

The main objective of MediCore AI is to demonstrate how web technologies and database management can be used to organize hospital operations, improve information management and simplify healthcare administration.

## 8. Academic Project

**Project Name:** MediCore AI – Smart Healthcare and Patient Monitoring System

**Project Type:** Web-Based Application

**Domain:** Healthcare Management

**Developed Using:** Python, Flask, SQLite, HTML, CSS and JavaScript

