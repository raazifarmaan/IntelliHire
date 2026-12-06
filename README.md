# IntelliHire - AI-Powered Resume Screening System

Ranks candidates against a job description using NLP and semantic similarity, highlights skill gaps, and shows recommendations in a React dashboard.

**Tech:** Python, NLP (sentence-transformers / TF-IDF), Flask, React.js

## How it works
1. Upload a job description + resumes (PDF/TXT).
2. Backend embeds the texts and computes cosine similarity (50%).
3. Skill overlap (35%) and years of experience (15%) are added to the score.
4. Dashboard shows rank, matched skills, skill gaps and a recommendation.

## Run
```bash
# backend
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                                      # http://localhost:5000

# frontend (new terminal)
cd frontend
npm install
npm run dev                                        # http://localhost:5173
```
Try it with the files in `sample_data/`.

## API
`POST /api/rank` - form-data: `job_description`, `resumes` (multiple files) -> ranked candidates JSON.

## Screenshots
Add screenshots of the dashboard here (`docs/screenshot.png`).

## Future work
Resume parsing with spaCy, bias auditing, database storage, authentication.
