import platform
import sys
from flask import send_file
from io import BytesIO
import json
import csv
import pickle
from backend.analytics import get_analytics
from backend.reports import build_patient_report
from backend.health_information import (
    get_health_information,
    HEALTH_TOPICS
)
from flask import Flask, render_template, request, redirect, url_for
from pathlib import Path
from backend.database import init_database, fetch_all
from backend.doctors import (
    get_doctors,
    add_doctor,
    search_doctors,
    update_doctor,
    delete_doctor
)
from backend.appointments import (
    get_appointments,
    add_appointment,
    search_appointments,
    update_appointment,
    delete_appointment
)
from backend.patients import (
    get_patients,
    register_patient,
    search_patients,
    update_patient,
    delete_patient
)

from backend.medical_records import (
    get_medical_records,
    add_medical_record,
    search_medical_records
)

from backend.visits import (
    get_patient_visits,
    record_patient_visit,
    get_visit_statistics
)

from backend.treatments import (
    get_treatments,
    add_treatment,
    update_treatment,
    delete_treatment
)

from backend.availability import (
    get_availability,
    add_availability,
    delete_availability
)

from backend.medicines import (
    get_medicines,
    add_medicine,
    update_medicine,
    delete_medicine
)
from backend.patient_queue import (
    get_patient_queue,
    process_next_patient,
    complete_serving_patient
)



# Find the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Configure Flask
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static")
)

# Initialize the database
init_database()




# ==========================================
# INTRODUCTION PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("intro.html")


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    total_patients = fetch_all(
        "SELECT COUNT(*) AS total FROM patients"
    )[0]["total"]

    total_doctors = fetch_all(
        "SELECT COUNT(*) AS total FROM doctors"
    )[0]["total"]

    total_appointments = fetch_all(
        "SELECT COUNT(*) AS total FROM appointments"
    )[0]["total"]

    pending_treatments = fetch_all(
        "SELECT COUNT(*) AS total FROM treatments WHERE status = ?",
        ("Pending",)
    )[0]["total"]

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        pending_treatments=pending_treatments
    )


@app.route("/patients", methods=["GET", "POST"])
def patients():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"

    if request.method == "POST":
        success, message = register_patient(request.form)

    search_text = request.args.get("search", "")

    patients_list = search_patients(search_text)

    return render_template(
        "patients.html",
        patients=patients_list,
        search_text=search_text,
        message=message,
        success=success
    )


@app.route("/patients/<patient_id>/update", methods=["POST"])
def update_patient_route(patient_id):

    success, message = update_patient(
        patient_id,
        request.form
    )

    return redirect(url_for(
        "patients",
        message=message,
        result="success" if success else "error"
    ))


@app.route("/patients/<patient_id>/delete", methods=["POST"])
def delete_patient_route(patient_id):

    success, message = delete_patient(patient_id)

    return redirect(url_for(
        "patients",
        message=message,
        result="success" if success else "error"
    ))






@app.route("/doctors", methods=["GET", "POST"])
def doctors():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"

    if request.method == "POST":
        success, message = add_doctor(request.form)

    search_text = request.args.get("search", "")
    doctors_list = search_doctors(search_text)

    return render_template(
        "doctors.html",
        doctors=doctors_list,
        search_text=search_text,
        message=message,
        success=success
    )
# ==========================================
# UPDATE DOCTOR
# ==========================================

@app.route("/doctors/update/<int:doctor_id>", methods=["POST"])
def update_doctor_route(doctor_id):
    success, message = update_doctor(doctor_id, request.form)

    return redirect(url_for(
        "doctors",
        message=message,
        result="success" if success else "error"
    ))


# ==========================================
# DELETE DOCTOR
# ==========================================

@app.route("/doctors/delete/<int:doctor_id>", methods=["POST"])
def delete_doctor_route(doctor_id):
    success, message = delete_doctor(doctor_id)

    return redirect(url_for(
        "doctors",
        message=message,
        result="success" if success else "error"
    ))


@app.route("/appointments", methods=["GET", "POST"])
def appointments():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"

    if request.method == "POST":
        success, message = add_appointment(request.form)

    search_text = request.args.get("search", "")

    appointments_list = search_appointments(search_text)
    patients_list = get_patients()
    doctors_list = get_doctors()

    return render_template(
        "appointments.html",
        appointments=appointments_list,
        patients=patients_list,
        doctors=doctors_list,
        search_text=search_text,
        message=message,
        success=success
    )


@app.route("/appointments/<int:appointment_id>/update", methods=["POST"])
def update_appointment_route(appointment_id):

    success, message = update_appointment(
        appointment_id, request.form
    )

    return redirect(url_for(
        "appointments",
        message=message,
        result="success" if success else "error"
    ))


