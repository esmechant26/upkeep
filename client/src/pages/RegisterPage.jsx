import { Navigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import AuthForm from "../components/AuthForm";
import Loading from "../components/Loading";

export default function RegisterPage() {
  const { isAuthenticated, initializing } = useAuth();

  if (initializing) {
    return <Loading />;
  }

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  return <AuthForm mode="register" />;
}
