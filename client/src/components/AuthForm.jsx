import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { useAsync } from "../hooks/useAsync";
import ErrorMessage from "./ErrorMessage";

export default function AuthForm({ mode }) {
  const isRegister = mode === "register";

  const { login, register } = useAuth();
  const { execute, loading, error } = useAsync();
  const navigate = useNavigate();

  const [credentials, setCredentials] = useState({
    username: "",
    password: "",
  });

  function handleChange(event) {
    const { name, value } = event.target;

    setCredentials((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    const authenticate = isRegister ? register : login;

    try {
      await execute(() => authenticate(credentials));
      navigate("/", { replace: true });
    } catch {
      // Error is handled by useAsync.
    }
  }

  return (
    <section className="auth-container">
      <h1>{isRegister ? "Create an account" : "Welcome back"}</h1>

      <form className="auth-form" onSubmit={handleSubmit}>
        <label htmlFor="username">Username</label>

        <input id="username" name="username" type="text" value={credentials.username} onChange={handleChange} autoComplete="username" required minLength={3} maxLength={80} disabled={loading} />

        <label htmlFor="password">Password</label>

        <input
          id="password"
          name="password"
          type="password"
          value={credentials.password}
          onChange={handleChange}
          autoComplete={isRegister ? "new-password" : "current-password"}
          required
          minLength={8}
          disabled={loading}
        />

        <ErrorMessage message={error} />

        <button type="submit" disabled={loading}>
          {loading ? "Please wait..." : isRegister ? "Create account" : "Log in"}
        </button>
      </form>

      <p>
        {isRegister ? "Already have an account? " : "Don't have an account? "}

        <Link to={isRegister ? "/login" : "/register"}>{isRegister ? "Log in" : "Register"}</Link>
      </p>
    </section>
  );
}
