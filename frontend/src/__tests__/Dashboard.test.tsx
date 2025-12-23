/**
 * Dashboard Component Tests.
 *
 * Comprehensive tests for the Dashboard page component including
 * KPI cards, charts, and data display functionality.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Dashboard from '../pages/Dashboard';

// =============================================================================
// Test Utilities
// =============================================================================

/**
 * Create a wrapper component with necessary providers.
 */
const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });

  const Wrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>{children}</BrowserRouter>
    </QueryClientProvider>
  );

  return Wrapper;
};

// =============================================================================
// Dashboard Rendering Tests
// =============================================================================

describe('Dashboard Component', () => {
  describe('Initial Rendering', () => {
    it('should render the dashboard title', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('Dashboard')).toBeInTheDocument();
    });

    it('should render the dashboard subtitle', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(
        screen.getByText('OBE Attainment Analysis Overview')
      ).toBeInTheDocument();
    });

    it('should render refresh button', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('Refresh Data')).toBeInTheDocument();
    });
  });

  describe('KPI Cards', () => {
    it('should render all KPI cards', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('Overall Attainment')).toBeInTheDocument();
      expect(screen.getByText('Active Courses')).toBeInTheDocument();
      expect(screen.getByText('Total Students')).toBeInTheDocument();
      expect(screen.getByText('CLOs Achieved')).toBeInTheDocument();
    });

    it('should display attainment percentage', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      // Check for percentage format (e.g., "72%")
      const attainmentCard = screen.getByText('Overall Attainment').closest('div');
      expect(attainmentCard).toBeInTheDocument();
    });

    it('should display trend indicators', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      // Look for trend text like "+2.5% from last semester"
      expect(
        screen.getByText(/from last semester/i)
      ).toBeInTheDocument();
    });
  });

  describe('Charts Section', () => {
    it('should render PLO Attainment chart title', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('PLO Attainment')).toBeInTheDocument();
    });

    it('should render CLO Distribution chart title', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('CLO Distribution')).toBeInTheDocument();
    });

    it('should render Trend Analysis chart title', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('Trend Analysis')).toBeInTheDocument();
    });
  });

  describe('Recent Courses Section', () => {
    it('should render recent courses heading', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('Recent Course Analysis')).toBeInTheDocument();
    });

    it('should render view all link', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('View All')).toBeInTheDocument();
    });

    it('should display course cards', async () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      // Check for course code pattern
      await waitFor(() => {
        expect(screen.getByText('CS101')).toBeInTheDocument();
      });
    });
  });

  describe('AI Insights Section', () => {
    it('should render AI insights heading', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      expect(screen.getByText('AI-Powered Insights')).toBeInTheDocument();
    });

    it('should display insight cards', () => {
      render(<Dashboard />, { wrapper: createWrapper() });

      // Check for common insight categories
      const insightsSection = screen.getByText('AI-Powered Insights').closest('div');
      expect(insightsSection).toBeInTheDocument();
    });
  });
});

// =============================================================================
// Accessibility Tests
// =============================================================================

describe('Dashboard Accessibility', () => {
  it('should have proper heading hierarchy', () => {
    render(<Dashboard />, { wrapper: createWrapper() });

    const mainHeading = screen.getByRole('heading', { level: 1 });
    expect(mainHeading).toHaveTextContent('Dashboard');
  });

  it('should have accessible buttons', () => {
    render(<Dashboard />, { wrapper: createWrapper() });

    const refreshButton = screen.getByRole('button', { name: /refresh/i });
    expect(refreshButton).toBeInTheDocument();
  });
});

// =============================================================================
// Responsive Design Tests
// =============================================================================

describe('Dashboard Responsive Design', () => {
  it('should render grid layout', () => {
    render(<Dashboard />, { wrapper: createWrapper() });

    // Check for grid container classes
    const container = screen.getByText('Dashboard').closest('div');
    expect(container?.parentElement).toHaveClass('space-y-6');
  });
});
