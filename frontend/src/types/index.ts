/**
 * TypeScript Type Definitions for OBE Analysis Frontend.
 *
 * This file contains all shared type definitions used across the application.
 * Types are organized by domain:
 * - Authentication
 * - Academic (Programs, Courses)
 * - Outcomes (CLO, PLO, GA)
 * - Assessments and Scores
 * - Analysis Results
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

// =============================================================================
// Authentication Types
// =============================================================================

/** User roles in the system */
export type UserRole = 'admin' | 'coordinator' | 'instructor' | 'student' | 'viewer';

/** User object */
export interface User {
  id: number;
  email: string;
  username: string;
  fullName: string;
  role: UserRole;
  isActive: boolean;
  isVerified: boolean;
  avatarUrl?: string;
  departmentId?: number;
  createdAt: string;
  lastLogin?: string;
}

/** Login credentials */
export interface LoginCredentials {
  email: string;
  password: string;
}

/** Authentication tokens */
export interface AuthTokens {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresIn: number;
}

// =============================================================================
// Academic Types
// =============================================================================

/** Department */
export interface Department {
  id: number;
  code: string;
  name: string;
  description?: string;
  headId?: number;
  isActive: boolean;
  createdAt: string;
}

/** Program (Degree) */
export interface Program {
  id: number;
  code: string;
  name: string;
  departmentId: number;
  degreeLevel: 'associate' | 'bachelor' | 'master' | 'doctorate' | 'certificate';
  totalCredits: number;
  durationYears: number;
  description?: string;
  mission?: string;
  vision?: string;
  accreditationBody?: string;
  isActive: boolean;
}

/** Course */
export interface Course {
  id: number;
  code: string;
  name: string;
  programId: number;
  credits: number;
  lectureHours: number;
  labHours: number;
  courseType: 'theory' | 'lab' | 'project' | 'seminar' | 'internship' | 'thesis' | 'combined';
  semesterNumber: number;
  description?: string;
  objectives?: string;
  syllabus?: string;
  isCore: boolean;
  isActive: boolean;
}

/** Semester */
export interface Semester {
  id: number;
  name: string;
  semesterType: 'fall' | 'spring' | 'summer' | 'winter';
  year: number;
  startDate: string;
  endDate: string;
  isCurrent: boolean;
  isActive: boolean;
}

/** Course Offering */
export interface CourseOffering {
  id: number;
  courseId: number;
  semesterId: number;
  instructorId?: number;
  section: string;
  maxEnrollment: number;
  currentEnrollment: number;
  schedule?: string;
  location?: string;
  isActive: boolean;
  // Populated relations
  course?: Course;
  semester?: Semester;
  instructor?: User;
}

// =============================================================================
// Learning Outcome Types
// =============================================================================

/** Bloom's Taxonomy levels */
export type BloomLevel = 'remember' | 'understand' | 'apply' | 'analyze' | 'evaluate' | 'create';

/** Outcome domain */
export type OutcomeDomain = 'cognitive' | 'affective' | 'psychomotor';

/** Graduate Attribute */
export interface GraduateAttribute {
  id: number;
  code: string;
  name: string;
  description: string;
  domain: OutcomeDomain;
  orderIndex: number;
  accreditationCriterion?: string;
  isActive: boolean;
}

/** Program Learning Outcome */
export interface ProgramLearningOutcome {
  id: number;
  code: string;
  programId: number;
  name: string;
  description: string;
  bloomLevel: BloomLevel;
  domain: OutcomeDomain;
  orderIndex: number;
  targetAttainment: number;
  isActive: boolean;
}

/** Course Learning Outcome */
export interface CourseLearningOutcome {
  id: number;
  code: string;
  courseId: number;
  name: string;
  description: string;
  bloomLevel: BloomLevel;
  domain: OutcomeDomain;
  orderIndex: number;
  targetAttainment: number;
  assessmentWeight: number;
  keywords?: string;
  isActive: boolean;
}

/** Outcome mapping (CLO-PLO or PLO-GA) */
export interface OutcomeMapping {
  id: number;
  sourceId: number;
  targetId: number;
  weight: number;
  correlationLevel: 'low' | 'medium' | 'high';
  justification?: string;
}

// =============================================================================
// Assessment Types
// =============================================================================

/** Assessment category */
export type AssessmentCategory = 'formative' | 'summative' | 'diagnostic' | 'authentic';

/** Assessment method */
export type AssessmentMethod =
  | 'final_exam'
  | 'midterm'
  | 'quiz'
  | 'assignment'
  | 'project'
  | 'lab_report'
  | 'presentation'
  | 'participation'
  | 'peer_review'
  | 'portfolio'
  | 'case_study'
  | 'internship'
  | 'enterprise_evaluation'
  | 'other';

