from flask import Flask, flash, redirect, render_template, request, session, url_for

from .auth import auth_headers, login_required, role_required
from .clients.api_client import APIError, appointments_api, billing_api, handle_api_error, users_api
from .config import settings

app = Flask(__name__)
app.secret_key = settings.secret_key


@app.context_processor
def inject_user():
    return {
        "current_role": session.get("role"),
        "current_username": session.get("username"),
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        try:
            data = users_api("POST", "/auth/login", json={"username": username, "password": password})
        except APIError as e:
            return render_template("login.html", error=str(e))
        session["access_token"] = data["access_token"]
        session["role"] = data.get("role")
        session["username"] = data.get("username")
        session["doctor_id"] = data.get("doctor_id")
        return redirect(url_for("index"))
    return render_template("login.html")


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
@login_required
def index():
    return render_template("index.html")


# ---------- Patients ----------
@app.get("/patients")
@role_required("admin", "doctor")
def patients():
    search = request.args.get("search", "")
    try:
        data = users_api("GET", "/patients", params={"search": search}, headers=auth_headers())
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить пациентов")
        data = []
    return render_template("patients.html", patients=data, search=search)


@app.route("/patients/add", methods=["GET", "POST"])
@role_required("admin", "doctor")
def add_patient():
    if request.method == "POST":
        payload = {
            "full_name": request.form["full_name"],
            "phone": request.form["phone"],
            "email": request.form["email"],
        }
        try:
            users_api("POST", "/patients", json=payload, headers=auth_headers())
            flash("Пациент добавлен", "success")
            return redirect(url_for("patients"))
        except APIError as e:
            handle_api_error(e, "Не удалось добавить пациента")
    return render_template("add_patient.html")


@app.post("/patients/delete/<int:patient_id>")
@role_required("admin")
def delete_patient(patient_id):
    try:
        users_api("DELETE", f"/patients/{patient_id}", headers=auth_headers())
        flash("Пациент удалён", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось удалить пациента")
    return redirect(url_for("patients"))


# ---------- Doctors ----------
@app.get("/doctors")
@login_required
def doctors():
    try:
        data = users_api("GET", "/doctors", headers=auth_headers())
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить врачей")
        data = []
    return render_template("doctors.html", doctors=data)


@app.route("/doctors/add", methods=["GET", "POST"])
@role_required("admin")
def add_doctor():
    if request.method == "POST":
        payload = {
            "full_name": request.form["full_name"],
            "specialty": request.form["specialty"],
            "phone": request.form["phone"],
            "email": request.form["email"],
            "hire_date": request.form["hire_date"],
        }
        try:
            users_api("POST", "/doctors", json=payload, headers=auth_headers())
            flash("Врач добавлен", "success")
            return redirect(url_for("doctors"))
        except APIError as e:
            handle_api_error(e, "Не удалось добавить врача")
    return render_template("add_doctor.html")


@app.post("/doctors/delete/<int:doctor_id>")
@role_required("admin")
def delete_doctor(doctor_id):
    try:
        users_api("DELETE", f"/doctors/{doctor_id}", headers=auth_headers())
        flash("Врач удалён", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось удалить врача")
    return redirect(url_for("doctors"))


# ---------- Services ----------
@app.get("/services")
@login_required
def services():
    try:
        data = billing_api("GET", "/services", headers=auth_headers())
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить услуги")
        data = []
    return render_template("services.html", services=data)


@app.route("/services/add", methods=["GET", "POST"])
@role_required("admin")
def add_service():
    if request.method == "POST":
        payload = {
            "name": request.form["name"],
            "category": request.form["category"],
            "base_price": float(request.form["base_price"]),
        }
        try:
            billing_api("POST", "/services", json=payload, headers=auth_headers())
            flash("Услуга добавлена", "success")
            return redirect(url_for("services"))
        except APIError as e:
            handle_api_error(e, "Не удалось добавить услугу")
    return render_template("add_service.html")


@app.post("/services/delete/<int:service_id>")
@role_required("admin")
def delete_service(service_id):
    try:
        billing_api("DELETE", f"/services/{service_id}", headers=auth_headers())
        flash("Услуга удалена", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось удалить услугу")
    return redirect(url_for("services"))


# ---------- Appointments ----------
@app.get("/appointments")
@role_required("admin", "doctor")
def appointments():
    try:
        data = appointments_api("GET", "/appointments", headers=auth_headers())
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить записи")
        data = []
    return render_template("appointments.html", appointments=data)


@app.route("/appointments/add", methods=["GET", "POST"])
@role_required("admin", "doctor")
def add_appointment():
    headers = auth_headers()
    try:
        patients_data = users_api("GET", "/patients", headers=headers)
        doctors_data = users_api("GET", "/doctors", headers=headers)
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить справочники")
        patients_data, doctors_data = [], []

    if request.method == "POST":
        payload = {
            "patient_id": int(request.form["patient_id"]),
            "doctor_id": int(request.form["doctor_id"]),
            "appointment_date": request.form["appointment_date"],
            "appointment_time": request.form["appointment_time"],
        }
        try:
            appointments_api("POST", "/appointments", json=payload, headers=headers)
            flash("Запись создана", "success")
            return redirect(url_for("appointments"))
        except APIError as e:
            handle_api_error(e, "Не удалось создать запись")
    return render_template("add_appointment.html", patients=patients_data, doctors=doctors_data)


@app.post("/appointments/<int:appointment_id>/status")
@role_required("admin", "doctor")
def update_appointment_status(appointment_id):
    status = request.form.get("status", "scheduled")
    try:
        appointments_api("PATCH", f"/appointments/{appointment_id}/status", json={"status": status}, headers=auth_headers())
        flash("Статус обновлён", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось обновить статус")
    return redirect(url_for("appointments"))


@app.post("/appointments/delete/<int:appointment_id>")
@role_required("admin")
def delete_appointment(appointment_id):
    try:
        appointments_api("DELETE", f"/appointments/{appointment_id}", headers=auth_headers())
        flash("Запись удалена", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось удалить запись")
    return redirect(url_for("appointments"))


# ---------- Treatments ----------
@app.get("/treatments")
@login_required
def treatments():
    try:
        data = billing_api("GET", "/treatments", headers=auth_headers())
        # enrich with appointment info from appointments service for display
        appts = appointments_api("GET", "/appointments", headers=auth_headers())
        appt_map = {a["id"]: a for a in appts}
        for t in data:
            a = appt_map.get(t.get("appointment_id"))
            if a:
                t["appointment_date"] = a.get("appointment_date")
                t["patient_name"] = a.get("patient_name")
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить лечения")
        data = []
    return render_template("treatments.html", treatments=data)


@app.route("/treatments/add", methods=["GET", "POST"])
@role_required("admin", "doctor")
def add_treatment():
    headers = auth_headers()
    try:
        appts = appointments_api("GET", "/appointments", headers=headers)
        svcs = billing_api("GET", "/services", headers=headers)
    except APIError as e:
        handle_api_error(e, "Не удалось загрузить справочники")
        appts, svcs = [], []
    if request.method == "POST":
        payload = {
            "appointment_id": int(request.form["appointment_id"]),
            "service_id": int(request.form["service_id"]),
            "quantity": int(request.form["quantity"]),
            "final_price": float(request.form["final_price"]),
        }
        try:
            billing_api("POST", "/treatments", json=payload, headers=headers)
            flash("Лечение добавлено", "success")
            return redirect(url_for("treatments"))
        except APIError as e:
            handle_api_error(e, "Не удалось добавить лечение")
    return render_template("add_treatment.html", appointments=appts, services=svcs)


@app.post("/treatments/delete/<int:treatment_id>")
@role_required("admin")
def delete_treatment(treatment_id):
    try:
        billing_api("DELETE", f"/treatments/{treatment_id}", headers=auth_headers())
        flash("Лечение удалено", "success")
    except APIError as e:
        handle_api_error(e, "Не удалось удалить лечение")
    return redirect(url_for("treatments"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
