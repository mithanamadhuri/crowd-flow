
import os
import pg8000
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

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


# PostgreSQL database connection
def get_db_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing in .env file")

    from urllib.parse import urlparse, unquote

    parsed = urlparse(DATABASE_URL)

    return pg8000.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        database=parsed.path.lstrip("/"),
        user=unquote(parsed.username),
        password=unquote(parsed.password),
        ssl_context=True
    )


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


# Save report into Neon PostgreSQL
@app.post("/reports")
def create_report(report: CrowdReport):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO public.reports
            (location, crowd_level, created_at)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (
                report.location,
                report.crowd_level,
                datetime.now().isoformat()
            )
        )

        report_id = cursor.fetchone()[0]

        connection.commit()
        cursor.close()

        return {
            "message": "Report saved successfully!",
            "report_id": report_id,
            "location": report.location,
            "crowd_level": report.crowd_level
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Retrieve all reports
@app.get("/reports")
def get_reports():
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, location, crowd_level, created_at
            FROM public.reports
            ORDER BY id DESC
            """
        )

        rows = cursor.fetchall()
        cursor.close()

        reports = [
            {
                "id": row[0],
                "location": row[1],
                "crowd_level": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]

        return {
            "total_reports": len(reports),
            "reports": reports
        }

    finally:
        connection.close()