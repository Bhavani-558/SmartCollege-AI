
import React, {
  createContext,
  useCallback,
  useContext,
  useRef,
  useState,
} from "react";
import { adminService, removeStoredAdminToken } from "../services/adminService";
import type { AdminUser } from "../types/admin";

interface AdminAuthContextType {
  adminUser: AdminUser | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  sessionChecked: boolean;
  authError: string | null;
  login: (credentials: { username: string; password: string }) => Promise<void>;
  logout: () => Promise<void>;
  clearAuthError: () => void;
  checkSession: () => Promise<boolean>;
}

const AdminAuthContext = createContext<AdminAuthContextType | undefined>(
  undefined
);

export const AdminAuthProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [token, setToken] = useState<string | null>(null);
  const [adminUser, setAdminUser] = useState<AdminUser | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [sessionChecked, setSessionChecked] = useState<boolean>(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const sessionCheckPromiseRef = useRef<Promise<boolean> | null>(null);

  const checkSession = useCallback(async (): Promise<boolean> => {
    if (sessionCheckPromiseRef.current) {
      return sessionCheckPromiseRef.current;
    }

    const requestPromise = (async () => {
      setIsLoading(true);
      try {
        // Verify the session using the HttpOnly authentication cookie.
        const user = await adminService.getMe();

        setToken("cookie-session");
        setAdminUser(user);
        return true;
      } catch {
        // Clear persisted token when session verification fails
        removeStoredAdminToken();
        setToken(null);
        setAdminUser(null);
        return false;
      } finally {
        setSessionChecked(true);
        setIsLoading(false);
        sessionCheckPromiseRef.current = null;
      }
    })();

    sessionCheckPromiseRef.current = requestPromise;
    return requestPromise;
  }, []);

  const login = async (
    credentials: { username: string; password: string }
  ): Promise<void> => {
    setAuthError(null);
    setIsLoading(true);

    try {
      await adminService.login(credentials);

      // Verify the session using the HttpOnly authentication cookie.
      const user = await adminService.getMe();

      setToken("cookie-session");
      setAdminUser(user);
      setSessionChecked(true);
    } catch (err: unknown) {
      setToken(null);
      setAdminUser(null);
      setSessionChecked(true);

      const errorMsg =
        err instanceof Error
          ? err.message
          : "Failed to sign in. Please verify your credentials.";

      setAuthError(errorMsg);
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  const logout = async (): Promise<void> => {
    setIsLoading(true);

    try {
      await adminService.logout();
    } finally {
      // Ensure persisted token is cleared on logout
      removeStoredAdminToken();
      setToken(null);
      setAdminUser(null);
      setAuthError(null);
      setSessionChecked(true);
      setIsLoading(false);
    }
  };

  const clearAuthError = () => setAuthError(null);

  return (
    <AdminAuthContext.Provider
      value={{
        adminUser,
        token,
        isAuthenticated: !!token && !!adminUser,
        isLoading,
        sessionChecked,
        authError,
        login,
        logout,
        clearAuthError,
        checkSession,
      }}
    >
      {children}
    </AdminAuthContext.Provider>
  );
};

export function useAdminAuth(): AdminAuthContextType {
  const context = useContext(AdminAuthContext);

  if (!context) {
    throw new Error("useAdminAuth must be used within an AdminAuthProvider");
  }

  return context;
}
