from functools import wraps

import psycopg2
from flask import Flask, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "Fidther777"


def get_db():
    return psycopg2.connect(
        dbname="stomatologia", user="postgres", password="Fidther777", host="localhost"
    )


def role_required(allowed_roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if "role" not in session:
                return redirect(url_for("login"))
            if session["role"] not in allowed_roles:
                return "Доступ запрещён", 403
            return func(*args, **kwargs)

        return wrapper

    return decorator


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login = request.form["login"]
        password = request.form["password"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, role, doctor_id FROM users WHERE login = %s AND password = %s;",
            (login, password),
        )
        user = cur.fetchone()
        cur.close()
        conn.close()
        if user:
            session["user_id"] = user[0]
            session["role"] = user[1]
            session["doctor_id"] = user[2]
            return redirect(url_for("index"))
        else:
            return render_template("login.html", error="Неверный логин или пароль")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/patients")
@role_required(["admin", "doctor"])
def patients():
    search = request.args.get("search", "")
    conn = get_db()
    cur = conn.cursor()
    if search:
        cur.execute(
            """ SELECT id, fullname, phone, email, registrationdate FROM patients WHERE  LOWER(fullname) LIKE LOWER(%s)
            ORDER BY id;
        """,
            (f"%{search}%",),
        )
    else:
        cur.execute(
            "SELECT id, fullname, phone, email, registrationdate FROM patients ORDER BY id;"
        )
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("patients.html", patients=data, search=search)


@app.route("/appointments")
@role_required(["admin", "doctor"])
def appointments():
    conn = get_db()
    cur = conn.cursor()
    if session["role"] == "doctor":
        doctor_id = session["doctor_id"]
        cur.execute(
            """SELECT a.id, a.appointmentdate, a.appointmenttime, 
               p.fullname AS patient, d.fullname AS doctor, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.doctor_id = %s
        ORDER BY a.appointmentdate DESC;
        """,
            (doctor_id,),
        )
    else:
        cur.execute("""SELECT a.id, a.appointmentdate, a.appointmenttime, 
               p.fullname AS patient, d.fullname AS doctor, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        ORDER BY a.appointmentdate DESC;
        """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("appointments.html", appointments=data)


@app.route("/doctors")
def doctors():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, fullname, specialty, phone, email, hiredate FROM doctors;")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("doctors.html", doctors=data)


@app.route("/services")
def services():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name, category, baseprice FROM services;")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("services.html", services=data)


@app.route("/treatments")
def treatments():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT t.appointment_id, a.appointmentdate, p.fullname AS patient, 
               s.name AS service, t.quantity, t.finalprice
        FROM treatments t
        JOIN appointments a ON t.appointment_id = a.id
        JOIN patients p ON a.patient_id = p.id
        JOIN services s ON t.service_id = s.id
        ORDER BY a.appointmentdate DESC;
    """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("treatments.html", treatments=data)


@app.route("/patients/add", methods=["GET", "POST"])
def add_patient():
    if request.method == "POST":
        name = request.form["fullname"]
        phone = request.form["phone"]
        email = request.form["email"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO patients (fullname, phone, email, registrationdate) VALUES (%s, %s, %s, CURRENT_DATE);",
            (name, phone, email),
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("patients"))
    return render_template("add_patient.html")


@app.route("/doctors/add", methods=["GET", "POST"])
def add_doctor():
    if request.method == "POST":
        name = request.form["fullname"]
        specialty = request.form["specialty"]
        phone = request.form["phone"]
        email = request.form["email"]
        hiredate = request.form["hiredate"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO doctors (fullname, specialty, phone, email, hiredate) VALUES (%s, %s, %s, %s, %s);",
            (name, specialty, phone, email, hiredate),
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("doctors"))
    return render_template("add_doctor.html")


@app.route("/services/add", methods=["GET", "POST"])
def add_service():
    if request.method == "POST":
        name = request.form["name"]
        category = request.form["category"]
        price = request.form["baseprice"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO services (name, category, baseprice) VALUES (%s, %s, %s);",
            (name, category, price),
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("services"))
    return render_template("add_service.html")


@app.route("/appointments/add", methods=["GET", "POST"])
def add_appointment():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, fullname FROM patients ORDER BY fullname;")
    patients = cur.fetchall()
    cur.execute("SELECT id, fullname FROM doctors ORDER BY fullname;")
    doctors = cur.fetchall()
    cur.close()

    if request.method == "POST":
        patient_id = request.form["patient_id"]
        doctor_id = request.form["doctor_id"]
        date = request.form["date"]
        time = request.form["time"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO appointments (appointmentdate, appointmenttime, patient_id, doctor_id, status) VALUES (%s, %s, %s, %s, 'scheduled');",
            (date, time, patient_id, doctor_id),
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("appointments"))
    return render_template("add_appointment.html", patients=patients, doctors=doctors)


@app.route("/treatments/add", methods=["GET", "POST"])
def add_treatment():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, p.fullname, a.appointmentdate 
        FROM appointments a 
        JOIN patients p ON a.patient_id = p.id 
        WHERE a.status = 'completed'
        ORDER BY a.appointmentdate DESC;
    """)
    appointments = cur.fetchall()
    cur.execute("SELECT id, name FROM services ORDER BY name;")
    services = cur.fetchall()
    cur.close()

    if request.method == "POST":
        appointment_id = request.form["appointment_id"]
        service_id = request.form["service_id"]
        quantity = request.form["quantity"]
        finalprice = request.form["finalprice"]
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO treatments (appointment_id, service_id, quantity, finalprice) VALUES (%s, %s, %s, %s);",
            (appointment_id, service_id, quantity, finalprice),
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for("treatments"))

    return render_template(
        "add_treatment.html", appointments=appointments, services=services
    )


@app.route("/patients/delete/<int:id>")
def delete_patient(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM patients WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("patients"))


@app.route("/doctors/delete/<int:id>")
def delete_doctor(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM doctors WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("doctors"))


@app.route("/services/delete/<int:id>")
def delete_service(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM services WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("services"))


@app.route("/appointments/delete/<int:id>")
def delete_appointment(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("appointments"))


@app.route("/treatments/delete/<int:appointment_id>/<int:service_id>")
def delete_treatment(appointment_id, service_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM treatments WHERE appointment_id = %s AND service_id = %s;",
        (appointment_id, service_id),
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("treatments"))


@app.route("/appointments/complete/<int:id>")
def complete_appointment(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET status = 'completed' WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("appointments"))


@app.route("/appointments/cancel/<int:id>")
def cancel_appointment(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET status = 'cancelled' WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("appointments"))


@app.route("/appointments/reset/<int:id>")
def reset_appointment(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET status = 'scheduled' WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("appointments"))


if __name__ == "__main__":
    app.run(debug=True)
