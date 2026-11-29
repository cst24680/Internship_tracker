import sqlite3
import pandas as pd

DB_NAME = "interntrack_cell.db"

def init_db():
    """Creates the shared SQLite table and pre-loads CHRIST Internship Cell records."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            role TEXT NOT NULL,
            department TEXT NOT NULL,
            stipend INTEGER,
            applied_date TEXT,
            deadline TEXT,
            interview_date TEXT,
            status TEXT,
            skills TEXT
        )
    """)
    
    cursor.execute("SELECT COUNT(*) FROM applications")
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ("TCS", "Machine Learning Intern", "MCA", 32000, "2026-02-10", "2026-03-16", "2026-03-22", "Selected", "Python, Scikit-Learn, SQL"),
            ("Infosys", "Platform Engineer Intern", "MCA", 41500, "2026-02-15", "2026-04-01", "2026-04-08", "Interview Scheduled", "Docker, Linux, Git"),
            ("Cognizant", "Frontend Engineer Intern", "BCA", 18500, "2026-02-18", "2026-05-05", "2026-05-12", "Applied", "HTML, CSS, JavaScript, React"),
            ("Ola Electric", "Full Stack Intern", "MCA", 30500, "2026-01-25", "2026-03-01", "2026-03-10", "Selected", "React, Node.js, MongoDB"),
            ("Wipro", "Data Analyst Intern", "BCA", 22000, "2026-02-20", "2026-04-15", "2026-04-20", "Rejected", "Python, Pandas, Excel"),
            ("Accenture", "AI Engineering Intern", "MSc Data Science", 35000, "2026-02-22", "2026-04-10", "2026-04-18", "Interview Scheduled", "Python, TensorFlow, NLP"),
            ("Deloitte", "Business Analytics Intern", "MCA", 38000, "2026-02-25", "2026-04-25", "2026-05-02", "Selected", "SQL, Tableau, Python"),
            ("IBM", "Cloud Developer Intern", "BTech CSE", 40000, "2026-02-28", "2026-05-10", "2026-05-18", "Applied", "AWS, Kubernetes, Python")
        ]
        cursor.executemany("""
            INSERT INTO applications 
            (company_name, role, department, stipend, applied_date, deadline, interview_date, status, skills)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_data)
        
    conn.commit()
    conn.close()

def get_all_applications():
    """Fetches all CHRIST Internship Cell records as a Pandas DataFrame."""
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM applications ORDER BY id DESC", conn)
    conn.close()
    return df
