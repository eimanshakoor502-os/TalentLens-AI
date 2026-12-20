import { useEffect, useState } from "react";
import { FileText, Target, Trophy, Cpu } from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import api, { getStats } from "../services/api";
import StatCard from "../components/StatCard";

export default function Dashboard() {
  const [status, setStatus] = useState("checking");
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api
      .get("/health")
      .then(() => setStatus("online"))
      .catch(() => setStatus("offline"));

    getStats()
      .then(setStats)
      .catch(() => setStats(null));
  }, []);

  const statusText = {
    checking: "Checking...",
    online: "API Online",
    offline: "API Offline",
  }[status];

  const hasData = stats && stats.total > 0;

  return (
    <div>
      <header className="page-header">
        <div>
          <h2>Dashboard</h2>
          <p>Overview of your recruitment analysis</p>
        </div>
        <span className={`status-pill ${status}`}>
          <span className="dot" />
          {statusText}
        </span>
      </header>

      <section className="stats-grid">
        <StatCard
          icon={FileText}
          label="Resumes Analyzed"
          value={stats ? stats.total : "0"}
          hint={hasData ? "All time" : "Analyze your first resume"}
        />
        <StatCard
          icon={Target}
          label="Average Match"
          value={stats?.average_match != null ? `${stats.average_match}%` : "—"}
          hint="Similarity to job requirements"
        />
        <StatCard
          icon={Trophy}
          label="Best Match"
          value={stats?.best_match != null ? `${stats.best_match}%` : "—"}
          hint="Highest score so far"
        />
        <StatCard
          icon={Cpu}
          label="Matching Engine"
          value="TF-IDF"
          hint="Calibrated baseline"
        />
      </section>

      {hasData ? (
        <section className="dashboard-grid">
          <div className="card">
            <h3 className="section-title">Score distribution</h3>
            <ResponsiveContainer width="100%" height={260}>
              <BarChart data={stats.distribution}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#24304f"
                  vertical={false}
                />
                <XAxis dataKey="range" stroke="#8b95b3" fontSize={12} />
                <YAxis allowDecimals={false} stroke="#8b95b3" fontSize={12} />
                <Tooltip
                  contentStyle={{
                    background: "#121a2f",
                    border: "1px solid #24304f",
                    borderRadius: 8,
                    color: "#e6e9f2",
                  }}
                  cursor={{ fill: "rgba(79,140,255,0.08)" }}
                />
                <Bar
                  dataKey="count"
                  name="Resumes"
                  fill="#4f8cff"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="card">
            <h3 className="section-title">Most common missing skills</h3>
            {stats.top_missing.length === 0 ? (
              <p className="empty-text">No missing skills recorded yet.</p>
            ) : (
              <ul className="missing-list">
                {stats.top_missing.map((item) => (
                  <li key={item.skill}>
                    <span>{item.skill}</span>
                    <span className="count">{item.count}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </section>
      ) : (
        <section className="card welcome-card">
          <h3>Welcome to TalentLens AI</h3>
          <p>
            Upload a PDF resume, paste a job description, and get a match score
            with matched and missing skills. Your charts and statistics will
            appear here after your first analysis. Scores show similarity to the
            job requirements and are not a judgement of candidate quality.
          </p>
        </section>
      )}
    </div>
  );
}