import { useState, useCallback } from 'react';
import { authApi } from '@/lib/api';
import { useAuth } from '@/components/common/AuthProvider';
import { User } from '@/types';

export const useAuthHook = () => {
  const { user, token, isAuthenticated, isLoading: contextIsLoading, login: contextLogin, logout: contextLogout } = useAuth();
  const [localIsLoading, setLocalIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const login = useCallback(async (email: string, password: string) => {
    setLocalIsLoading(true);
    setError(null);

    try {
      const response = await authApi.login(email, password);
      const { user_id, email: userEmail, token } = response.data;

      const userData: User = { id: user_id, email: userEmail };

      // Use the context login function to update auth state
      contextLogin(userData, token);

      return { user: userData, token };
    } catch (err: any) {
      const errorMessage =
        err.response?.data?.error || 'Login failed. Please try again.';
      setError(errorMessage);
      throw new Error(errorMessage);
    } finally {
      setLocalIsLoading(false);
    }
  }, [contextLogin]);

  const signup = useCallback(
    async (email: string, password: string, confirmPassword: string) => {
      setLocalIsLoading(true);
      setError(null);

      if (password !== confirmPassword) {
        setError("Passwords don't match");
        setLocalIsLoading(false);
        throw new Error("Passwords don't match");
      }

      try {
        const response = await authApi.signup(email, password);
        const { user_id, email: userEmail, token } = response.data;

        const userData: User = { id: user_id, email: userEmail };

        // Use the context login function to update auth state
        contextLogin(userData, token);

        return { user: userData, token };
      } catch (err: any) {
        const errorMessage =
          err.response?.data?.error || 'Signup failed. Please try again.';
        setError(errorMessage);
        throw new Error(errorMessage);
      } finally {
        setLocalIsLoading(false);
      }
    },
    [contextLogin]
  );

  const logout = useCallback(() => {
    contextLogout();
  }, [contextLogout]);

  return {
    user,
    token,
    isAuthenticated,
    isLoading: contextIsLoading || localIsLoading,
    error,
    login,
    signup,
    logout,
  };
};
