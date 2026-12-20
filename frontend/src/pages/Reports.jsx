import { useEffect, useState } from "react";
import { Download, Trash2 } from "lucide-react";
import { getHistory, clearHistory } from "../services/api";

function csvCell(value) {
  let text = String(value ?? "");
  // Stop spreadsheet apps from running text that starts like a formula
  if (/^[=+\-@]/.test(text)) text = "'" + text;
  return `"${text.replace(/"/g, '""')}"`;
}

function buildCsv(rows) {
  const headers = [
    "Date",
    "Resume",
    "Mode",
    "Job (start)",
    "Match score",
    "Skill match %",
    "Matched skills",
    "Missing skills",
  ];

  const lines = rows.map((r) =>
    [
      new Date(r.created_at).toLocaleString(),
      r.filename,
      r.mode,
      r.job_summary,
      r.match_score,
      r.skill_match_percent ?? "",
      r.matched_skills.join("; "),
      r.missing_skills.join("; "),
    ]
      .map(csvCell)
      .join(",")
  );

  return [headers.map(csvCell).join(","), ...lines].join("\n");
}

function downloadCsv(rows) {
  const blob = new Blob(["\ufeff" + buildCsv(rows)], {
    type: "text/csv;charset=utf-8;",
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "talentlens-report.csv";
  link.click();
  URL.revokeObjectURL(url);
}

export default function Reports() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = () => {
    setLoading(true);
    getHistory()
      .then(setRows)
      .catch(() => setError("Could not load history. Is the backend running?"))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleClear = async () => {
    if (!window.confirm("Delete all saved analysis history?")) return;
    await clearHistory();
    setRows([]);
  };

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Reports</h2>
          <p>History of your resume analyses</p>
        </div>
        <div className="header-actions">
          <button
            className="secondary-btn"
            disabled={rows.length === 0}
            onClick={() => downloadCsv(rows)}
          >
            <Download size={16} />
            Download CSV
          </button>
          <button
            className="secondary-btn danger"
            disabled={rows.length === 0}
            onClick={handleClear}
          >
            <Trash2 size={16} />
            Clear history
          </button>
        </div>
      </header>

      {error && <div className="alert error">{error}</div>}

      {loading ? (
        <p className="empty-text">Loading...</p>
      ) : rows.length === 0 ? (
        <div className="card welcome-card">
          <h3>No analyses yet</h3>
          <p>
            Analyze a resume or rank candidates, and the results will be saved
            here. Only file names, scores and skills are stored, never the
            resume text.
          </p>
        </div>
      ) : (
        <div className="card table-card">
          <table className="candidate-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Resume</th>
                <th>Type</th>
                <th>Job</th>
                <th>Score</th>
                <th>Skill match</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td>{new Date(r.created_at).toLocaleString()}</td>
                  <td className="file-name-cell">{r.filename}</td>
                  <td>{r.mode === "ranking" ? "Ranking" : "Single"}</td>
                  <td className="file-name-cell">{r.job_summary}</td>
                  <td>{Math.round(r.match_score)}%</td>
                  <td>
                    {r.skill_match_percent != null
                      ? `${r.skill_match_percent}%`
                      : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}