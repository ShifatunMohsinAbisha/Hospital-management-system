import sqlite3


def add_doctor(name, specialization):
    """Add a new doctor to the database."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO doctors (name, specialization) VALUES (?, ?)",
                (name, specialization),
            )
            conn.commit()
            return f"Doctor '{name}' added successfully!"
    except sqlite3.Error as e:
        return f"Error adding doctor: {e}"


def get_all_doctors():
    """Retrieve all doctors from the database."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            cur.execute("SELECT id, name, specialization FROM doctors")
            rows = cur.fetchall()
            return rows
    except sqlite3.Error as e:
        print(f"Error retrieving doctors: {e}")
        return []


def update_doctor(id, new_name, new_specialization):
    """Update an existing doctor's information."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            # Check if doctor exists
            cur.execute("SELECT id FROM doctors WHERE id = ?", (id,))
            if not cur.fetchone():
                return f"Doctor with ID {id} not found."

            cur.execute(
                "UPDATE doctors SET name = ?, specialization = ? WHERE id = ?",
                (new_name, new_specialization, id),
            )
            conn.commit()
            return f"Doctor with ID {id} updated successfully!"
    except sqlite3.Error as e:
        return f"Error updating doctor: {e}"


def delete_doctor(id):
    """Delete a doctor from the database."""
    try:
        with sqlite3.connect("hospital.db") as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            # Check if doctor exists
            cur.execute("SELECT id FROM doctors WHERE id = ?", (id,))
            if not cur.fetchone():
                return f"Doctor with ID {id} not found."

            # Check if doctor has patients assigned
            cur.execute("SELECT COUNT(*) FROM patients WHERE doctor_id = ?", (id,))
            patient_count = cur.fetchone()[0]
            if patient_count > 0:
                return f"Cannot delete doctor. {patient_count} patient(s) are assigned to this doctor."

            cur.execute("DELETE FROM doctors WHERE id = ?", (id,))
            conn.commit()
            return f"Doctor with ID {id} deleted successfully!"
    except sqlite3.Error as e:
        return f"Error deleting doctor: {e}"
