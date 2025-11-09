import sqlite3


def add_patient(name, age, disease, doctor_id):
    """Add a new patient to the database."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()

            # Validate doctor_id if provided
            if doctor_id:
                cur.execute("SELECT id FROM doctors WHERE id = ?", (doctor_id,))
                if not cur.fetchone():
                    return f"Error: Doctor with ID {doctor_id} not found."

            cur.execute(
                "INSERT INTO patients (name, age, disease, doctor_id) VALUES (?, ?, ?, ?)",
                (name, age, disease, doctor_id if doctor_id else None),
            )
            conn.commit()
            return f"Patient '{name}' added successfully!"
    except sqlite3.Error as e:
        return f"Error adding patient: {e}"


def get_all_patients():
    """Retrieve all patients with their assigned doctor information."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            cur.execute(
                """
                SELECT 
                    p.id, 
                    p.name, 
                    p.age, 
                    p.disease, 
                    p.doctor_id,
                    d.name as doctor_name,
                    d.specialization as doctor_specialization
                FROM patients p
                LEFT JOIN doctors d ON p.doctor_id = d.id
                ORDER BY p.id
            """
            )
            rows = cur.fetchall()
            return rows
    except sqlite3.Error as e:
        print(f"Error retrieving patients: {e}")
        return []


def update_patient(id, new_name, new_age, new_disease, new_doctor_id):
    """Update an existing patient's information."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()

            # Check if patient exists
            cur.execute("SELECT id FROM patients WHERE id = ?", (id,))
            if not cur.fetchone():
                return f"Patient with ID {id} not found."

            # Validate doctor_id if provided
            if new_doctor_id:
                cur.execute("SELECT id FROM doctors WHERE id = ?", (new_doctor_id,))
                if not cur.fetchone():
                    return f"Error: Doctor with ID {new_doctor_id} not found."

            cur.execute(
                "UPDATE patients SET name = ?, age = ?, disease = ?, doctor_id = ? WHERE id = ?",
                (
                    new_name,
                    new_age,
                    new_disease,
                    new_doctor_id if new_doctor_id else None,
                    id,
                ),
            )
            conn.commit()
            return f"Patient with ID {id} updated successfully!"
    except sqlite3.Error as e:
        return f"Error updating patient: {e}"


def delete_patient(id):
    """Delete a patient from the database."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            # Check if patient exists
            cur.execute("SELECT id FROM patients WHERE id = ?", (id,))
            if not cur.fetchone():
                return f"Patient with ID {id} not found."

            cur.execute("DELETE FROM patients WHERE id = ?", (id,))
            conn.commit()
            return f"Patient with ID {id} deleted successfully!"
    except sqlite3.Error as e:
        return f"Error deleting patient: {e}"
