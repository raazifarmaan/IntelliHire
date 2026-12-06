import io, re
from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
CORS(app)

# Semantic model (falls back to TF-IDF if sentence-transformers isn't installed)
try:
    from sentence_transformers import SentenceTransformer, util
    MODEL = SentenceTransformer("all-MiniLM-L6-v2")
except Exception:
    MODEL = None

SKILLS = ["python", "java", "c++", "sql", "flask", "django", "react", "javascript",
          "machine learning", "deep learning", "nlp", "pandas", "numpy", "scikit-learn",
          "tensorflow", "pytorch", "docker", "aws", "git", "html", "css", "excel",
          "data analysis", "matlab", "statistics", "communication", "leadership"]

def extract_skills(text):
    t = text.lower()
    return {s for s in SKILLS if re.search(r"(?<!\w)" + re.escape(s) + r"(?!\w)", t)}

def years_of_experience(text):
    m = re.findall(r"(\d+)\+?\s*(?:years|yrs)", text.lower())
    return max(map(int, m)) if m else 0

def similarity(jd, resumes):
    if MODEL:
        e = MODEL.encode([jd] + resumes, convert_to_tensor=True)
        return util.cos_sim(e[0], e[1:])[0].tolist()
    v = TfidfVectorizer(stop_words="english").fit_transform([jd] + resumes)
    return cosine_similarity(v[0], v[1:])[0].tolist()

def read_file(f):
    if f.filename.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return " ".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(f.read())).pages)
    return f.read().decode("utf-8", errors="ignore")

@app.post("/api/rank")
def rank():
    jd = request.form.get("job_description", "").strip()
    files = request.files.getlist("resumes")
    if not jd or not files:
        return jsonify(error="Provide a job description and at least one resume"), 400
    texts = [read_file(f) for f in files]
    sims = similarity(jd, texts)
    jd_skills, jd_exp = extract_skills(jd), years_of_experience(jd)
    out = []
    for f, t, s in zip(files, texts, sims):
        sk = extract_skills(t)
        skill_score = len(sk & jd_skills) / len(jd_skills) if jd_skills else 0
        exp_score = min(years_of_experience(t) / jd_exp, 1) if jd_exp else 1
        final = 0.5 * max(s, 0) + 0.35 * skill_score + 0.15 * exp_score
        gaps = sorted(jd_skills - sk)
        out.append({
            "name": f.filename, "score": round(final * 100, 1),
            "semantic": round(s * 100, 1), "matched_skills": sorted(sk & jd_skills),
            "skill_gaps": gaps,
            "recommendation": "Strong match - shortlist" if final >= 0.6
                else "Possible match - review" if final >= 0.4 else "Weak match",
        })
    out.sort(key=lambda x: -x["score"])
    return jsonify(candidates=out)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