/** Assessment Type */
export interface AssessmentType {
  id: number;
  code: string;
  name: string;
  category: AssessmentCategory;
  method: AssessmentMethod;
  defaultWeight: number;
  description?: string;
  isActive: boolean;
}

/** Assessment */
export interface Assessment {
  id: number;
  name: string;
  offeringId: number;
  typeId: number;
  maxScore: number;
  passingScore: number;
  weight: number;
  dueDate?: string;
  administeredDate?: string;
  description?: string;
  instructions?: string;
  rubric?: string;
  isPublished: boolean;
  isGraded: boolean;
  isActive: boolean;
  // Populated
  assessmentType?: AssessmentType;
}

/** Student Score */
export interface StudentScore {
  id: number;
  enrollmentId: number;
  assessmentId: number;
  componentId?: number;
  score: number;
  percentage: number;
  feedback?: string;
  llmAnalysis?: string;
  isLate: boolean;
  isExcused: boolean;
  submittedAt?: string;
  gradedAt?: string;
}

// =============================================================================
// Student Types
// =============================================================================

/** Student */
export interface Student {
  id: number;
  studentId: string;
  userId?: number;
  firstName: string;
  lastName: string;
  email: string;
  programId?: number;
  admissionYear?: number;
  expectedGraduation?: number;
  currentSemester: number;
  status: 'active' | 'graduated' | 'withdrawn' | 'suspended';
  gpa?: number;
}

/** Enrollment */
export interface Enrollment {
  id: number;
  studentId: number;
  offeringId: number;
  status: 'enrolled' | 'completed' | 'dropped' | 'withdrawn';
  enrollmentDate: string;
  finalGrade?: number;
  finalGradeLetter?: string;
  gradePoints?: number;
  // Populated
  student?: Student;
  offering?: CourseOffering;
}

// =============================================================================
// Analysis Types
// =============================================================================

/** Analysis task status */
export type TaskStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

/** Analysis type */
export type AnalysisType =
  | 'clo_attainment'
  | 'plo_attainment'
  | 'ga_attainment'
  | 'cohort_analysis'
  | 'trend_analysis'
  | 'gap_analysis'
  | 'llm_insights'
  | 'full_report';

/** Attainment level */
export type AttainmentLevel = 'excellent' | 'good' | 'satisfactory' | 'needs_improvement';

/** Analysis Task */
export interface AnalysisTask {
  id: number;
  name: string;
  description?: string;
  analysisType: AnalysisType;
  status: TaskStatus;
  progress: number;
  celeryTaskId?: string;
  userId: number;
  parameters?: Record<string, unknown>;
  resultId?: number;
  errorMessage?: string;
  startedAt?: string;
  completedAt?: string;
  createdAt: string;
}

/** Attainment Result */
export interface AttainmentResult {
  outcomeId: number;
  outcomeCode: string;
  outcomeType: 'CLO' | 'PLO' | 'GA';
  attainmentValue: number;
  targetValue: number;
  level: AttainmentLevel;
  studentCount: number;
  passingCount: number;
  isTargetMet: boolean;
  gap: number;
  statistics: {
    count: number;
    mean: number;
    std: number;
    min: number;
    max: number;
    median: number;
  };
}

/** Analysis Result */
export interface AnalysisResult {
  id: number;
  analysisType: AnalysisType;
  summary: string;
  overallAttainment: number;
  attainmentLevel: AttainmentLevel;
  studentCount: number;
  results: AttainmentResult[];
  insights?: string;
  recommendations?: string;
  createdAt: string;
}

/** Trend Data Point */
export interface TrendDataPoint {
  period: string;
  attainment: number;
}

/** Trend Analysis */
export interface TrendAnalysis {
  direction: 'improving' | 'declining' | 'stable' | 'insufficient_data';
  slope: number;
  rSquared: number;
  forecastNext: number;
  data: TrendDataPoint[];
}

// =============================================================================
// API Response Types
// =============================================================================

/** Paginated response */
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

/** API Error */
export interface ApiError {
  detail: string;
  errors?: Array<{
    field: string;
    message: string;
    type: string;
  }>;
}

// =============================================================================
// UI Types
// =============================================================================

/** Navigation item */
export interface NavItem {
  name: string;
  path: string;
  icon: React.ComponentType<{ className?: string }>;
  badge?: number;
  children?: NavItem[];
}

/** Table column definition */
export interface TableColumn<T> {
  key: keyof T | string;
  header: string;
  sortable?: boolean;
  width?: string;
  render?: (item: T) => React.ReactNode;
}

/** Chart data point */
export interface ChartDataPoint {
  name: string;
  value: number;
  [key: string]: string | number;
}

/** Filter option */
export interface FilterOption {
  value: string | number;
  label: string;
}
