
# CrowdFlow – Campus Crowd & Waiting-Time Intelligence System

CrowdFlow is a QR-based campus crowd intelligence platform that helps students understand crowd conditions at important campus locations such as the canteen, library, and administrative office.

Students can submit crowd-level reports by scanning location-specific QR codes. The dashboard displays recent crowd status, report counts, confidence indicators, and analytics based on submitted reports.

## Features

- QR-based crowd reporting
- Crowd levels: Low, Moderate, High
- Live crowd status dashboard
- Recent report counts and timestamps
- Crowd confidence indicators
- Crowd analytics dashboard
- Most reported location
- Crowd-level report distribution
- Busiest reporting hour
- Automatic dashboard refresh

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Database | Neon PostgreSQL |
| Backend Hosting | Render |
| Frontend Hosting | Cloudflare Workers |
| QR Code Generation | Python QR Code Library |
| Version Control | Git & GitHub |

## How It Works

1. A student scans a QR code for a campus location.
2. The reporting page opens with the location selected.
3. The student chooses a crowd level.
4. The report is submitted to the FastAPI backend.
5. The backend stores the report in PostgreSQL.
6. The dashboard fetches reports and displays crowd status and analytics.

## Project Links

- **Live Application:** https://yellow-math-b087.mithanamadhuri.workers.dev/
- **Backend API:** https://crowd-flow.onrender.com/
- **API Documentation:** https://crowd-flow.onrender.com/docs
- **GitHub Repository:** https://github.com/mithanamadhuri/crowd-flow

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/mithanamadhuri/crowd-flow.git
cd crowd-flow
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it on Windows

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the database

Set the `DATABASE_URL` environment variable using your own Neon PostgreSQL connection string. Keep credentials private and never commit them to GitHub.

### 6. Start the backend

```bash
uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

## Important Note

CrowdFlow uses student-submitted crowd estimates. It does not directly count people or verify actual campus occupancy. Analytics represent submitted reports rather than confirmed visitor counts.

## Future Improvements

- Spam prevention and report validation improvements
- Historical crowd trend analysis
- Improved reporting reliability
- Administrative monitoring features

---

**Developed as a full-stack campus technology project.**
