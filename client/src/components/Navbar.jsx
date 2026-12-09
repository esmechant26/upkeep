import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { useAsync } from "../hooks/useAsync";
import ErrorMessage from "./ErrorMessage";

export default function Navbar() {
  const { user, logout, isAuthenticated } = useAuth();
  const { execute, loading, error } = useAsync();
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await execute(logout);
      navigate("/login", { replace: true });
    } catch {
      // Error is handled by useAsync.
    }
  }

  return (
    <header className="navbar">
      <Link className="brand" to="/">
        Upkeep
      </Link>

      <nav aria-label="Main navigation">
        {isAuthenticated ? (
          <>
            <NavLink to="/" end>
              Dashboard
            </NavLink>
            <NavLink to="/assets">Assets</NavLink>

            <span>{user.username}</span>

            <button onClick={handleLogout} disabled={loading}>
              {loading ? "Logging out..." : "Log out"}
            </button>
          </>
        ) : (
          <>
            <NavLink to="/login">Log in</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </nav>

      <ErrorMessage message={error} />
    </header>
  );
}
