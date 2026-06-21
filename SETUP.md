# ScholarTrack AI — Backend Setup

## Prerequisites
- Python 3.11+
- PostgreSQL 15+ (with pgvector extension optional)
- Node.js 18+ (for the frontend)

## 1. Database Setup

Create the PostgreSQL database:
```sql
CREATE DATABASE edupredit;
```

If you have pgvector installed:
```sql
\c edupredit
CREATE EXTENSION IF NOT EXISTS vector;
```

## 2. Backend Setup

```bash
cd edupredit-api

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env — update DATABASE_URL with your Postgres credentials
# Optionally add ANTHROPIC_API_KEY for Claude AI recommendations

# Start the API server (tables created automatically)
python run.py
```

The API will start at http://localhost:8000

## 3. Seed Demo Data

```bash
cd edupredit-api
python seed.py
```

This creates:
- Bowen University with 5 departments
- 750 students with realistic result data
- ML predictions for all students (Random Forest)
- Demo login accounts:

| Role     | Email                      | Password     |
|----------|----------------------------|--------------|
| Admin    | admin@bowen.edu.ng         | Admin@123    |
| Lecturer | dr.okafor@bowen.edu.ng     | Lecturer@123 |
| Student  | israel@bowen.edu.ng        | Student@123  |

## 4. Frontend Setup

```bash
cd edupredit-ui
npm install
npm run dev
```

Frontend will start at http://localhost:5173

## 5. Optional: Claude AI Integration

Add your Anthropic API key to `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
```

Without the key, the system uses rule-based recommendations.

## API Documentation

FastAPI auto-generates interactive docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc:       http://localhost:8000/redoc

## CSV Upload Format

### students.csv
```
first_name,last_name,email,password,matric_number,department_code,level,gender,session_admitted
Israel,Bamidele,israel@example.com,Student@123,CSC/22/0010,CSC,300,Male,2022/2023
```

### results.csv
```
matric_number,course_code,type,score,session
CSC/22/0010,CSC301,CA,25,2024/2025
CSC/22/0010,CSC301,exam,55,2024/2025
```

### registrations.csv
```
matric_number,course_code,session,semester
CSC/22/0010,CSC301,2024/2025,first
```
