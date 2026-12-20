import { useState } from "react";
import { Loader2, Lightbulb, AlertCircle } from "lucide-react";
import { recommendJobs } from "../services/recommend";
import ResumeUploader from "../components/ResumeUploader";

function scoreColor(score) {
  if (score >= 60) return "var(--success)";
  if (score >= 35) return "var(--warning)";
  return "var(--danger)";
}

export default function Recommendations() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [jobs, setJobs] = useState(null);

  const handleFile = (selected) => {
    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      setError("Only PDF files are supported.");
      return;
    }
    setError("");
    setFile(selected);
    setJobs(null);
  };

  const handleSubmit = async () => {
    if (!file) {
      setError("Please upload a PDF resume.");
      return;
    }

    setError("");
    setLoading(true);
    setJobs(null);

    try {
      setJobs(await recommendJobs(file));
    } catch (err) {
      setError(
        err.response?.data?.error ||
          "Could not connect to the backend. Make sure the Flask server is running."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Job Recommendations</h2>
          <p>Find roles that fit a resume</p>
        </div>
      </header>

      <section className="card" style={{ marginBottom: 20 }}>
        <h3 className="section-title">Upload resume</h3>
        <ResumeUploader
          file={file}
          onSelect={handleFile}
          onRemove={() => {
            setFile(null);
            setJobs(null);
          }}
        />
      </section>

      {error && (
        <div className="alert error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <button
        className="primary-btn"
        onClick={handleSubmit}
        disabled={loading}
      >
        {loading ? (
          <>
            <Loader2 size={18} className="spin" />
            Finding roles...
          </>
        ) : (
          <>
            <Lightbulb size={18} />
            Recommend Jobs
          </>
        )}
      </button>

      {jobs && (
        <section className="results">
          <div className="alert info">
            <AlertCircle size={18} />
            <span>
              Suggestions come from public job descriptions in the training
              dataset, not live job listings. Scores show similarity, not
              hiring chances.
            </span>
          </div>

          <div className="rec-grid">
            {jobs.map((job) => (
              <div className="card rec-card" key={job.title}>
                <div className="rec-header">
                  <div>
                    <h4>{job.title}</h4>
                    <span className="category-tag">{job.category}</span>
                  </div>
                  <span
                    className="rec-score"
                    style={{ color: scoreColor(job.match_score) }}
                  >
                    {Math.round(job.match_score)}%
                  </span>
                </div>

                <div className="bar">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${job.match_score}%`,
                      background: scoreColor(job.match_score),
                    }}
                  />
                </div>

                {job.matched_skills.length > 0 && (
                  <>
                    <p className="detail-title">Skills you already have</p>
                    <div className="chips">
                      {job.matched_skills.map((s) => (
                        <span key={s} className="chip success">
                          {s}
                        </span>
                      ))}
                    </div>
                  </>
                )}

                {job.missing_skills.length > 0 && (
                  <>
                    <p className="detail-title">Skills to build</p>
                    <div className="chips">
                      {job.missing_skills.map((s) => (
                        <span key={s} className="chip danger">
                          {s}
                        </span>
                      ))}
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}