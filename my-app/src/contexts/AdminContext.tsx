'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';
import { useAuth } from './AuthContext';

interface AdminContextType {
  isAdmin: boolean;
  isLoading: boolean;
  checkAdminAccess: () => void;
}

const AdminContext = createContext<AdminContextType | undefined>(undefined);

export function AdminProvider({ children }: { children: React.ReactNode }) {
  const { user, isAuthenticated } = useAuth();
  const [isAdmin, setIsAdmin] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (isAuthenticated && user) {
      // Check if user has admin role
      setIsAdmin(user.role === 'admin');
    } else {
      setIsAdmin(false);
    }
    setIsLoading(false);
  }, [isAuthenticated, user]);

  const checkAdminAccess = () => {
    if (isAuthenticated && user) {
      setIsAdmin(user.role === 'admin');
    }
  };

  return (
    <AdminContext.Provider value={{ isAdmin, isLoading, checkAdminAccess }}>
      {children}
    </AdminContext.Provider>
  );
}

export function useAdmin() {
  const context = useContext(AdminContext);
  if (context === undefined) {
    throw new Error('useAdmin must be used within an AdminProvider');
  }
  return context;
}
