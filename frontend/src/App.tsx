/**
 * Main Application Component.
 *
 * This component sets up the application routing and layout structure.
 * It includes:
 * - Route definitions for all pages
 * - Authentication protection
 * - Layout components
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';

import Layout from './components/common/Layout';
import LoadingSpinner from './components/common/LoadingSpinner';
import { useAuthStore } from './store/authStore';

// Lazy load pages for better performance
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Login = lazy(() => import('./pages/Login'));
const Programs = lazy(() => import('./pages/Programs'));
const Courses = lazy(() => import('./pages/Courses'));
const Outcomes = lazy(() => import('./pages/Outcomes'));
const Analysis = lazy(() => import('./pages/Analysis'));
const Reports = lazy(() => import('./pages/Reports'));
const Students = lazy(() => import('./pages/Students'));
const Settings = lazy(() => import('./pages/Settings'));

/**
 * Protected Route component for authentication.
 *
 * @param children - Child components to render if authenticated
 */
interface ProtectedRouteProps {
  children: React.ReactNode;
}

const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children }) => {
  const { isAuthenticated } = useAuthStore();

  // For demo purposes, always allow access
  // In production, uncomment the redirect
  // if (!isAuthenticated) {
  //   return <Navigate to="/login" replace />;
  // }

  return <>{children}</>;
};

/**
 * Loading fallback component for lazy-loaded routes.
 */
const PageLoader: React.FC = () => (
  <div className="flex items-center justify-center min-h-screen">
    <LoadingSpinner size="lg" />
  </div>
);

/**
 * Main Application Component.
 */
const App: React.FC = () => {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<Login />} />

        {/* Protected routes with layout */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          {/* Dashboard - default route */}
          <Route index element={<Dashboard />} />
          <Route path="dashboard" element={<Navigate to="/" replace />} />

          {/* Academic management */}
          <Route path="programs" element={<Programs />} />
          <Route path="courses" element={<Courses />} />

          {/* Outcomes management */}
          <Route path="outcomes" element={<Outcomes />} />

          {/* Analysis */}
          <Route path="analysis" element={<Analysis />} />

          {/* Reports */}
          <Route path="reports" element={<Reports />} />

          {/* Students */}
          <Route path="students" element={<Students />} />

          {/* Settings */}
          <Route path="settings" element={<Settings />} />
        </Route>

        {/* Catch all - redirect to dashboard */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
};

export default App;
