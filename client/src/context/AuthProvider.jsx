import { useEffect, useState } from "react";

import { AuthContext } from "./authContext.js";
import { authApi } from "../services/api";

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [initializing, setInitializing] = useState(true);
  const [sessionError, setSessionError] = useState(null);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      try {
        const currentUser = await authApi.me();

        if (active) {
          setUser(currentUser);
        }
      } catch (error) {
        if (active) {
          setUser(null);

          if (error.status !== 401) {
            setSessionError(error.message);
          }
        }
      } finally {
        if (active) {
          setInitializing(false);
        }
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  async function login(credentials) {
    const currentUser = await authApi.login(credentials);

    setUser(currentUser);
    setSessionError(null);

    return currentUser;
  }

  async function register(credentials) {
    const currentUser = await authApi.register(credentials);

    setUser(currentUser);
    setSessionError(null);

    return currentUser;
  }

  async function logout() {
    await authApi.logout();
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        initializing,
        sessionError,
        login,
        register,
        logout,
        isAuthenticated: Boolean(user),
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
