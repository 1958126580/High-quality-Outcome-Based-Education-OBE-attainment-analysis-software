/**
 * Authentication Store using Zustand.
 *
 * This store manages authentication state including:
 * - User information
 * - Authentication tokens
 * - Login/logout actions
 * - Token persistence
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';

import type { User, AuthTokens } from '../types';

/**
 * Authentication store state interface.
 */
interface AuthState {
  /** Current authenticated user */
  user: User | null;
  /** Authentication tokens */
  tokens: AuthTokens | null;
  /** Whether user is authenticated */
  isAuthenticated: boolean;
  /** Whether auth is being checked/loaded */
  isLoading: boolean;

  // Actions
  /** Set user after successful login */
  setUser: (user: User) => void;
  /** Set authentication tokens */
  setTokens: (tokens: AuthTokens) => void;
  /** Login action */
  login: (user: User, tokens: AuthTokens) => void;
  /** Logout action */
  logout: () => void;
  /** Set loading state */
  setLoading: (loading: boolean) => void;
  /** Check if user has specific role */
  hasRole: (roles: string[]) => boolean;
}

/**
 * Authentication store with persistence.
 *
 * @example
 * ```tsx
 * const { user, isAuthenticated, login, logout } = useAuthStore();
 *
 * // Login
 * login(userData, tokenData);
 *
 * // Check authentication
 * if (isAuthenticated) {
 *   console.log(`Logged in as ${user?.fullName}`);
 * }
 *
 * // Logout
 * logout();
 * ```
 */
export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      tokens: null,
      isAuthenticated: false,
      isLoading: true,

      setUser: (user) => {
        set({ user, isAuthenticated: !!user });
      },

      setTokens: (tokens) => {
        set({ tokens });
      },

      login: (user, tokens) => {
        set({
          user,
          tokens,
          isAuthenticated: true,
          isLoading: false,
        });
      },

      logout: () => {
        set({
          user: null,
          tokens: null,
          isAuthenticated: false,
          isLoading: false,
        });
        // Clear any stored data
        localStorage.removeItem('obe-auth');
      },

      setLoading: (loading) => {
        set({ isLoading: loading });
      },

      hasRole: (roles) => {
        const { user } = get();
        if (!user) return false;
        return roles.includes(user.role);
      },
    }),
    {
      name: 'obe-auth',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        user: state.user,
        tokens: state.tokens,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

/**
 * Hook to get access token for API calls.
 */
export const useAccessToken = (): string | null => {
  const tokens = useAuthStore((state) => state.tokens);
  return tokens?.accessToken ?? null;
};

/**
 * Hook to check if user has admin role.
 */
export const useIsAdmin = (): boolean => {
  const user = useAuthStore((state) => state.user);
  return user?.role === 'admin';
};

/**
 * Hook to check if user has instructor role or higher.
 */
export const useIsInstructor = (): boolean => {
  const user = useAuthStore((state) => state.user);
  if (!user) return false;
  return ['admin', 'coordinator', 'instructor'].includes(user.role);
};
