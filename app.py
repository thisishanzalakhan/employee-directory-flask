import uuid

import boto3
from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from werkzeug.utils import secure_filename

from config import Config

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

s3_client = boto3.client("s3", region_name=app.config["AWS_REGION"])


class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(80), nullable=False)
    phone_extension = db.Column(db.String(20))
    photo_url = db.Column(db.String(500))


def upload_photo_to_s3(file_storage):
    if not file_storage or not file_storage.filename:
        return None

    key = f"{uuid.uuid4()}_{secure_filename(file_storage.filename)}"
    s3_client.upload_fileobj(
        file_storage,
        app.config["S3_BUCKET_NAME"],
        key,
        ExtraArgs={"ContentType": file_storage.mimetype, "ACL": "public-read"},
    )
    return f"https://{app.config['S3_BUCKET_NAME']}.s3.{app.config['AWS_REGION']}.amazonaws.com/{key}"


@app.route("/health")
def health():
    return "OK", 200


@app.route("/")
def index():
    query = Employee.query
    q = request.args.get("q", "").strip()
    department = request.args.get("department", "").strip()

    if q:
        query = query.filter(
            or_(Employee.full_name.ilike(f"%{q}%"), Employee.department.ilike(f"%{q}%"))
        )
    if department:
        query = query.filter(Employee.department.ilike(f"%{department}%"))

    employees = query.order_by(Employee.full_name).all()
    return render_template("index.html", employees=employees, q=q, department=department)


@app.route("/employees/new", methods=["GET", "POST"])
def new_employee():
    if request.method == "POST":
        photo_url = upload_photo_to_s3(request.files.get("photo"))
        employee = Employee(
            full_name=request.form["full_name"],
            department=request.form["department"],
            phone_extension=request.form.get("phone_extension"),
            photo_url=photo_url,
        )
        db.session.add(employee)
        db.session.commit()
        return redirect(url_for("index"))

    return render_template("employee_form.html", employee=None)


@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
def edit_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)

    if request.method == "POST":
        employee.full_name = request.form["full_name"]
        employee.department = request.form["department"]
        employee.phone_extension = request.form.get("phone_extension")

        new_photo_url = upload_photo_to_s3(request.files.get("photo"))
        if new_photo_url:
            employee.photo_url = new_photo_url

        db.session.commit()
        return redirect(url_for("index"))

    return render_template("employee_form.html", employee=employee)


@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    db.session.delete(employee)
    db.session.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=app.config["PORT"], debug=True)
