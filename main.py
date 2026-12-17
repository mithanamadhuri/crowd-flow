
import os
import time
import pg8000

from collections import defaultdict
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse, unquote

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


# Rate Limiting Configuration
submission_times = defaultdict(list)

RATE_LIMIT = 5
RATE_WINDOW = 60


def is_rate_limited(client_ip):

    current_time = time.time()

    recent_requests = [
        timestamp
        for timestamp in submission_times[client_ip]
        if current_time - timestamp < RATE_WINDOW
    ]

    if len(recent_requests) >= RATE_LIMIT:

        submission_times[client_ip] = recent_requests
        return True

    recent_requests.append(current_time)
    submission_times[client_ip] = recent_requests

    return False


# FastAPI Application
app = FastAPI(
    title="CrowdFlow API",
    description="Campus Crowd Intelligence System",
    version="1.0"
)


# CORS Security Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yellow-math-b087.mithanamadhuri.workers.dev",
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


# Database Connection
def get_db_connection():

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing")

    parsed = urlparse(DATABASE_URL)

    return pg8000.connect(
        host=parsed.hostname,
        port=parsed.port or 5432,
        database=parsed.path.lstrip("/"),
        user=unquote(parsed.username),
        password=unquote(parsed.password),
        ssl_context=True
    )


# Report Data Format
class CrowdReport(BaseModel):
    location: str
    crowd_level: str


# Home
@app.get("/")
def home():

    return {
        "message": "Welcome to CrowdFlow Backend!",
        "status": "Running successfully"
    }


# Available Locations
@app.get("/locations")
def get_locations():

    return {
        "locations": [
            "Canteen",
            "Library",
            "Admin Office"
        ]
    }


# Health Check
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# Submit a Crowd Report
@app.post("/reports")
def create_report(report: CrowdReport, request: Request):

    allowed_locations = [
        "Canteen",
        "Library",
        "Admin Office"
    ]

    allowed_levels = [
        "Low",
        "Moderate",
        "High"
    ]

    # Validate location
    if report.location not in allowed_locations:

        raise HTTPException(
            status_code=400,
            detail="Invalid location"
        )

    # Validate crowd level
    if report.crowd_level not in allowed_levels:

        raise HTTPException(
            status_code=400,
            detail="Invalid crowd level"
        )

    # Rate Limiting
    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    if is_rate_limited(client_ip):

        raise HTTPException(
            status_code=429,
            detail="Too many reports. Please wait before submitting again."
        )

    # Database operation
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
                datetime.now(timezone.utc).isoformat()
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


# Retrieve Reports and Calculate Crowd Status
@app.get("/reports")

def get_reports():

    connection = get_db_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, location, crowd_level, created_at
            FROM public.reports
            ORDER BY id DESC
        """)

        rows = cursor.fetchall()

        reports = [
            {
                "id": row[0],
                "location": row[1],
                "crowd_level": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]

        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(minutes=15)

        counts_by_location = {
            "Canteen": {
                "Low": 0,
                "Moderate": 0,
                "High": 0
            },
            "Library": {
                "Low": 0,
                "Moderate": 0,
                "High": 0
            },
            "Admin Office": {
                "Low": 0,
                "Moderate": 0,
                "High": 0
            }
        }

        for report in reports:

            location = report["location"]
            level = report["crowd_level"]
            created_at = report["created_at"]

            if location not in counts_by_location:
                continue

            if level not in counts_by_location[location]:
                continue

            try:

                report_time = datetime.fromisoformat(
                    str(created_at).replace("Z", "+00:00")
                )

                if report_time.tzinfo is None:

                    report_time = report_time.replace(
                        tzinfo=timezone.utc
                    )

                if cutoff <= report_time <= now:

                    counts_by_location[location][level] += 1

            except (ValueError, TypeError):

                continue

        crowd_summary = []

        for location, counts in counts_by_location.items():

            total = sum(counts.values())

            if total == 0:

                level = "No recent reports"

            else:

                majority = max(
                    counts,
                    key=counts.get
                )

                if counts[majority] > total / 2:

                    level = majority

                else:

                    level = "Mixed reports"

            crowd_summary.append({
                "location": location,
                "crowd_level": level,
                "total_recent_reports": total,
                "counts": counts
            })

        cursor.close()

        return {
            "total_reports": len(reports),
            "reports": reports,
            "crowd_summary": crowd_summary
        }

    finally:

        connection.close()
