
from app.database.connection import get_connection


def add_patient(data):

    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO patients (
                research_id,
                full_name,
                date_of_birth,
                gender,
                phone,
                email,
                notes
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["research_id"],
            data["full_name"],
            data["date_of_birth"],
            data["gender"],
            data["phone"],
            data["email"],
            data["notes"]
        ))

        connection.commit()

        return cursor.lastrowid


def get_all_patients():

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT * FROM patients
            ORDER BY id DESC
        """)

        return cursor.fetchall()


def search_patients(search_text):

    search_pattern = f"%{search_text}%"

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT * FROM patients
            WHERE research_id LIKE ?
               OR full_name LIKE ?
               OR phone LIKE ?
            ORDER BY id DESC
        """, (
            search_pattern,
            search_pattern,
            search_pattern
        ))

        return cursor.fetchall()


def get_patient_by_id(patient_id):

    with get_connection() as connection:

        cursor = connection.execute("""
            SELECT * FROM patients
            WHERE id = ?
        """, (patient_id,))

        return cursor.fetchone()


def update_patient(patient_id, data):

    with get_connection() as connection:

        connection.execute("""
            UPDATE patients
            SET research_id = ?,
                full_name = ?,
                date_of_birth = ?,
                gender = ?,
                phone = ?,
                email = ?,
                notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            data["research_id"],
            data["full_name"],
            data["date_of_birth"],
            data["gender"],
            data["phone"],
            data["email"],
            data["notes"],
            patient_id
        ))

        connection.commit()


def delete_patient(patient_id):

    with get_connection() as connection:

        connection.execute("""
            DELETE FROM patients
            WHERE id = ?
        """, (patient_id,))

        connection.commit()
