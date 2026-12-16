
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
from datetime import datetime

app = FastAPI(
    title="CrowdFlow API",
    description="Campus Crowd Intelligence System",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
def get_db_connection():
    connection = sqlite3.connect("crowdflow.db")
    connection.row_factory = sqlite3.Row
    return connection


# Create database table
def create_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            crowd_level TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


create_table()


# Report data format
class CrowdReport(BaseModel):
    location: str
    crowd_level: str


@app.get("/")
def home():
    return {
        "message": "Welcome to CrowdFlow Backend!",
        "status": "Running successfully"
    }


@app.get("/locations")
def get_locations():
    return {
        "locations": [
            "Canteen",
            "Library",
            "Admin Office"
        ]
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Save report into SQLite
@app.post("/reports")
def create_report(report: CrowdReport):

    connection = get_db_connection()

    cursor = connection.execute(
        """
        INSERT INTO reports
        (location, crowd_level, created_at)
        VALUES (?, ?, ?)
        """,
        (
            report.location,
            report.crowd_level,
            datetime.now().isoformat()
        )
    )

    report_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "message": "Report saved successfully!",
        "report_id": report_id,
        "location": report.location,
        "crowd_level": report.crowd_level
    }


# Retrieve all reports
@app.get("/reports")
def get_reports():

    connection = get_db_connection()

    rows = connection.execute(
        "SELECT * FROM reports ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return {
        "total_reports": len(rows),
        "reports": [dict(row) for row in rows]
    }
