/**
 * API Service for OBE Analysis Frontend.
 *
 * This module provides a centralized API client using Axios with:
 * - Automatic token injection
 * - Request/response interceptors
 * - Error handling
 * - Type-safe API methods
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import toast from 'react-hot-toast';

import type {
  User,
  AuthTokens,
  LoginCredentials,
  Program,
  Course,
  CourseOffering,
  Semester,
  GraduateAttribute,
  ProgramLearningOutcome,
  CourseLearningOutcome,
  Assessment,
  Student,
  AnalysisTask,
  AnalysisResult,
  ApiError,
} from '../types';

// API base URL from environment or default
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

/**
 * Create Axios instance with default configuration.
 */
const createApiClient = (): AxiosInstance => {
  const client = axios.create({
    baseURL: API_BASE_URL,
    headers: {
      'Content-Type': 'application/json',
    },
    timeout: 30000, // 30 second timeout
  });

  // Request interceptor to add auth token
  client.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      const authData = localStorage.getItem('obe-auth');
      if (authData) {
        try {
          const { state } = JSON.parse(authData);
          if (state?.tokens?.accessToken) {
            config.headers.Authorization = `Bearer ${state.tokens.accessToken}`;
          }
        } catch {
          // Invalid stored data, ignore
        }
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  // Response interceptor for error handling
  client.interceptors.response.use(
    (response) => response,
    (error: AxiosError<ApiError>) => {
      const message = error.response?.data?.detail || 'An error occurred';

      // Handle specific error codes
      if (error.response?.status === 401) {
        // Unauthorized - clear auth and redirect
        localStorage.removeItem('obe-auth');
        window.location.href = '/login';
        toast.error('Session expired. Please login again.');
      } else if (error.response?.status === 403) {
        toast.error('You do not have permission to perform this action.');
      } else if (error.response?.status === 404) {
        toast.error('Resource not found.');
      } else if (error.response?.status >= 500) {
        toast.error('Server error. Please try again later.');
      } else {
        toast.error(message);
      }

      return Promise.reject(error);
    }
  );

  return client;
};

// Create API client instance
const api = createApiClient();

// =============================================================================
// Authentication API
// =============================================================================

export const authApi = {
  /**
   * Login with email and password.
   */
  login: async (credentials: LoginCredentials): Promise<AuthTokens> => {
    const response = await api.post<AuthTokens>('/auth/login', credentials);
    return response.data;
  },

  /**
   * Register a new user.
   */
  register: async (data: {
    email: string;
    username: string;
    password: string;
    fullName: string;
  }): Promise<User> => {
    const response = await api.post<User>('/auth/register', data);
    return response.data;
  },

  /**
   * Get current user profile.
   */
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<User>('/auth/me');
    return response.data;
  },

  /**
   * Refresh access token.
   */
  refreshToken: async (refreshToken: string): Promise<AuthTokens> => {
    const response = await api.post<AuthTokens>('/auth/refresh', {
      refresh_token: refreshToken,
    });
    return response.data;
  },
};

// =============================================================================
// Academic API
// =============================================================================

export const academicApi = {
  // Programs
  getPrograms: async (): Promise<Program[]> => {
    const response = await api.get<Program[]>('/academic/programs');
    return response.data;
  },

  getProgram: async (id: number): Promise<Program> => {
    const response = await api.get<Program>(`/academic/programs/${id}`);
    return response.data;
  },

  createProgram: async (data: Partial<Program>): Promise<Program> => {
    const response = await api.post<Program>('/academic/programs', data);
    return response.data;
  },

  // Courses
  getCourses: async (programId?: number): Promise<Course[]> => {
    const params = programId ? { program_id: programId } : {};
    const response = await api.get<Course[]>('/academic/courses', { params });
    return response.data;
  },

  getCourse: async (id: number): Promise<Course> => {
    const response = await api.get<Course>(`/academic/courses/${id}`);
    return response.data;
  },

  createCourse: async (data: Partial<Course>): Promise<Course> => {
    const response = await api.post<Course>('/academic/courses', data);
    return response.data;
  },

  // Semesters
  getSemesters: async (): Promise<Semester[]> => {
    const response = await api.get<Semester[]>('/academic/semesters');
    return response.data;
  },

  // Offerings
  getOfferings: async (params?: {
    semesterId?: number;
    courseId?: number;
  }): Promise<CourseOffering[]> => {
    const response = await api.get<CourseOffering[]>('/academic/offerings', { params });
    return response.data;
  },
};

// =============================================================================
// Outcomes API
// =============================================================================

