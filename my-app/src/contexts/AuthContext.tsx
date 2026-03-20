'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { User, login as apiLogin, register as apiRegister, logout as apiLogout, getCurrentUser } from '@/lib/api';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string, redirectTo?: string) => Promise<void>;
  register: (email: string, username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('access_token');
      if (token) {
        try {
          const currentUser = await getCurrentUser();
          console.log('User loaded from token:', currentUser);
          setUser(currentUser);
        } catch (error) {
          // Only log if it's not an Unauthorized error (expected when token is invalid/expired)
          if (error instanceof Error && error.message !== 'Unauthorized') {
            console.error('Failed to load user from token:', error);
          }
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = async (email: string, password: string, redirectTo?: string) => {
    await apiLogin(email, password);
    const currentUser = await getCurrentUser();
    console.log('User logged in:', currentUser);
    setUser(currentUser);

    // Role-based redirect
    if (redirectTo) {
      window.location.href = redirectTo;
    } else if (currentUser.role === 'admin') {
      window.location.href = '/admin';
    } else if (currentUser.role === 'creator') {
      window.location.href = '/creator';  // Redirect creators to creator dashboard
    } else {
      // Default user role
      window.location.href = '/user';
    }
  };

  const register = async (email: string, username: string, password: string) => {
    await apiRegister(email, username, password);
  };

  const logout = async () => {
    await apiLogout();
    setUser(null);
  };

  const refreshUser = async () => {
    try {
      const currentUser = await getCurrentUser();
      setUser(currentUser);
    } catch (error) {
      console.error('Failed to refresh user:', error);
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        register,
        logout,
        refreshUser,
      }}
    >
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
