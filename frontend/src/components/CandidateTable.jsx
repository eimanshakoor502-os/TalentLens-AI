import { Fragment, useState } from "react";
import { ChevronDown, ChevronUp } from "lucide-react";

function scoreColor(score) {
  if (score >= 60) return "var(--success)";
  if (score >= 35) return "var(--warning)";
  return "var(--danger)";
}

export default function CandidateTable({ candidates, jobSkillCount }) {
  const [openRank, setOpenRank] = useState(null);

  return (
    <div className="card table-card">
      <table className="candidate-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Resume</th>
            <th>Match score</th>
            <th>Skill match</th>
            <th>Required skills</th>
            <th>Education</th>
            <th>Experience</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {candidates.map((c) => {
            const isOpen = openRank === c.rank;
            return (
              <Fragment key={c.rank}>
                <tr
                  className="candidate-row"
                  onClick={() => setOpenRank(isOpen ? null : c.rank)}
                >
                  <td>
                    <span className="rank-badge">{c.rank}</span>
                  </td>
                  <td className="file-name-cell">{c.filename}</td>
                  <td>
                    <div className="score-cell">
                      <div className="bar">
                        <div
                          className="bar-fill"
                          style={{
                            width: `${c.match_score}%`,
                            background: scoreColor(c.match_score),
                          }}
                        />
                      </div>
                      <span>{Math.round(c.match_score)}%</span>
                    </div>
                  </td>
                  <td>
                    {c.skill_match_percent != null
                      ? `${c.skill_match_percent}%`
                      : "—"}
                  </td>
                  <td>
                    {c.matched_skills.length}/{jobSkillCount}
                  </td>
                  <td className="chevron-cell">
                    {isOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                                      <td>{c.highest_education || "—"}</td>
                  <td>
                    {c.experience_years > 0 ? `${c.experience_years} yr` : "—"}
                  </td>
                  </td>
                </tr>

                {isOpen && (
                  <tr className="detail-row">
                    <td colSpan={8}>
                      <div className="detail-block">
                        <p className="detail-title">Matched skills</p>
                        <div className="chips">
                          {c.matched_skills.length === 0 && (
                            <span className="empty-text">None</span>
                          )}
                          {c.matched_skills.map((s) => (
                            <span key={s} className="chip success">
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                      <div className="detail-block">
                        <p className="detail-title">Missing skills</p>
                        <div className="chips">
                          {c.missing_skills.length === 0 && (
                            <span className="empty-text">None</span>
                          )}
                          {c.missing_skills.map((s) => (
                            <span key={s} className="chip danger">
                              {s}
                            </span>
                          ))}
                        </div>
                      </div>
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}