import { useEffect, useState } from "react";

function getLevel(score) {
  if (score >= 60) return { label: "Strong match", color: "var(--success)" };
  if (score >= 35) return { label: "Moderate match", color: "var(--warning)" };
  return { label: "Low match", color: "var(--danger)" };
}

export default function MatchScore({ score }) {
  const [shown, setShown] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => setShown(score), 100);
    return () => clearTimeout(timer);
  }, [score]);

  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (shown / 100) * circumference;
  const level = getLevel(score);

  return (
    <div className="gauge">
      <div className="gauge-ring">
        <svg width="140" height="140" viewBox="0 0 140 140">
          <circle cx="70" cy="70" r={radius} className="gauge-track" />
          <circle
            cx="70"
            cy="70"
            r={radius}
            className="gauge-fill"
            stroke={level.color}
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            transform="rotate(-90 70 70)"
          />
        </svg>
        <div className="gauge-center">
          <span className="gauge-value">{Math.round(score)}%</span>
        </div>
      </div>
      <p className="gauge-label" style={{ color: level.color }}>
        {level.label}
      </p>
    </div>
  );
}