import mysql.connector
from mysql.connector import Error
from datetime import datetime

from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT


def connect_db():
    """Connect to the medical_service MySQL database."""
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            port=DB_PORT
        )

        if connection.is_connected():
            print("Connected to MySQL database.")
            return connection

    except Error as e:
        print(f"Database connection error: {e}")

    return None


def add_patients(connection):
    """Read 3 patients from the keyboard and insert them into the database."""
    sql = """
        INSERT INTO patients
        (full_name, date_of_birth, gender, address, phone_number, email)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor = connection.cursor()

    for i in range(3):
        print(f"\n--- Patient {i + 1} ---")
        full_name = input("Full name: ").strip()
        date_of_birth = input("Date of birth (YYYY-MM-DD): ").strip()
        gender = input("Gender: ").strip()
        address = input("Address: ").strip()
        phone_number = input("Phone number: ").strip()
        email = input("Email: ").strip()

        try:
            cursor.execute(
                sql,
                (
                    full_name,
                    date_of_birth,
                    gender,
                    address,
                    phone_number,
                    email
                )
            )
            connection.commit()
            print("Patient added successfully.")

        except Error as e:
            connection.rollback()
            print(f"Could not add patient: {e}")

    cursor.close()


def add_doctors(connection):
    """Read 5 doctors from the keyboard and insert them into the database."""
    sql = """
        INSERT INTO doctors
        (full_name, specialization, phone_number, email, years_of_experience)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor = connection.cursor()

    for i in range(5):
        print(f"\n--- Doctor {i + 1} ---")
        full_name = input("Full name: ").strip()
        specialization = input("Specialization: ").strip()
        phone_number = input("Phone number: ").strip()
        email = input("Email: ").strip()
        years = int(input("Years of experience: "))

        try:
            cursor.execute(
                sql,
                (
                    full_name,
                    specialization,
                    phone_number,
                    email,
                    years
                )
            )
            connection.commit()
            print("Doctor added successfully.")

        except (Error, ValueError) as e:
            connection.rollback()
            print(f"Could not add doctor: {e}")

    cursor.close()


def show_patients(connection):
    """Display patients and return their IDs."""
    cursor = connection.cursor()
    cursor.execute("""
        SELECT patient_id, full_name, date_of_birth, gender, address
        FROM patients
        ORDER BY patient_id
    """)

    rows = cursor.fetchall()

    print("\nAvailable patients:")
    print("-" * 75)
    for row in rows:
        print(
            f"ID: {row[0]} | Name: {row[1]} | DOB: {row[2]} | "
            f"Gender: {row[3]} | Address: {row[4]}"
        )

    cursor.close()
    return rows


def show_doctors(connection):
    """Display doctors and return their IDs."""
    cursor = connection.cursor()
    cursor.execute("""
        SELECT doctor_id, full_name, specialization
        FROM doctors
        ORDER BY doctor_id
    """)

    rows = cursor.fetchall()

    print("\nAvailable doctors:")
    print("-" * 75)
    for row in rows:
        print(
            f"ID: {row[0]} | Name: {row[1]} | "
            f"Specialization: {row[2]}"
        )

    cursor.close()
    return rows