@app.route("/appointments/<int:appointment_id>/delete", methods=["POST"])
def delete_appointment_route(appointment_id):

    success, message = delete_appointment(appointment_id)

    return redirect(url_for(
        "appointments",
        message=message,
        result="success" if success else "error"
    ))


@app.route("/queue")
def queue():

    return render_template(
        "queue.html",
        queue=get_patient_queue(),
        message="",
        success=False
    )


@app.route("/queue/process", methods=["POST"])
def process_queue():

    success, message = process_next_patient()

    return render_template(
        "queue.html",
        queue=get_patient_queue(),
        message=message,
        success=success
    )


@app.route("/queue/complete", methods=["POST"])
def complete_queue():

    success, message = complete_serving_patient()

    return render_template(
        "queue.html",
        queue=get_patient_queue(),
        message=message,
        success=success
    )


@app.route("/medical-records", methods=["GET", "POST"])
def medical_records():

    message = ""
    success = False

    if request.method == "POST":
        success, message = add_medical_record(request.form)

    patients = fetch_all("""
        SELECT patient_id, name FROM patients ORDER BY name
    """)

    doctors = fetch_all("""
        SELECT doctor_id, name FROM doctors ORDER BY name
    """)

    search = request.args.get("search", "")

    records = (
        search_medical_records(search)
        if search
        else get_medical_records()
    )

    return render_template(
        "medical_records.html",
        patients=patients,
        doctors=doctors,
        records=records,
        search=search,
        message=message,
        success=success
    )


@app.route("/visits", methods=["GET", "POST"])
def visits():

    message = ""
    success = False

    if request.method == "POST":
        success, message = record_patient_visit(request.form)

    patients = fetch_all("""
        SELECT patient_id, name FROM patients ORDER BY name
    """)

    visit_records = get_patient_visits()
    conditions, total_visits = get_visit_statistics()

    return render_template(
        "visits.html",
        patients=patients,
        visits=visit_records,
        conditions=conditions,
        total_visits=total_visits,
        message=message,
        success=success
    )

# TREATMENTS

@app.route("/treatments", methods=["GET", "POST"])
def treatments():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"

    if request.method == "POST":
        success, message = add_treatment(request.form)

    patients = fetch_all(
        "SELECT patient_id, name FROM patients ORDER BY name"
    )

    selected_status = request.args.get("status", "All")

    treatment_records = get_treatments(selected_status)

    return render_template(
        "treatments.html",
        patients=patients,
        treatments=treatment_records,
        selected_status=selected_status,
        message=message,
        success=success
    )


@app.route("/treatments/<int:treatment_id>/update", methods=["POST"])
def update_treatment_route(treatment_id):

    success, message = update_treatment(
        treatment_id, request.form.get("status", "")
    )

    return redirect(
        url_for("treatments", message=message, result="success" if success else "error")
    )


@app.route("/treatments/<int:treatment_id>/delete", methods=["POST"])
def delete_treatment_route(treatment_id):

    success, message = delete_treatment(treatment_id)

    return redirect(
        url_for("treatments", message=message, result="success" if success else "error")
    )


# DOCTOR AVAILABILITY

@app.route("/availability", methods=["GET", "POST"])
def availability():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"
    if request.method == "POST":
        success, message = add_availability(request.form)

    doctors = fetch_all("""
        SELECT doctor_id, name, specialization
        FROM doctors
        ORDER BY name
    """)

    records = get_availability()

    return render_template(
        "availability.html",
        doctors=doctors,
        availability_records=records,
        message=message,
        success=success
    )


@app.route("/availability/<int:availability_id>/delete", methods=["POST"])
def delete_availability_route(availability_id):

    success, message = delete_availability(availability_id)

    return redirect(
        url_for("availability", message=message, result="success" if success else "error")
    )


# MEDICINE INVENTORY

@app.route("/medicines", methods=["GET", "POST"])
def medicines():

    message = request.args.get("message", "")
    success = request.args.get("result") == "success"

    if request.method == "POST":
        success, message = add_medicine(request.form)

    search = request.args.get("search", "")

    medicine_records = get_medicines(search)

    return render_template(
        "medicines.html",
        medicines=medicine_records,
        search=search,
        message=message,
        success=success
    )


@app.route("/medicines/<int:medicine_id>/update", methods=["POST"])
def update_medicine_route(medicine_id):

    success, message = update_medicine(
        medicine_id, request.form
    )

    return redirect(
        url_for("medicines", message=message, result="success" if success else "error")
    )


