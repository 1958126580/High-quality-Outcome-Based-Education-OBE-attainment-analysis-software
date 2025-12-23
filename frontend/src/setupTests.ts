/**
 * Test Setup Configuration.
 *
 * This file sets up the testing environment for React components.
 * It configures jest-dom matchers and mocks for external dependencies.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import '@testing-library/jest-dom';

// =============================================================================
// Mock Browser APIs
// =============================================================================

/**
 * Mock matchMedia for responsive design tests.
 */
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: jest.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(),
    removeListener: jest.fn(),
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn(),
  })),
});

/**
 * Mock ResizeObserver for component layout tests.
 */
class ResizeObserverMock {
  observe = jest.fn();
  unobserve = jest.fn();
  disconnect = jest.fn();
}

window.ResizeObserver = ResizeObserverMock;

/**
 * Mock IntersectionObserver for lazy loading tests.
 */
class IntersectionObserverMock {
  root = null;
  rootMargin = '';
  thresholds = [];
  observe = jest.fn();
  unobserve = jest.fn();
  disconnect = jest.fn();
  takeRecords = jest.fn().mockReturnValue([]);
}

window.IntersectionObserver = IntersectionObserverMock as unknown as typeof IntersectionObserver;

// =============================================================================
// Mock Storage APIs
// =============================================================================

/**
 * Mock localStorage.
 */
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
  length: 0,
  key: jest.fn(),
};

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock,
});

/**
 * Mock sessionStorage.
 */
const sessionStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn(),
  length: 0,
  key: jest.fn(),
};

Object.defineProperty(window, 'sessionStorage', {
  value: sessionStorageMock,
});

// =============================================================================
// Mock Navigation
// =============================================================================

/**
 * Mock scroll behavior.
 */
window.scrollTo = jest.fn();

/**
 * Mock HTMLElement.scrollIntoView.
 */
Element.prototype.scrollIntoView = jest.fn();

// =============================================================================
// Console Suppression
// =============================================================================

/**
 * Suppress specific console warnings during tests.
 * Useful for ignoring known warnings from third-party libraries.
 */
const originalConsoleError = console.error;
const originalConsoleWarn = console.warn;

beforeAll(() => {
  console.error = (...args) => {
    // Suppress specific React warnings
    if (
      typeof args[0] === 'string' &&
      (args[0].includes('Warning: ReactDOM.render is no longer supported') ||
        args[0].includes('Warning: An update to') ||
        args[0].includes('Warning: validateDOMNesting'))
    ) {
      return;
    }
    originalConsoleError(...args);
  };

  console.warn = (...args) => {
    // Suppress specific warnings
    if (
      typeof args[0] === 'string' &&
      args[0].includes('componentWillReceiveProps has been renamed')
    ) {
      return;
    }
    originalConsoleWarn(...args);
  };
});

afterAll(() => {
  console.error = originalConsoleError;
  console.warn = originalConsoleWarn;
});

// =============================================================================
// Cleanup
// =============================================================================

/**
 * Clean up after each test.
 */
afterEach(() => {
  jest.clearAllMocks();
  localStorageMock.getItem.mockClear();
  localStorageMock.setItem.mockClear();
  localStorageMock.removeItem.mockClear();
});
