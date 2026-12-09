import { Link, NavLink, useNavigate } from "react-router-dom";
import { LayoutDashboard, Boxes, LogOut, CircleUserRound } from "lucide-react";

import { useAuth } from "../hooks/useAuth";
import { useAsync } from "../hooks/useAsync";
import Brand from "./Brand";
import ErrorMessage from "./ErrorMessage";

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const { execute, loading, error } = useAsync();
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await execute(() => logout());
      navigate("/login", { replace: true });
    } catch {
      // Error is handled by useAsync.
    }
  }

  return (
    <header className="navbar">
      <Brand />

      <nav aria-label="Main navigation">
        {isAuthenticated ? (
          <>
            <NavLink to="/" end>
              <LayoutDashboard size={17} aria-hidden="true" />
              Dashboard
            </NavLink>

            <NavLink to="/assets">
              <Boxes size={17} aria-hidden="true" />
              Assets
            </NavLink>

            <span className="nav-user">
              <CircleUserRound size={18} aria-hidden="true" />
              {user?.username}
            </span>

            <button type="button" onClick={handleLogout} disabled={loading}>
              <LogOut size={16} aria-hidden="true" />

              {loading ? "Logging out..." : "Log out"}
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Log in</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </nav>

      <ErrorMessage message={error} />
    </header>
  );
}
