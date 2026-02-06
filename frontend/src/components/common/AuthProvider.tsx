'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User } from '@/types';

interface AuthContextType {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (userData: User, authToken: string) => void;
  logout: () => void;
  checkAuthStatus: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);

  // Initialize auth state from localStorage on mount
  useEffect(() => {
    const initAuth = async () => {
      await checkAuthStatus();
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const checkAuthStatus = () => {
    if (typeof window === 'undefined') {
      setIsAuthenticated(false);
      return;
    }

    const storedToken = localStorage.getItem('auth_token');
    const storedUser = localStorage.getItem('auth_user');

    if (storedToken && storedUser) {
      try {
        // Validate the token before setting it
        const tokenParts = storedToken.split('.');
        if (tokenParts.length === 3) {
          // Decode the payload (second part), accounting for base64 padding
          let payloadString = tokenParts[1];
          while (payloadString.length % 4) {
            payloadString += '=';
          }

          // Use a safer base64 decoder that handles unicode characters
          const binary = atob(payloadString);
          const bytes = new Uint8Array(binary.length);
          for (let i = 0; i < binary.length; i++) {
            bytes[i] = binary.charCodeAt(i);
          }
          const decodedPayload = new TextDecoder().decode(bytes);
          const payload = JSON.parse(decodedPayload);

          const currentTime = Math.floor(Date.now() / 1000);

          if (payload.exp && payload.exp < currentTime) {
            // Token has expired, remove it
            localStorage.removeItem('auth_token');
            localStorage.removeItem('auth_user');
            setUser(null);
            setToken(null);
            setIsAuthenticated(false);
            return;
          }
        }

        const parsedUser = JSON.parse(storedUser);
        setUser(parsedUser);
        setToken(storedToken);
        setIsAuthenticated(true);
      } catch (error) {
        console.error('Failed to parse stored auth data:', error);
        // Clear invalid data
        localStorage.removeItem('auth_token');
        localStorage.removeItem('auth_user');
        setUser(null);
        setToken(null);
        setIsAuthenticated(false);
      }
    } else {
      setUser(null);
      setToken(null);
      setIsAuthenticated(false);
    }
  };

  const login = (userData: User, authToken: string) => {
    if (typeof window !== 'undefined') {
      // Validate the token before storing it
      try {
        // Decode and validate the token
        const tokenParts = authToken.split('.');
        if (tokenParts.length !== 3) {
          throw new Error('Invalid token format');
        }

        // Decode the payload (second part), accounting for base64 padding
        let payloadString = tokenParts[1];
        while (payloadString.length % 4) {
          payloadString += '=';
        }

        // Use a safer base64 decoder that handles unicode characters
        const binary = atob(payloadString);
        const bytes = new Uint8Array(binary.length);
        for (let i = 0; i < binary.length; i++) {
          bytes[i] = binary.charCodeAt(i);
        }
        const decodedPayload = new TextDecoder().decode(bytes);
        const payload = JSON.parse(decodedPayload);

        const currentTime = Math.floor(Date.now() / 1000);

        if (payload.exp && payload.exp < currentTime) {
          throw new Error('Token has already expired');
        }
      } catch (error) {
        console.error('Invalid token provided:', error);
        throw new Error('Received invalid authentication token');
      }

      localStorage.setItem('auth_token', authToken);
      localStorage.setItem('auth_user', JSON.stringify(userData));

      setUser(userData);
      setToken(authToken);
      setIsAuthenticated(true);
    }
  };

  const logout = () => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('auth_token');
      localStorage.removeItem('auth_user');
    }

    setUser(null);
    setToken(null);
    setIsAuthenticated(false);
  };

  const value: AuthContextType = {
    user,
    token,
    isAuthenticated,
    isLoading,
    login,
    logout,
    checkAuthStatus
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};