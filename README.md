# Employee Directory (Flask)

A Flask rebuild of the "Employee Directory" app used in AWS Cloud Technical
Essentials — same architecture as the course's version (RDS MySQL for
employee records, S3 for photos), just written in Python/Flask instead of
PHP so you can see exactly what's happening.

## Features
- List / search / filter employees by name or department
- Add, edit, delete employees
- Upload a photo per employee, stored in S3
- `GET /health` — for use as an ALB/target-group health check later in the course

## Prerequisites
Before running this app you need the AWS resources the course has you create:
- An RDS MySQL instance (with an empty database created, e.g. `employee_directory`)
- An S3 bucket for photos (public-read, since photos are served via public bucket URLs)
- AWS credentials available to boto3 — run `aws configure`, or export
  `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`, or (on EC2) an instance role
  with S3 access. Credentials are intentionally **not** stored in `.env`.
- Your local machine's IP allowed in the RDS security group's inbound rules,
  if connecting from outside AWS.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env with your real RDS host/credentials and S3 bucket name
```

## Run

```bash
python app.py
```

The `employee` table is created automatically on first run (`db.create_all()`).
Visit http://localhost:5000 — or on EC2, http://<instance-public-ip>:5000.

Check the health endpoint:
```bash
curl http://localhost:5000/health
```