def add_appointments(connection):
    """Read 3 appointments from the keyboard and insert them."""
    sql = """
        INSERT INTO appointments
        (patient_id, doctor_id, appointment_date, reason, status)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor = connection.cursor()

    show_patients(connection)
    show_doctors(connection)

    print("\nEnter 3 appointments:")

    for i in range(3):
        print(f"\n--- Appointment {i + 1} ---")

        try:
            patient_id = int(input("Patient ID: "))
            doctor_id = int(input("Doctor ID: "))

            date_text = input(
                "Appointment date/time (YYYY-MM-DD HH:MM:SS): "
            ).strip()

            appointment_date = datetime.strptime(
                date_text, "%Y-%m-%d %H:%M:%S"
            )

            reason = input("Reason: ").strip()

            status = input(
                "Status (Pending/Done/Cancelled) [Pending]: "
            ).strip()

            if not status:
                status = "Pending"

            cursor.execute(
                sql,
                (
                    patient_id,
                    doctor_id,
                    appointment_date,
                    reason,
                    status
                )
            )

            connection.commit()
            print("Appointment added successfully.")

        except ValueError:
            connection.rollback()
            print("Invalid input. Please check the ID, date/time, and numbers.")

        except Error as e:
            connection.rollback()
            print(f"Could not add appointment: {e}")

    cursor.close()


def make_report(connection):
    """Display the appointment report required by the assignment."""
    sql = """
        SELECT
            p.patient_id,
            p.full_name AS patient_name,
            YEAR(p.date_of_birth) AS birthday,
            p.gender,
            p.address,
            d.full_name AS doctor_name,
            a.reason,
            a.appointment_date
        FROM appointments a
        INNER JOIN patients p ON a.patient_id = p.patient_id
        INNER JOIN doctors d ON a.doctor_id = d.doctor_id
        ORDER BY a.appointment_date
    """

    cursor = connection.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()

    print("\n" + "=" * 120)
    print("APPOINTMENT REPORT")
    print("=" * 120)

    if not rows:
        print("No appointments found.")
        cursor.close()
        return

    header = (
        f"{'No':<5}"
        f"{'Patient name':<20}"
        f"{'Birthday':<10}"
        f"{'Gender':<10}"
        f"{'Address':<15}"
        f"{'Doctor name':<20}"
        f"{'Reason':<25}"
        f"{'Date':<20}"
    )

    print(header)
    print("-" * 120)

    for row in rows:
        patient_id, patient_name, birthday, gender, address, doctor_name, reason, appointment_date = row

        print(
            f"{patient_id:<5}"
            f"{str(patient_name)[:19]:<20}"
            f"{str(birthday):<10}"
            f"{str(gender)[:9]:<10}"
            f"{str(address)[:14]:<15}"
            f"{str(doctor_name)[:19]:<20}"
            f"{str(reason or '')[:24]:<25}"
            f"{str(appointment_date):<20}"
        )

    print("=" * 120)
    cursor.close()


def get_appointments_today(connection):
    """Get and display all appointments scheduled for today."""
    sql = """
        SELECT
            p.address,
            p.patient_id,
            p.full_name AS patient_name,
            YEAR(p.date_of_birth) AS birthday,
            p.gender,
            d.full_name AS doctor_name,
            a.status,
            a.reason,
            a.appointment_date
        FROM appointments a
        INNER JOIN patients p ON a.patient_id = p.patient_id
        INNER JOIN doctors d ON a.doctor_id = d.doctor_id
        WHERE DATE(a.appointment_date) = CURDATE()
        ORDER BY a.appointment_date
    """

    cursor = connection.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()

    print("\n" + "=" * 110)
    print("TODAY'S APPOINTMENTS")
    print("=" * 110)

    if not rows:
        print("There are no appointments today.")
        cursor.close()
        return

    header = (
        f"{'Address':<15}"
        f"{'No':<5}"
        f"{'Patient name':<20}"
        f"{'Birthday':<10}"
        f"{'Gender':<10}"
        f"{'Doctor name':<20}"
        f"{'Status':<12}"
        f"{'Note':<15}"
    )

    print(header)
    print("-" * 110)

    for row in rows:
        address, patient_id, patient_name, birthday, gender, doctor_name, status, reason, appointment_date = row

        print(
            f"{str(address)[:14]:<15}"
            f"{patient_id:<5}"
            f"{str(patient_name)[:19]:<20}"
            f"{str(birthday):<10}"
            f"{str(gender)[:9]:<10}"
            f"{str(doctor_name)[:19]:<20}"
            f"{str(status)[:11]:<12}"
            f"{str(reason or '')[:14]:<15}"
        )

    print("=" * 110)
    cursor.close()


def main():
    connection = connect_db()

    if connection is None:
        print("Program stopped because the database connection failed.")
        return

    try:
        print("\n=== MEDICAL SERVICE SYSTEM ===")

        # Question 2: Add 3 patients and 5 doctors from the keyboard.
        add_patients(connection)
        add_doctors(connection)

        # Question 3: Add 3 appointments for 3 patients.
        add_appointments(connection)

        # Question 4: Make and display the appointment report.
        make_report(connection)

        # Question 5: Get and display all appointments today.
        get_appointments_today(connection)

    finally:
        if connection.is_connected():
            connection.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()
