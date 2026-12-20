import { useState } from "react";
import { Loader2, Trophy, AlertCircle } from "lucide-react";
import { rankResumes } from "../services/api";
import MultiResumeUploader from "../components/MultiResumeUploader";
import CandidateTable from "../components/CandidateTable";

const MAX_FILES = 20;

const SAMPLE_JOB =
  "We are looking for a Frontend Developer with React, JavaScript, HTML, CSS, Tailwind CSS, TypeScript, Redux and Next.js experience. Knowledge of Git and REST API is required.";

export default function Candidates() {
  const [files, setFiles] = useState([]);
  const [jobText, setJobText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  const handleAdd = (newFiles) => {
    const pdfs = newFiles.filter((f) =>
      f.name.toLowerCase().endsWith(".pdf")
    );

    if (pdfs.length < newFiles.length) {
      setError("Some files were skipped because only PDF files are supported.");
    } else {
      setError("");
    }

    setFiles((prev) => {
      const merged = [...prev];
      pdfs.forEach((f) => {
        const duplicate = merged.some(
          (m) => m.name === f.name && m.size === f.size
        );
        if (!duplicate) merged.push(f);
      });
      return merged.slice(0, MAX_FILES);
    });
  };

  const handleRank = async () => {
    if (files.length === 0) {
      setError("Please upload at least one PDF resume.");
      return;
    }
    if (!jobText.trim()) {
      setError("Please enter a job description.");
      return;
    }

    setError("");
    setLoading(true);
    setData(null);

    try {
      const response = await rankResumes(files, jobText);
      setData(response);
    } catch (err) {
      const message =
        err.response?.data?.error ||
        "Could not connect to the backend. Make sure the Flask server is running.";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Candidates</h2>
          <p>Upload several resumes and rank them against one job</p>
        </div>
      </header>

      <section className="analyzer-grid">
        <div className="card">
          <h3 className="section-title">
            1. Resumes ({files.length}/{MAX_FILES})
          </h3>
          <MultiResumeUploader
            files={files}
            max={MAX_FILES}
            onAdd={handleAdd}
            onRemove={(index) =>
              setFiles((prev) => prev.filter((_, i) => i !== index))
            }
          />
        </div>

        <div className="card">
          <div className="section-row">
            <h3 className="section-title">2. Job description</h3>
            <button
              className="link-btn"
              type="button"
              onClick={() => setJobText(SAMPLE_JOB)}
            >
              Use sample
            </button>
          </div>
          <textarea
            className="textarea"
            rows={10}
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
        onClick={handleRank}
        disabled={loading}
      >
        {loading ? (
          <>
            <Loader2 size={18} className="spin" />
            Ranking...
          </>
        ) : (
          <>
            <Trophy size={18} />
            Rank Candidates
          </>
        )}
      </button>

      {data && (
        <section className="results">
          {data.candidates.length > 0 ? (
            <>
              <div className="alert info">
                <AlertCircle size={18} />
                <span>
                  {data.candidates.length} resume(s) ranked using only the
                  resume text and the job description. Scores show similarity,
                  not candidate quality. Always review candidates yourself.
                </span>
              </div>
              <CandidateTable
                candidates={data.candidates}
                jobSkillCount={data.job_skills.length}
              />
            </>
          ) : (
            <div className="alert error">
              <AlertCircle size={18} />
              <span>None of the files could be analyzed.</span>
            </div>
          )}

          {data.failed.length > 0 && (
            <div className="card">
              <h4 className="section-title">Files that could not be analyzed</h4>
              {data.failed.map((f) => (
                <p key={f.filename} className="failed-line">
                  <strong>{f.filename}</strong>: {f.error}
                </p>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}