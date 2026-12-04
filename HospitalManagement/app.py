
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_wtf.csrf import CSRFProtect
from database import init_db, get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

app = Flask(__name__)

# Development only. Set a private environment variable before deployment.
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("FLASK_SECRET_KEY environment variable is not set.")

CSRFProtect(app)

def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return wrapped_view


init_db()

@app.route("/")
def home():
    return redirect(url_for("patients"))



@app.route("/patients")
@login_required
def patients():
    search = request.args.get("search", "").strip()     

    connection = get_db_connection()

    if search:
        patient_list = connection.execute(
            """
            SELECT * FROM patients
            WHERE full_name LIKE ? OR phone LIKE ?
            ORDER BY patient_id DESC
            """,
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        patient_list = connection.execute(
            "SELECT * FROM patients ORDER BY patient_id DESC"
        ).fetchall()

    connection.close()

    return render_template(
        "patients.html",
        patients=patient_list,
        search=search
    )



@app.route("/patients/add", methods=["GET", "POST"])
@login_required
def add_patient():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        age_text = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not all([full_name, age_text, gender, phone, address]):
            flash("Please fill in all fields.", "danger")
            return render_template("add_patient.html")

        try:
            age = int(age_text)
            if not 0 <= age <= 130:
                raise ValueError
        except ValueError:
            flash("Please enter a valid age between 0 and 130.", "danger")
            return render_template("add_patient.html")

        if gender not in ("Male", "Female", "Other"):
            flash("Please select a valid gender.", "danger")
            return render_template("add_patient.html")

        if len(phone) > 20 or len(phone) < 7:
            flash("Please enter a valid phone number.", "danger")
            return render_template("add_patient.html")

        connection = get_db_connection()

        connection.execute(
            """
            INSERT INTO patients
                (full_name, age, gender, phone, address)
            VALUES (?, ?, ?, ?, ?)
            """,
            (full_name, age, gender, phone, address)
        )

        connection.commit()
        connection.close()

        flash("Patient registered successfully!", "success")
        return redirect(url_for("patients"))

    return render_template("add_patient.html")


@app.route("/patients/edit/<int:patient_id>", methods=["GET", "POST"])
@login_required
def edit_patient(patient_id):
    connection = get_db_connection()

    patient = connection.execute(
        "SELECT * FROM patients WHERE patient_id = ?",
        (patient_id,)
    ).fetchone()

    if patient is None:
        connection.close()
        flash("Patient not found.", "danger")
        return redirect(url_for("patients"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        age_text = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not all([full_name, age_text, gender, phone, address]):
            flash("Please fill in all fields.", "danger")
            connection.close()
            return render_template(
                "edit_patient.html", patient=patient
            )

        try:
            age = int(age_text)
            if not 0 <= age <= 130:
                raise ValueError
        except ValueError:
            flash("Enter a valid age between 0 and 130.", "danger")
            connection.close()
            return render_template(
                "edit_patient.html", patient=patient
            )

        if gender not in ("Male", "Female", "Other"):
            flash("Please select a valid gender.", "danger")
            connection.close()
            return render_template(
                "edit_patient.html", patient=patient
            )

        if not 7 <= len(phone) <= 20:
            flash("Enter a valid phone number.", "danger")
            connection.close()
            return render_template(
                "edit_patient.html", patient=patient
            )

        if len(full_name) > 120 or len(address) > 300:
            flash("Name or address is too long.", "danger")
            connection.close()
            return render_template(
                "edit_patient.html", patient=patient
            )

        connection.execute(
            """
            UPDATE patients
            SET full_name = ?, age = ?, gender = ?,
                phone = ?, address = ?
            WHERE patient_id = ?
            """,
            (full_name, age, gender, phone, address, patient_id)
        )

        connection.commit()
        connection.close()

        flash("Patient updated successfully!", "success")
        return redirect(url_for("patients"))

    connection.close()
    return render_template("edit_patient.html", patient=patient)


@app.route("/patients/delete/<int:patient_id>", methods=["POST"])
@login_required
def delete_patient(patient_id):
    connection = get_db_connection()

    patient = connection.execute(
        "SELECT patient_id FROM patients WHERE patient_id = ?",
        (patient_id,)
    ).fetchone()

    if patient is None:
        connection.close()
        flash("Patient not found.", "danger")
        return redirect(url_for("patients"))

    connection.execute(
        "DELETE FROM patients WHERE patient_id = ?",
        (patient_id,)
    )

    connection.commit()
    connection.close()

    flash("Patient deleted successfully.", "success")
    return redirect(url_for("patients"))


@app.route("/doctors")
@login_required
def doctors():
    search = request.args.get("search", "").strip()

    connection = get_db_connection()

    if search:
        doctor_list = connection.execute(
            """
            SELECT * FROM doctors
            WHERE full_name LIKE ? OR specialization LIKE ?
            ORDER BY doctor_id DESC
            """,
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        doctor_list = connection.execute(
            "SELECT * FROM doctors ORDER BY doctor_id DESC"
        ).fetchall()

    connection.close()

    return render_template(
        "doctors.html",
        doctors=doctor_list,
        search=search
    )

@app.route("/doctors/add", methods=["GET", "POST"])
@login_required
def add_doctor():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        specialization = request.form.get("specialization", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        fee_text = request.form.get("consultation_fee", "").strip()

        if not all([full_name, specialization, phone, email, fee_text]):
            flash("Please fill in all fields.", "danger")
            return render_template("add_doctor.html")

        if len(full_name) > 120 or len(specialization) > 100:
            flash("Name or specialization is too long.", "danger")
            return render_template("add_doctor.html")

        if len(phone) < 7 or len(phone) > 20:
            flash("Please enter a valid phone number.", "danger")
            return render_template("add_doctor.html")

        if len(email) > 254 or "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid email address.", "danger")
            return render_template("add_doctor.html")

        try:
            fee = float(fee_text)
            if not 0 <= fee <= 10000000:
                raise ValueError
        except ValueError:
            flash("Enter a valid, non-negative consultation fee.", "danger")
            return render_template("add_doctor.html")

        connection = get_db_connection()
        connection.execute(
            """
            INSERT INTO doctors
                (full_name, specialization, phone, email, consultation_fee)
            VALUES (?, ?, ?, ?, ?)
            """,
            (full_name, specialization, phone, email, fee)
        )
        connection.commit()
        connection.close()

        flash("Doctor registered successfully!", "success")
        return redirect(url_for("doctors"))

    return render_template("add_doctor.html")


@app.route("/doctors/edit/<int:doctor_id>", methods=["GET", "POST"])
@login_required
def edit_doctor(doctor_id):
    connection = get_db_connection()
    doctor = connection.execute(
        "SELECT * FROM doctors WHERE doctor_id = ?",
        (doctor_id,)
    ).fetchone()

    if doctor is None:
        connection.close()
        flash("Doctor not found.", "danger")
        return redirect(url_for("doctors"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        specialization = request.form.get("specialization", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        fee_text = request.form.get("consultation_fee", "").strip()

        errors = []

        if not full_name or not specialization or not phone or not email or not fee_text:
            errors.append("All fields are required.")

        try:
            consultation_fee = float(fee_text)
            if consultation_fee < 0 or consultation_fee > 10_000_000:
                errors.append("Consultation fee must be between 0 and 10,000,000.")
        except ValueError:
            consultation_fee = None
            errors.append("Enter a valid consultation fee.")

        if len(full_name) > 120:
            errors.append("Doctor name must be 120 characters or fewer.")

        if len(specialization) > 100:
            errors.append("Specialization must be 100 characters or fewer.")

        if not (7 <= len(phone) <= 20):
            errors.append("Phone number must contain 7–20 characters.")

        if "@" not in email or "." not in email.split("@")[-1]:
            errors.append("Enter a valid email address.")

        if errors:
            connection.close()
            for error in errors:
                flash(error, "danger")
            return render_template("edit_doctor.html", doctor=doctor)

        connection.execute(
            """
            UPDATE doctors
            SET full_name = ?, specialization = ?, phone = ?,
                email = ?, consultation_fee = ?
            WHERE doctor_id = ?
            """,
            (
                full_name,
                specialization,
                phone,
                email,
                consultation_fee,
                doctor_id
            )
        )
        connection.commit()
        connection.close()

        flash("Doctor details updated successfully.", "success")
        return redirect(url_for("doctors"))

    connection.close()
    return render_template("edit_doctor.html", doctor=doctor)


@app.route("/doctors/delete/<int:doctor_id>", methods=["POST"])
@login_required
def delete_doctor(doctor_id):
    connection = get_db_connection()

    doctor = connection.execute(
        "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
        (doctor_id,)
    ).fetchone()

    if doctor is None:
        connection.close()
        flash("Doctor not found.", "danger")
        return redirect(url_for("doctors"))

    connection.execute(
        "DELETE FROM doctors WHERE doctor_id = ?",
        (doctor_id,)
    )

    connection.commit()
    connection.close()

    flash("Doctor deleted successfully.", "success")
    return redirect(url_for("doctors"))


@app.route("/appointments")
@login_required
def appointments():
    connection = get_db_connection()

    appointment_list = connection.execute("""
        SELECT
            a.appointment_id,
            a.appointment_date,
            a.appointment_time,
            a.reason,
            a.status,
            p.full_name AS patient_name,
            d.full_name AS doctor_name,
            d.specialization
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        JOIN doctors d ON a.doctor_id = d.doctor_id
        ORDER BY a.appointment_date DESC,
                 a.appointment_time DESC
    """).fetchall()

    connection.close()

    return render_template(
        "appointments.html",
        appointments=appointment_list
    )


@app.route("/appointments/add", methods=["GET", "POST"])
@login_required
def add_appointment():
    connection = get_db_connection()

    patients = connection.execute("""
        SELECT patient_id, full_name
        FROM patients
        ORDER BY full_name
    """).fetchall()

    doctors = connection.execute("""
        SELECT doctor_id, full_name, specialization
        FROM doctors
        ORDER BY full_name
    """).fetchall()

    if request.method == "POST":
        patient_id = request.form.get("patient_id", "").strip()
        doctor_id = request.form.get("doctor_id", "").strip()
        appointment_date = request.form.get(
            "appointment_date", ""
        ).strip()
        appointment_time = request.form.get(
            "appointment_time", ""
        ).strip()
        reason = request.form.get("reason", "").strip()

        errors = []

        if not all([
            patient_id, doctor_id,
            appointment_date, appointment_time, reason
        ]):
            errors.append("All fields are required.")

        patient = None
        doctor = None

        if patient_id.isdigit():
            patient = connection.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (int(patient_id),)
            ).fetchone()
        else:
            errors.append("Select a valid patient.")

        if patient_id.isdigit() and patient is None:
            errors.append("Selected patient does not exist.")

        if doctor_id.isdigit():
            doctor = connection.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (int(doctor_id),)
            ).fetchone()
        else:
            errors.append("Select a valid doctor.")

        if doctor_id.isdigit() and doctor is None:
            errors.append("Selected doctor does not exist.")

        from datetime import date, time

        try:
            date.fromisoformat(appointment_date)
        except ValueError:
            errors.append("Enter a valid appointment date.")

        try:
            time.fromisoformat(appointment_time)
        except ValueError:
            errors.append("Enter a valid appointment time.")

        if len(reason) > 500:
            errors.append("Reason must be 500 characters or fewer.")

        if errors:
            connection.close()

            for error in errors:
                flash(error, "danger")

            return render_template(
                "add_appointment.html",
                patients=patients,
                doctors=doctors
            )

        connection.execute("""
            INSERT INTO appointments (
                patient_id,
                doctor_id,
                appointment_date,
                appointment_time,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            int(patient_id),
            int(doctor_id),
            appointment_date,
            appointment_time,
            reason
        ))

        connection.commit()
        connection.close()

        flash("Appointment scheduled successfully.", "success")
        return redirect(url_for("appointments"))

    connection.close()

    return render_template(
        "add_appointment.html",
        patients=patients,
        doctors=doctors
    )

@app.route("/appointments/edit/<int:appointment_id>", methods=["GET", "POST"])
@login_required
def edit_appointment(appointment_id):
    connection = get_db_connection()

    appointment = connection.execute(
        "SELECT * FROM appointments WHERE appointment_id = ?",
        (appointment_id,)
    ).fetchone()

    if appointment is None:
        connection.close()
        flash("Appointment not found.", "danger")
        return redirect(url_for("appointments"))

    patients = connection.execute("""
        SELECT patient_id, full_name
        FROM patients
        ORDER BY full_name
    """).fetchall()

    doctors = connection.execute("""
        SELECT doctor_id, full_name, specialization
        FROM doctors
        ORDER BY full_name
    """).fetchall()

    if request.method == "POST":
        patient_id = request.form.get("patient_id", "").strip()
        doctor_id = request.form.get("doctor_id", "").strip()
        appointment_date = request.form.get("appointment_date", "").strip()
        appointment_time = request.form.get("appointment_time", "").strip()
        reason = request.form.get("reason", "").strip()
        status = request.form.get("status", "").strip()

        errors = []

        if not all([
            patient_id, doctor_id, appointment_date,
            appointment_time, reason, status
        ]):
            errors.append("All fields are required.")

        if not patient_id.isdigit():
            errors.append("Select a valid patient.")
        else:
            patient_exists = connection.execute(
                "SELECT patient_id FROM patients WHERE patient_id = ?",
                (int(patient_id),)
            ).fetchone()
            if patient_exists is None:
                errors.append("Selected patient does not exist.")

        if not doctor_id.isdigit():
            errors.append("Select a valid doctor.")
        else:
            doctor_exists = connection.execute(
                "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
                (int(doctor_id),)
            ).fetchone()
            if doctor_exists is None:
                errors.append("Selected doctor does not exist.")

        from datetime import date, time

        try:
            date.fromisoformat(appointment_date)
        except ValueError:
            errors.append("Enter a valid appointment date.")

        try:
            time.fromisoformat(appointment_time)
        except ValueError:
            errors.append("Enter a valid appointment time.")

        if len(reason) > 500:
            errors.append("Reason must be 500 characters or fewer.")

        if status not in ("Scheduled", "Completed", "Cancelled"):
            errors.append("Select a valid appointment status.")

        if errors:
            connection.close()
            for error in errors:
                flash(error, "danger")

            return render_template(
                "edit_appointment.html",
                appointment=request.form,
                patients=patients,
                doctors=doctors
            )

        connection.execute("""
            UPDATE appointments
            SET patient_id = ?,
                doctor_id = ?,
                appointment_date = ?,
                appointment_time = ?,
                reason = ?,
                status = ?
            WHERE appointment_id = ?
        """, (
            int(patient_id),
            int(doctor_id),
            appointment_date,
            appointment_time,
            reason,
            status,
            appointment_id
        ))

        connection.commit()
        connection.close()

        flash("Appointment updated successfully.", "success")
        return redirect(url_for("appointments"))

    connection.close()

    return render_template(
        "edit_appointment.html",
        appointment=appointment,
        patients=patients,
        doctors=doctors
    )


@app.route("/appointments/delete/<int:appointment_id>", methods=["POST"])
@login_required
def delete_appointment(appointment_id):
    connection = get_db_connection()

    appointment = connection.execute(
        "SELECT appointment_id FROM appointments WHERE appointment_id = ?",
        (appointment_id,)
    ).fetchone()

    if appointment is None:
        connection.close()
        flash("Appointment not found.", "danger")
        return redirect(url_for("appointments"))

    connection.execute(
        "DELETE FROM appointments WHERE appointment_id = ?",
        (appointment_id,)
    )

    connection.commit()
    connection.close()

    flash("Appointment deleted successfully.", "success")/lo
    return redirect(url_for("appointments"))


@app.route("/dashboard")
@login_required
def dashboard():
    connection = get_db_connection()

    total_patients = connection.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    total_doctors = connection.execute(
        "SELECT COUNT(*) FROM doctors"
    ).fetchone()[0]

    total_appointments = connection.execute(
        "SELECT COUNT(*) FROM appointments"
    ).fetchone()[0]

    scheduled_appointments = connection.execute(
        "SELECT COUNT(*) FROM appointments WHERE status = ?",
        ("Scheduled",)
    ).fetchone()[0]

    completed_appointments = connection.execute(
        "SELECT COUNT(*) FROM appointments WHERE status = ?",
        ("Completed",)
    ).fetchone()[0]

    cancelled_appointments = connection.execute(
        "SELECT COUNT(*) FROM appointments WHERE status = ?",
        ("Cancelled",)
    ).fetchone()[0]

    connection.close()

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        scheduled_appointments=scheduled_appointments,
        completed_appointments=completed_appointments,
        cancelled_appointments=cancelled_appointments
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute(
            """
            SELECT user_id, username, password_hash, role
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            flash("Welcome back, administrator.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))











if __name__ == "__main__":
    app.run(debug=True)
