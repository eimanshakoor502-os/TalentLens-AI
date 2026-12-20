import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  ScanSearch,
  Users,
  Briefcase,
  FileText,
  BrainCircuit,
} from "lucide-react";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/analyzer", label: "Resume Analyzer", icon: ScanSearch },
  { to: "/candidates", label: "Candidates", icon: Users },
  { to: "/recommendations", label: "Job Matches", icon: Briefcase },
  { to: "/reports", label: "Reports", icon: FileText },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <BrainCircuit size={22} />
        </div>
        <div className="brand-text">
          <h1>TalentLens</h1>
          <span>AI Recruitment</span>
        </div>
      </div>

      <nav>
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end
            className={({ isActive }) =>
              isActive ? "nav-link active" : "nav-link"
            }
          >
            <Icon size={18} />
            <span className="nav-label">{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        Match scores show similarity to job requirements, not candidate quality.
      </div>
    </aside>
  );
}