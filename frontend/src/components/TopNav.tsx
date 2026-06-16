import { NavLink, useNavigate } from "react-router-dom";
import { LogOut } from "lucide-react";
import WeekSwitcher from "./WeekSwitcher";
import { useMe, useLogout } from "../api/hooks";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `px-3 py-1.5 rounded text-sm font-medium transition-colors ${
    isActive
      ? "bg-[var(--accent)] text-white"
      : "text-[var(--muted)] hover:text-[var(--text)] hover:bg-[var(--panel2)]"
  }`;

export default function TopNav() {
  const { data: me } = useMe();
  const logout = useLogout();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout.mutate(undefined, { onSuccess: () => navigate("/") });
  };

  return (
    <nav
      className="flex items-center justify-between px-5 py-3 border-b"
      style={{ background: "var(--panel)", borderColor: "var(--line)" }}
    >
      <div className="flex items-center gap-6">
        <span className="text-lg font-bold" style={{ color: "var(--accent)" }}>
          Bandwidth
        </span>
        <div className="flex items-center gap-1">
          <NavLink to="/" className={linkClass} end>
            My Week
          </NavLink>
          <NavLink to="/team" className={linkClass}>
            Team Bandwidth
          </NavLink>
          <NavLink to="/leadership" className={linkClass}>
            Leadership Roll-up
          </NavLink>
          <NavLink to="/projects" className={linkClass}>
            Projects
          </NavLink>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <WeekSwitcher />
        {me && (
          <div className="flex items-center gap-2 ml-2">
            <span className="text-xs" style={{ color: "var(--muted)" }}>
              {me.name}
            </span>
            <button
              onClick={handleLogout}
              className="p-1 rounded hover:bg-[var(--panel2)] transition-colors"
              title="Sign out"
            >
              <LogOut size={14} color="var(--muted)" />
            </button>
          </div>
        )}
      </div>
    </nav>
  );
}
