import { useCallback, useEffect, useState } from "react";

import {
  getSession,
  onAuthStateChange,
} from "../services/auth";

import { AuthContext } from "./AuthContextCore";

export const AuthProvider = ({ children }) => {
  const [session, setSession] = useState(null);
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  const updateSession = useCallback((currentSession) => {
    setSession(currentSession);
    setUser(currentSession?.user ?? null);
  }, []);

  const refreshSession = useCallback(async () => {
    const currentSession = await getSession();

    updateSession(currentSession);

    return currentSession;
  }, [updateSession]);

  useEffect(() => {
    let mounted = true;

    const initializeAuth = async () => {
      try {
        const currentSession = await getSession();

        if (mounted) {
          updateSession(currentSession);
        }
      } catch (error) {
        console.error("Failed to load session:", error);
      } finally {
        if (mounted) {
          setIsLoading(false);
        }
      }
    };

    initializeAuth();

    const subscription = onAuthStateChange(
      (event, currentSession) => {
        if (mounted) {
          updateSession(currentSession);
          setIsLoading(false);
        }
      }
    );

    return () => {
      mounted = false;
      subscription?.unsubscribe();
    };
  }, [updateSession]);

  const value = {
    session,
    user,
    isLoading,
    isAuthenticated: !!user,
    refreshSession,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};