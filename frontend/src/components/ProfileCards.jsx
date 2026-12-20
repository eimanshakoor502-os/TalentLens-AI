import { GraduationCap, Briefcase } from "lucide-react";

const STATUS = {
  met: { text: "Requirement met", cls: "success" },
  not_met: { text: "Below requirement", cls: "danger" },
  not_detected: { text: "Could not detect", cls: "neutral" },
  no_requirement: { text: "Not specified in job", cls: "neutral" },
};

function StatusTag({ status }) {
  const item = STATUS[status] || STATUS.no_requirement;
  return <span className={`status-tag ${item.cls}`}>{item.text}</span>;
}

export default function ProfileCards({ profile }) {
  const { education, experience } = profile;

  const experienceText =
    experience.estimated_years > 0
      ? `${experience.estimated_years} years (estimated)`
      : "No experience detected";

  return (
    <div>
      <div className="skills-grid">
        <div className="card">
          <div className="skill-card-header">
            <GraduationCap size={18} className="skill-icon neutral" />
            <h4>Education</h4>
          </div>
          <p className="profile-main">
            {education.highest_level || "Not detected"}
          </p>
          <p className="profile-sub">
            Job requires: {education.required_level || "Not specified"}
          </p>
          <StatusTag status={education.status} />
        </div>

        <div className="card">
          <div className="skill-card-header">
            <Briefcase size={18} className="skill-icon neutral" />
            <h4>Experience</h4>
          </div>
          <p className="profile-main">{experienceText}</p>
          <p className="profile-sub">
            Job requires:{" "}
            {experience.required_years
              ? `${experience.required_years}+ years`
              : "Not specified"}
            {experience.source && ` · based on ${experience.source}`}
          </p>
          <StatusTag status={experience.status} />
        </div>
      </div>
      <p className="profile-note">
        Education and experience are detected automatically and may be
        inaccurate. They are shown for information and do not change the match
        score.
      </p>
    </div>
  );
}