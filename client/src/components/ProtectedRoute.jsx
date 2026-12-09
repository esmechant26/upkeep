import { Navigate, Outlet } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import Loading from "./Loading";
import ErrorMessage from "./ErrorMessage";

export default function ProtectedRoute() {
  const { isAuthenticated, initializing, sessionError } = useAuth();

  if (initializing) {
    return <Loading message="Restoring session..." />;
  }

  if (sessionError) {
    return (
      <div>
        <ErrorMessage message={sessionError} />

        <button onClick={() => window.location.reload()}>Retry</button>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
