export default function SkillList({
  title,
  skills,
  variant,
  emptyText,
  icon: Icon,
  limit = 100,
}) {
  const visible = skills.slice(0, limit);
  const hidden = skills.length - visible.length;

  return (
    <div className="card skill-card">
      <div className="skill-card-header">
        <Icon size={18} className={`skill-icon ${variant}`} />
        <h4>{title}</h4>
        <span className="count">{skills.length}</span>
      </div>

      {skills.length === 0 ? (
        <p className="empty-text">{emptyText}</p>
      ) : (
        <div className="chips">
          {visible.map((skill) => (
            <span key={skill} className={`chip ${variant}`}>
              {skill}
            </span>
          ))}
          {hidden > 0 && <span className="chip neutral">+{hidden} more</span>}
        </div>
      )}
    </div>
  );
}