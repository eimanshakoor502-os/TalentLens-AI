import { useState } from "react";
import {
  Loader2,
  Sparkles,
  CheckCircle2,
  XCircle,
  Layers,
  AlertCircle,
} from "lucide-react";
import { analyzeResume } from "../services/api";
import ResumeUploader from "../components/ResumeUploader";
import MatchScore from "../components/MatchScore";
import SkillList from "../components/SkillList";
import ProfileCards from "../components/ProfileCards";


const SAMPLE_JOB =
  "We are looking for a Frontend Developer with React, JavaScript, HTML, CSS, Tailwind CSS, TypeScript, Redux and Next.js experience. Knowledge of Git and REST API is required.";

export default function ResumeAnalyzer() {
  const [file, setFile] = useState(null);
  const [jobText, setJobText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const handleFile = (selected) => {
    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      setError("Only PDF files are supported.");
      return;
    }
    setError("");
    setFile(selected);
  };

  const handleAnalyze = async () => {
    if (!file) {
      setError("Please upload a PDF resume.");
      return;
    }
    if (!jobText.trim()) {
      setError("Please enter a job description.");
      return;
    }

    setError("");
    setLoading(true);
    setResult(null);

    try {
      const data = await analyzeResume(file, jobText);
      setResult(data.result);
    } catch (err) {
      const message =
        err.response?.data?.error ||
        "Could not connect to the backend. Make sure the Flask server is running.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  const skills = result?.skills;

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Resume Analyzer</h2>
          <p>Upload a resume and compare it with a job description</p>
        </div>
      </header>

      <section className="analyzer-grid">
        <div className="card">
          <h3 className="section-title">1. Resume</h3>
          <ResumeUploader
            file={file}
            onSelect={handleFile}
            onRemove={() => setFile(null)}
          />
        </div>

        <div className="card">
          <div className="section-row">
            <h3 className="section-title">2. Job description</h3>
            <button
              className="link-btn"
              onClick={() => setJobText(SAMPLE_JOB)}
              type="button"
            >
              Use sample
            </button>
          </div>
          <textarea
            className="textarea"
            rows={7}
            placeholder="Paste the job description here..."
            value={jobText}
            onChange={(e) => setJobText(e.target.value)}
          />
        </div>
      </section>

      {error && (
        <div className="alert error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <button
        className="primary-btn"
        onClick={handleAnalyze}
        disabled={loading}
      >
        {loading ? (
          <>
            <Loader2 size={18} className="spin" />
            Analyzing...
          </>
        ) : (
          <>
            <Sparkles size={18} />
            Analyze Resume
          </>
        )}
      </button>

      {result && skills && (
        <section className="results">
          <div className="card summary-card">
            <MatchScore score={result.match_score} />
            <div className="summary-details">
              <h3>Analysis result</h3>
              <p className="summary-note">
                This score shows how similar the resume is to the job
                description. It is not a judgement of the candidate.
              </p>
              <div className="metric-row">
                <div className="metric">
                  <span className="metric-value">
                    {skills.skill_match_percent != null
                      ? `${skills.skill_match_percent}%`
                      : "—"}
                  </span>
                  <span className="metric-label">Skill match</span>
                </div>
                <div className="metric">
                  <span className="metric-value">
                    {skills.matched_skills.length}/{skills.job_skills.length}
                  </span>
                  <span className="metric-label">Required skills found</span>
                </div>
                <div className="metric">
                  <span className="metric-value">
                    {skills.resume_skills.length}
                  </span>
                  <span className="metric-label">Skills in resume</span>
                </div>
              </div>
            </div>
          </div>
          {result.profile && <ProfileCards profile={result.profile} />}

          {skills.job_skills.length === 0 && (
            <div className="alert info">
              <AlertCircle size={18} />
              <span>
                No known skills were detected in the job description, so skill
                matching is not available.
              </span>
            </div>
          )}

          <div className="skills-grid">
            <SkillList
              title="Matched skills"
              skills={skills.matched_skills}
              variant="success"
              icon={CheckCircle2}
              emptyText="No required skills were found in this resume."
            />
            <SkillList
              title="Missing skills"
              skills={skills.missing_skills}
              variant="danger"
              icon={XCircle}
              emptyText="No missing skills. All required skills were found."
            />
          </div>

          <SkillList
            title="Other skills found in resume"
            skills={skills.extra_skills}
            variant="neutral"
            icon={Layers}
            limit={20}
            emptyText="No additional skills detected."
          />
        </section>
      )}
    </div>
  );
}