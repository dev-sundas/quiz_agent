'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';

type Role = 'user' | 'creator' | 'admin';

interface UseRoleProtectionOptions {
  requiredRole: Role | Role[];
  redirectUrl?: string;
}

export function useRoleProtection({ requiredRole, redirectUrl = '/access-denied' }: UseRoleProtectionOptions) {
  const { user, isAuthenticated, isLoading } = useAuth();
  const router = useRouter();
  const [isAuthorized, setIsAuthorized] = useState(false);
  const [hasRedirected, setHasRedirected] = useState(false);

  useEffect(() => {
    // Don't redirect if already loading or already redirected
    if (isLoading || hasRedirected) {
      return;
    }

    console.log('Role protection check:', { 
      isAuthenticated, 
      userRole: user?.role,
      requiredRole,
      path: window.location.pathname 
    });

    if (!isAuthenticated || !user) {
      console.log('Not authenticated, redirecting to login');
      setHasRedirected(true);
      router.push('/login');
      return;
    }

    const requiredRoles = Array.isArray(requiredRole) ? requiredRole : [requiredRole];
    const userRole = user.role as Role;
    const hasAccess = requiredRoles.includes(userRole);

    console.log('Access check:', { userRole, requiredRoles, hasAccess });

    if (!hasAccess) {
      console.log('No access, redirecting to access denied');
      setHasRedirected(true);
      router.push(`${redirectUrl}?required=${requiredRoles.join(',')}&current=${userRole}`);
      return;
    }

    // User has access
    setIsAuthorized(true);
  }, [isAuthenticated, isLoading, user, requiredRole, redirectUrl, router, hasRedirected]);

  return { isLoading: isLoading || !isAuthorized, isAuthorized };
}