@app.route("/medicines/<int:medicine_id>/delete", methods=["POST"])
def delete_medicine_route(medicine_id):

    success, message = delete_medicine(medicine_id)

    return redirect(
        url_for("medicines", message=message, result="success" if success else "error")
    )

# ==========================================
# ANALYTICS
# ==========================================

@app.route("/analytics")
def analytics():

    data = get_analytics()

    return render_template(
        "analytics.html",
        data=data
    )


# ==========================================
# PATIENT REPORTS
# ==========================================

@app.route("/reports")
def reports():

    patients = get_patients()
    selected_id = request.args.get("patient_id", "")
    report = None

    if selected_id:
        report = build_patient_report(selected_id)

    return render_template(
        "reports.html",
        patients=patients,
        selected_id=selected_id,
        report=report
    )


# ==========================================
# EXPORT PATIENT REPORT
# ==========================================

@app.route("/reports/export/<format>")
def export_report(format):

    patient_id = request.args.get("patient_id", "")
    report = build_patient_report(patient_id)

    if not report:
        return "Patient report not found.", 404

    buffer = BytesIO()
    filename = f"patient_report_{patient_id}"

    if format == "json":

        buffer.write(
            json.dumps(report, indent=4, default=str).encode("utf-8")
        )

        mimetype = "application/json"
        extension = "json"


    elif format == "txt":

        lines = []

        for section, content in report.items():

            lines.append(section.upper().replace("_", " "))

            if isinstance(content, dict):

                for key, value in content.items():
                    lines.append(f"{key}: {value}")

            elif isinstance(content, (list, tuple)):

                for item in content:
                    lines.append(str(item))

            else:
                lines.append(str(content))

            lines.append("")

        buffer.write("\n".join(lines).encode("utf-8"))

        mimetype = "text/plain"
        extension = "txt"

    elif format == "csv":

        import io as csv_io

        text_buffer = csv_io.StringIO()
        writer = csv.writer(text_buffer)

        sections = [
            ("Patient Information", "patient",
             ["patient_id", "name", "age", "gender",
              "phone", "blood_group", "address"]),

            ("Appointment History", "appointments",
             ["appointment_id", "doctor_name", "appointment_date",
              "appointment_time", "reason", "status"]),

            ("Medical Records", "medical_records",
             ["record_id", "diagnosis", "prescription",
              "notes", "record_date"]),

            ("Patient Visits", "visits",
             ["visit_id", "condition_name", "visit_date", "notes"]),

            ("Treatment History", "treatments",
             ["treatment_id", "treatment", "doctor",
              "status", "created_at", "completed_at"])
        ]

        for heading, key, columns in sections:

            writer.writerow([])
            writer.writerow([heading])
            writer.writerow(columns)

            content = report.get(key, [])

            if isinstance(content, dict):
                content = [content]

            for item in content:
                writer.writerow([
                    item.get(column, "")
                    for column in columns
                ])

        buffer.write(
            text_buffer.getvalue().encode("utf-8-sig")
        )

        mimetype = "text/csv"
        extension = "csv"
    elif format == "bin":

        buffer.write(
            pickle.dumps(report)
        )

        mimetype = "application/octet-stream"
        extension = "bin"
    elif format == "pdf":

        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            LongTable,
            TableStyle
        )
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.lib.enums import TA_CENTER
        from xml.sax.saxutils import escape
        from datetime import datetime

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=15 * mm,
            leftMargin=15 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontSize=19,
            textColor=colors.HexColor("#176B9B"),
            alignment=TA_CENTER,
            spaceAfter=8
        )

        heading_style = ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#176B9B"),
            spaceBefore=12,
            spaceAfter=7
        )

        cell_style = ParagraphStyle(
            "TableCell",
            parent=styles["BodyText"],
            fontSize=7,
            leading=9,
            wordWrap="CJK"
        )

        story = []

        def safe_text(value):
            return escape(str(value if value not in (None, "") else "-"))

        def make_table(headers, rows, widths):
            data = [
                [Paragraph(f"<b>{safe_text(h)}</b>", cell_style)
                 for h in headers]
            ]

            for row in rows:
                data.append([
                    Paragraph(safe_text(value), cell_style)
                    for value in row
                ])

            table = LongTable(
                data,
                colWidths=widths,
                repeatRows=1,
                hAlign="LEFT"
            )

            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#EAF2F8")),
                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.HexColor("#183B56")),
                ("GRID", (0, 0), (-1, -1), 0.4,
                 colors.HexColor("#DCE5EC")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))

            return table

        def add_section(title, key, columns, widths):
            story.append(Paragraph(title, heading_style))

            rows = [
                [item.get(column, "-") for column in columns]
                for item in report.get(key, [])
            ]

            if rows:
                story.append(make_table(columns, rows, widths))
            else:
                story.append(
                    Paragraph("No information available.", styles["BodyText"])
                )

            story.append(Spacer(1, 8))

        # Report title

        story.append(
            Paragraph("MediCore AI - Patient Report", title_style)
        )

        story.append(
            Paragraph(
                f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 12))

        # Patient information

        story.append(
            Paragraph("Patient Information", heading_style)
        )

        patient = report["patient"]

        patient_rows = [
            ["Patient ID", patient.get("patient_id", "-"),
             "Patient Name", patient.get("name", "-")],
            ["Age", patient.get("age", "-"),
             "Gender", patient.get("gender", "-")],
            ["Phone", patient.get("phone", "-"),
             "Blood Group", patient.get("blood_group", "-")],
            ["Address", patient.get("address", "-"), "", ""]
        ]

        patient_data = [
            [Paragraph(f"<b>{safe_text(v)}</b>" if i % 2 == 0
                       else safe_text(v), cell_style)
             for i, v in enumerate(row)]
            for row in patient_rows
        ]

        patient_table = Table(
            patient_data,
            colWidths=[28 * mm, 62 * mm, 28 * mm, 62 * mm]
        )

        patient_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#EAF2F8")),
            ("BACKGROUND", (2, 0), (2, -1),
             colors.HexColor("#EAF2F8")),
            ("GRID", (0, 0), (-1, -1), 0.4,
             colors.HexColor("#DCE5EC")),
            ("SPAN", (1, 3), (3, 3)),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(patient_table)
        story.append(Spacer(1, 10))

        # Appointment history

        add_section(
            "Appointment History",
            "appointments",
            [
                "appointment_id",
                "doctor_name",
                "appointment_date",
                "appointment_time",
                "reason",
                "status"
            ],
            [22 * mm, 30 * mm, 27 * mm, 22 * mm, 42 * mm, 22 * mm]
        )

        # Medical records

        add_section(
            "Medical Records",
            "medical_records",
            [
                "record_id",
                "diagnosis",
                "prescription",
                "notes",
                "record_date"
            ],
            [22 * mm, 32 * mm, 42 * mm, 45 * mm, 24 * mm]
        )

        # Patient visits

        add_section(
            "Patient Visit History",
            "visits",
            [
                "visit_id",
                "condition_name",
                "visit_date",
                "notes"
            ],
            [25 * mm, 45 * mm, 30 * mm, 65 * mm]
        )

        # Treatments

        add_section(
            "Treatment History",
            "treatments",
            [
                "treatment_id",
                "treatment",
                "doctor",
                "status",
                "created_at",
                "completed_at"
            ],
            [18 * mm, 42 * mm, 28 * mm, 24 * mm, 30 * mm, 30 * mm]
        )

        # Page footer

        def add_page_footer(canvas, doc):
            canvas.saveState()
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.HexColor("#718096"))

            canvas.drawString(
                15 * mm,
                10 * mm,
                "MediCore AI - Patient Report"
            )

            canvas.drawRightString(
                A4[0] - 15 * mm,
                10 * mm,
                f"Page {doc.page}"
            )

            canvas.restoreState()

        document.build(
            story,
            onFirstPage=add_page_footer,
            onLaterPages=add_page_footer
        )

        mimetype = "application/pdf"
        extension = "pdf"


    else:
        return "Unsupported export format.", 400

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"{filename}.{extension}",
        mimetype=mimetype
    )


# ==========================================
# HEALTH INFORMATION
# ==========================================

@app.route("/health-information", methods=["GET", "POST"])
def health_information():

    information = None
    selected_topic = ""

    if request.method == "POST":

        selected_topic = request.form.get("topic", "")

        information = get_health_information(selected_topic)

    topics = {
        "diabetes": "Diabetes",
        "dengue": "Dengue",
        "malaria": "Malaria",
        "tuberculosis": "Tuberculosis",
        "physical_activity": "Physical Activity",
        "healthy_diet": "Healthy Diet"
    }

    return render_template(
        "health_information.html",
        topics=topics,
        information=information,
        selected_topic=selected_topic
    )
# ==========================================
# SETTINGS
# ==========================================

@app.route("/settings")
def settings():

    return render_template(
        "settings.html",
        python_version=sys.version.split()[0],
        operating_system=platform.system()
    )


# Run the application
if __name__ == "__main__":
    app.run(debug=True)
