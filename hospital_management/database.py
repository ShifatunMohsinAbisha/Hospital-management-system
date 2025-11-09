import sqlite3


def connect_db():
    """Initialize the database and create tables if they don't exist."""
    with sqlite3.connect("hospital.db") as conn:
        # Enable foreign key constraints
        conn.execute("PRAGMA foreign_keys = ON")
        cur = conn.cursor()

        # Create doctors table first
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT NOT NULL
            )
        """
        )

        # Check if patients table exists and has the correct schema
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='patients'"
        )
        table_exists = cur.fetchone()

        if table_exists:
            # Check if doctor_id column exists
            cur.execute("PRAGMA table_info(patients)")
            columns = [col[1] for col in cur.fetchall()]
            if "doctor_id" not in columns:
                # Migrate: drop old table and create new one
                print("Migrating database schema...")
                cur.execute("DROP TABLE IF EXISTS patients")
                cur.execute(
                    """
                    CREATE TABLE patients (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        age INTEGER NOT NULL,
                        disease TEXT NOT NULL,
                        doctor_id INTEGER,
                        FOREIGN KEY (doctor_id) REFERENCES doctors(id)
                    )
                """
                )
        else:
            # Create patients table with foreign key to doctors
            cur.execute(
                """
                CREATE TABLE patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    disease TEXT NOT NULL,
                    doctor_id INTEGER,
                    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
                )
            """
            )

        conn.commit()


if __name__ == "__main__":
    connect_db()
    print("Database initialized successfully!")
