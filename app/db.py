import psycopg2
from datetime import datetime

DB_NAME = "case_scraper"
DB_USER = "postgres"
DB_PASS = "abcd1234"
DB_HOST = "localhost"
DB_PORT = "5432"

def get_conn():
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )

def init_case_metadata():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS case_metadata (
            id SERIAL PRIMARY KEY,
            case_number TEXT,
            petitioner TEXT,
            respondent TEXT,
            hearing_date DATE,
            judgment_link TEXT,
            scraped_at TIMESTAMP DEFAULT NOW()
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

def save_case_metadata(case_number, petitioner, respondent, hearing_date, judgment_link):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO case_metadata (case_number, petitioner, respondent, hearing_date, judgment_link)
        VALUES (%s, %s, %s, %s, %s)
    """, (case_number, petitioner, respondent, hearing_date, judgment_link))
    conn.commit()
    cursor.close()
    conn.close()
