import sqlite3

def initialize_database():
    # Connects to database file (creates it if it doesn't exist)
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    print("🔧 Initializing SQLite database tables...")

    # 1. Create Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            roll_number TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            class_stream TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            present_count INTEGER DEFAULT 0,
            absent_count INTEGER DEFAULT 0
        )
    ''')

    # 2. Create Teachers Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teachers (
            teacher_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            subjects TEXT NOT NULL
        )
    ''')

    # 3. Create Lecture Sessions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            subject TEXT NOT NULL,
            otp TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    ''')

    # 4. Create Active Attendance Ledger Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            roll_number TEXT,
            timestamp REAL NOT NULL,
            FOREIGN KEY(session_id) REFERENCES sessions(session_id),
            FOREIGN KEY(roll_number) REFERENCES students(roll_number)
        )
    ''')

    # Insert default mock profiles if they don't already exist
    cursor.execute("INSERT OR IGNORE INTO students VALUES ('FYCS101', 'Vedant Patil', 'FY B.Sc. CS', 'vedant@dypvp.edu.in', 'password123', 35, 6)")
    cursor.execute("INSERT OR IGNORE INTO teachers VALUES ('T101', 'Prof. K. Sharma', 'sharma.k@dypvp.edu.in', 'teacher123', 'Advanced C Programming,Graph Theory')")

    conn.commit()
    conn.close()
    print("✅ Database configurations created successfully within 'attendance.db' file!")

if __name__ == '__main__':
    initialize_database()