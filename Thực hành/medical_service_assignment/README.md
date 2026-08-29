# Medical Service System - Python + MySQL

This is a console-based solution for the assignment. It does **not require a frontend**.

## Files

- `database.sql` - creates the `medical_service` database and 3 required tables.
- `config.py` - MySQL connection settings.
- `medical_service.py` - main Python program and all required functions.
- `requirements.txt` - Python dependency.

## 1. Create the database

Open MySQL/phpMyAdmin and run `database.sql`.

The database will contain:

- `patients`
- `doctors`
- `appointments`

## 2. Configure MySQL

Open `config.py` and change:

```python
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "medical_service"
DB_PORT = 3306
```

For XAMPP's default MySQL setup, `root` with an empty password is commonly used, but use your actual MySQL credentials if different.

## 3. Install the Python package

In the project folder:

```bash
pip install -r requirements.txt
```

Or:

```bash
python -m pip install mysql-connector-python
```

## 4. Run the program

```bash
python medical_service.py
```

The program will:

1. Connect to MySQL.
2. Ask for 3 patients.
3. Ask for 5 doctors.
4. Ask for 3 appointments.
5. Display the appointment report.
6. Display appointments scheduled for today's date.

## Date formats

Patient birthday:

```text
YYYY-MM-DD
```

Example:

```text
2010-05-20
```

Appointment date/time:

```text
YYYY-MM-DD HH:MM:SS
```

Example for an appointment today:

```text
2026-08-29 14:30:00
```

The "today" query uses MySQL `CURDATE()`, so it automatically checks the current database date.

## Assignment requirement mapping

| Requirement | Function |
|---|---|
| Connection to database | `connect_db()` |
| Add 3 patients | `add_patients()` |
| Add 5 doctors | `add_doctors()` |
| Add 3 appointments | `add_appointments()` |
| Make appointment report | `make_report()` |
| Get appointments today | `get_appointments_today()` |
