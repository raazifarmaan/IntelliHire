import { useState } from "react";

export default function App() {
  const [jd, setJd] = useState("");
  const [files, setFiles] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const submit = async () => {
    setLoading(true); setError("");
    const fd = new FormData();
    fd.append("job_description", jd);
    [...files].forEach((f) => fd.append("resumes", f));
    try {
      const res = await fetch("http://localhost:5000/api/rank", { method: "POST", body: fd });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      setResults(data.candidates);
    } catch (e) { setError(e.message); }
    setLoading(false);
  };

  return (
    <div className="wrap">
      <h1>IntelliHire</h1>
      <p>AI-powered resume screening</p>
      <textarea placeholder="Paste the job description..." value={jd} onChange={(e) => setJd(e.target.value)} />
      <input type="file" multiple accept=".pdf,.txt" onChange={(e) => setFiles(e.target.files)} />
      <br /><button onClick={submit} disabled={loading}>{loading ? "Ranking..." : "Rank candidates"}</button>
      {error && <p style={{ color: "crimson" }}>{error}</p>}
      {results.map((c, i) => (
        <div className="card" key={c.name}>
          <b>#{i + 1} {c.name}</b> - {c.score}% <span style={{ color: "#667" }}>({c.recommendation})</span>
          <div className="bar"><div style={{ width: c.score + "%" }} /></div>
          <p>Matched: {c.matched_skills.map((s) => <span className="tag ok" key={s}>{s}</span>)}</p>
          <p>Skill gaps: {c.skill_gaps.length ? c.skill_gaps.map((s) => <span className="tag gap" key={s}>{s}</span>) : "None"}</p>
        </div>
      ))}
    </div>
  );
}