export const outcomesApi = {
  // Graduate Attributes
  getGAs: async (): Promise<GraduateAttribute[]> => {
    const response = await api.get<GraduateAttribute[]>('/outcomes/ga');
    return response.data;
  },

  createGA: async (data: Partial<GraduateAttribute>): Promise<GraduateAttribute> => {
    const response = await api.post<GraduateAttribute>('/outcomes/ga', data);
    return response.data;
  },

  // PLOs
  getPLOs: async (programId?: number): Promise<ProgramLearningOutcome[]> => {
    const params = programId ? { program_id: programId } : {};
    const response = await api.get<ProgramLearningOutcome[]>('/outcomes/plo', { params });
    return response.data;
  },

  createPLO: async (data: Partial<ProgramLearningOutcome>): Promise<ProgramLearningOutcome> => {
    const response = await api.post<ProgramLearningOutcome>('/outcomes/plo', data);
    return response.data;
  },

  // CLOs
  getCLOs: async (courseId?: number): Promise<CourseLearningOutcome[]> => {
    const params = courseId ? { course_id: courseId } : {};
    const response = await api.get<CourseLearningOutcome[]>('/outcomes/clo', { params });
    return response.data;
  },

  createCLO: async (data: Partial<CourseLearningOutcome>): Promise<CourseLearningOutcome> => {
    const response = await api.post<CourseLearningOutcome>('/outcomes/clo', data);
    return response.data;
  },

  // Mappings
  getCLOPLOMappings: async (): Promise<any[]> => {
    const response = await api.get('/outcomes/mappings/clo-plo');
    return response.data;
  },

  getPLOGAMappings: async (): Promise<any[]> => {
    const response = await api.get('/outcomes/mappings/plo-ga');
    return response.data;
  },
};

// =============================================================================
// Assessments API
// =============================================================================

export const assessmentsApi = {
  getAssessmentTypes: async (): Promise<any[]> => {
    const response = await api.get('/assessments/types');
    return response.data;
  },

  getAssessments: async (offeringId?: number): Promise<Assessment[]> => {
    const params = offeringId ? { offering_id: offeringId } : {};
    const response = await api.get<Assessment[]>('/assessments', { params });
    return response.data;
  },

  getAssessment: async (id: number): Promise<Assessment> => {
    const response = await api.get<Assessment>(`/assessments/${id}`);
    return response.data;
  },

  createAssessment: async (data: Partial<Assessment>): Promise<Assessment> => {
    const response = await api.post<Assessment>('/assessments', data);
    return response.data;
  },

  getScores: async (assessmentId: number): Promise<any[]> => {
    const response = await api.get(`/assessments/${assessmentId}/scores`);
    return response.data;
  },

  uploadScores: async (assessmentId: number, scores: any[]): Promise<void> => {
    await api.post(`/assessments/${assessmentId}/scores/bulk`, {
      assessment_id: assessmentId,
      scores,
    });
  },
};

// =============================================================================
// Students API
// =============================================================================

export const studentsApi = {
  getStudents: async (params?: {
    programId?: number;
    status?: string;
    limit?: number;
    offset?: number;
  }): Promise<Student[]> => {
    const response = await api.get<Student[]>('/students', { params });
    return response.data;
  },

  getStudent: async (id: number): Promise<Student> => {
    const response = await api.get<Student>(`/students/${id}`);
    return response.data;
  },

  getStudentAttainment: async (
    studentId: number,
    offeringId?: number
  ): Promise<any> => {
    const params = offeringId ? { offering_id: offeringId } : {};
    const response = await api.get(`/students/${studentId}/attainment`, { params });
    return response.data;
  },

  getStudentRecommendations: async (studentId: number): Promise<any> => {
    const response = await api.get(`/students/${studentId}/recommendations`);
    return response.data;
  },

  getAtRiskStudents: async (programId?: number, threshold?: number): Promise<Student[]> => {
    const params = { program_id: programId, threshold };
    const response = await api.get<Student[]>('/students/at-risk', { params });
    return response.data;
  },
};

// =============================================================================
// Analysis API
// =============================================================================

export const analysisApi = {
  analyzeCLO: async (offeringId: number, options?: {
    calculationMethod?: string;
    threshold?: number;
  }): Promise<AnalysisResult> => {
    const response = await api.post<AnalysisResult>('/analysis/clo', {
      offering_id: offeringId,
      calculation_method: options?.calculationMethod || 'weighted_direct',
      threshold: options?.threshold || 60,
    });
    return response.data;
  },

  analyzePLO: async (programId: number, semesterId?: number): Promise<AnalysisResult> => {
    const response = await api.post<AnalysisResult>('/analysis/plo', {
      program_id: programId,
      semester_id: semesterId,
    });
    return response.data;
  },

  analyzeTrend: async (params: {
    scopeType: string;
    scopeId: number;
    outcomeType: string;
    outcomeId: number;
    periods?: number;
  }): Promise<any> => {
    const response = await api.post('/analysis/trend', {
      scope_type: params.scopeType,
      scope_id: params.scopeId,
      outcome_type: params.outcomeType,
      outcome_id: params.outcomeId,
      periods: params.periods || 6,
    });
    return response.data;
  },

  getStatistics: async (offeringId: number): Promise<any> => {
    const response = await api.get(`/analysis/statistics/${offeringId}`);
    return response.data;
  },

  generateLLMInsights: async (data: {
    analysisType: string;
    data: any;
    context?: any;
  }): Promise<any> => {
    const response = await api.post('/analysis/llm-insights', {
      analysis_type: data.analysisType,
      data: data.data,
      context: data.context,
    });
    return response.data;
  },

  getTasks: async (status?: string): Promise<AnalysisTask[]> => {
    const params = status ? { status } : {};
    const response = await api.get<AnalysisTask[]>('/analysis/tasks', { params });
    return response.data;
  },
};

// Export default api client for custom requests
export default api;
