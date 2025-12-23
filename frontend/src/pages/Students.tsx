/**
 * Students Page Component.
 *
 * Displays student information with attainment metrics and
 * personalized recommendations. Supports filtering and search.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  UserGroupIcon,
  MagnifyingGlassIcon,
  FunnelIcon,
  ChartBarIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
} from '@heroicons/react/24/outline';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';

// =============================================================================
// Types
// =============================================================================

interface Student {
  id: number;
  studentId: string;
  firstName: string;
  lastName: string;
  email: string;
  program: string;
  semester: number;
  gpa: number;
  overallAttainment: number;
  trend: 'up' | 'down' | 'stable';
  atRisk: boolean;
  ploAttainments: { plo: string; attainment: number }[];
}

// =============================================================================
// Mock Data
// =============================================================================

const mockStudents: Student[] = [
  {
    id: 1,
    studentId: '2024001',
    firstName: 'John',
    lastName: 'Smith',
    email: 'john.smith@university.edu',
    program: 'BSCS',
    semester: 3,
    gpa: 3.65,
    overallAttainment: 82,
    trend: 'up',
    atRisk: false,
    ploAttainments: [
      { plo: 'PLO1', attainment: 85 },
      { plo: 'PLO2', attainment: 78 },
      { plo: 'PLO3', attainment: 82 },
      { plo: 'PLO4', attainment: 88 },
      { plo: 'PLO5', attainment: 75 },
    ],
  },
  {
    id: 2,
    studentId: '2024002',
    firstName: 'Emily',
    lastName: 'Johnson',
    email: 'emily.johnson@university.edu',
    program: 'BSCS',
    semester: 3,
    gpa: 3.82,
    overallAttainment: 88,
    trend: 'up',
    atRisk: false,
    ploAttainments: [
      { plo: 'PLO1', attainment: 90 },
      { plo: 'PLO2', attainment: 85 },
      { plo: 'PLO3', attainment: 88 },
      { plo: 'PLO4', attainment: 92 },
      { plo: 'PLO5', attainment: 85 },
    ],
  },
  {
    id: 3,
    studentId: '2024003',
    firstName: 'Michael',
    lastName: 'Williams',
    email: 'michael.williams@university.edu',
    program: 'BSCS',
    semester: 3,
    gpa: 2.45,
    overallAttainment: 58,
    trend: 'down',
    atRisk: true,
    ploAttainments: [
      { plo: 'PLO1', attainment: 62 },
      { plo: 'PLO2', attainment: 55 },
      { plo: 'PLO3', attainment: 58 },
      { plo: 'PLO4', attainment: 60 },
      { plo: 'PLO5', attainment: 55 },
    ],
  },
  {
    id: 4,
    studentId: '2024004',
    firstName: 'Sarah',
    lastName: 'Brown',
    email: 'sarah.brown@university.edu',
    program: 'BSEE',
    semester: 5,
    gpa: 3.25,
    overallAttainment: 72,
    trend: 'stable',
    atRisk: false,
    ploAttainments: [
      { plo: 'PLO1', attainment: 75 },
      { plo: 'PLO2', attainment: 70 },
      { plo: 'PLO3', attainment: 72 },
      { plo: 'PLO4', attainment: 74 },
      { plo: 'PLO5', attainment: 69 },
    ],
  },
  {
    id: 5,
    studentId: '2024005',
    firstName: 'David',
    lastName: 'Garcia',
    email: 'david.garcia@university.edu',
    program: 'BSME',
    semester: 4,
    gpa: 2.68,
    overallAttainment: 64,
    trend: 'down',
    atRisk: true,
    ploAttainments: [
      { plo: 'PLO1', attainment: 68 },
      { plo: 'PLO2', attainment: 62 },
      { plo: 'PLO3', attainment: 60 },
      { plo: 'PLO4', attainment: 66 },
      { plo: 'PLO5', attainment: 64 },
    ],
  },
];

const programs = ['All Programs', 'BSCS', 'BSEE', 'BSME'];
const statusFilters = ['All Students', 'At Risk', 'On Track'];

// =============================================================================
// Helper Functions
// =============================================================================

/**
 * Get attainment badge styling.
 */
const getAttainmentStyle = (attainment: number): string => {
  if (attainment >= 80) return 'bg-green-100 text-green-800';
  if (attainment >= 70) return 'bg-yellow-100 text-yellow-800';
  if (attainment >= 60) return 'bg-orange-100 text-orange-800';
  return 'bg-red-100 text-red-800';
};

/**
 * Get trend icon component.
 */
const TrendIcon: React.FC<{ trend: string }> = ({ trend }) => {
  if (trend === 'up') {
    return <ArrowTrendingUpIcon className="w-4 h-4 text-green-500" />;
  }
  if (trend === 'down') {
    return <ArrowTrendingDownIcon className="w-4 h-4 text-red-500" />;
  }
  return <span className="w-4 h-4 text-gray-400">-</span>;
};

// =============================================================================
// Component
// =============================================================================

const Students: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedProgram, setSelectedProgram] = useState('All Programs');
  const [selectedStatus, setSelectedStatus] = useState('All Students');
  const [selectedStudent, setSelectedStudent] = useState<Student | null>(null);

  // Filter students
  const filteredStudents = mockStudents.filter((student) => {
    const matchesSearch =
      student.firstName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      student.lastName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      student.studentId.includes(searchTerm);

    const matchesProgram =
      selectedProgram === 'All Programs' || student.program === selectedProgram;

    const matchesStatus =
      selectedStatus === 'All Students' ||
      (selectedStatus === 'At Risk' && student.atRisk) ||
      (selectedStatus === 'On Track' && !student.atRisk);

    return matchesSearch && matchesProgram && matchesStatus;
  });

  // At-risk students count
  const atRiskCount = mockStudents.filter((s) => s.atRisk).length;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Students</h1>
          <p className="mt-1 text-sm text-gray-500">
            View student attainment and recommendations
          </p>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="card-body flex items-center">
            <div className="p-3 bg-primary-100 rounded-lg mr-4">
              <UserGroupIcon className="w-6 h-6 text-primary-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{mockStudents.length}</p>
              <p className="text-sm text-gray-500">Total Students</p>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-body flex items-center">
            <div className="p-3 bg-green-100 rounded-lg mr-4">
              <CheckCircleIcon className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">
                {mockStudents.filter((s) => !s.atRisk).length}
              </p>
              <p className="text-sm text-gray-500">On Track</p>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-body flex items-center">
            <div className="p-3 bg-red-100 rounded-lg mr-4">
              <ExclamationTriangleIcon className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">{atRiskCount}</p>
              <p className="text-sm text-gray-500">At Risk</p>
            </div>
          </div>
        </div>
        <div className="card">
          <div className="card-body flex items-center">
            <div className="p-3 bg-yellow-100 rounded-lg mr-4">
              <ChartBarIcon className="w-6 h-6 text-yellow-600" />
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-900">
                {Math.round(
                  mockStudents.reduce((sum, s) => sum + s.overallAttainment, 0) /
                    mockStudents.length
                )}
                %
              </p>
              <p className="text-sm text-gray-500">Avg Attainment</p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Student List */}
        <div className="lg:col-span-2">
          <div className="card">
            {/* Search and Filters */}
            <div className="card-body border-b border-gray-200">
              <div className="flex flex-col md:flex-row gap-4">
                <div className="flex-1 relative">
                  <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Search by name or ID..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="input pl-10 w-full"
                  />
                </div>
                <div className="flex items-center gap-2">
                  <FunnelIcon className="w-5 h-5 text-gray-400" />
                  <select
                    value={selectedProgram}
                    onChange={(e) => setSelectedProgram(e.target.value)}
                    className="input"
                  >
                    {programs.map((program) => (
                      <option key={program} value={program}>
                        {program}
                      </option>
                    ))}
                  </select>
                  <select
                    value={selectedStatus}
                    onChange={(e) => setSelectedStatus(e.target.value)}
                    className="input"
                  >
                    {statusFilters.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </div>
              </div>
            </div>

            {/* Student Table */}
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Student
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Program
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      GPA
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Attainment
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Trend
                    </th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {filteredStudents.map((student) => (
                    <tr
                      key={student.id}
                      onClick={() => setSelectedStudent(student)}
                      className={`hover:bg-gray-50 cursor-pointer ${
                        selectedStudent?.id === student.id ? 'bg-primary-50' : ''
                      }`}
                    >
                      <td className="px-6 py-4">
                        <div>
                          <div className="text-sm font-medium text-gray-900">
                            {student.firstName} {student.lastName}
                          </div>
                          <div className="text-sm text-gray-500">{student.studentId}</div>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        <span className="badge-info">{student.program}</span>
                      </td>
                      <td className="px-6 py-4 text-center text-sm font-medium text-gray-900">
                        {student.gpa.toFixed(2)}
                      </td>
                      <td className="px-6 py-4 text-center">
                        <span
                          className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getAttainmentStyle(
                            student.overallAttainment
                          )}`}
                        >
                          {student.overallAttainment}%
                        </span>
                      </td>
                      <td className="px-6 py-4 text-center">
                        <div className="flex justify-center">
                          <TrendIcon trend={student.trend} />
                        </div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        {student.atRisk ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                            <ExclamationTriangleIcon className="w-3 h-3 mr-1" />
                            At Risk
                          </span>
                        ) : (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                            <CheckCircleIcon className="w-3 h-3 mr-1" />
                            On Track
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {filteredStudents.length === 0 && (
              <div className="text-center py-12">
                <UserGroupIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">
                  No students found
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  Try adjusting your search or filter criteria.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Student Detail Panel */}
        <div className="lg:col-span-1">
          {selectedStudent ? (
            <div className="card">
              <div className="card-header">
                <h3 className="text-lg font-medium text-gray-900">Student Profile</h3>
              </div>
              <div className="card-body space-y-4">
                {/* Student Info */}
                <div className="text-center pb-4 border-b">
                  <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-3">
                    <span className="text-xl font-bold text-primary-600">
                      {selectedStudent.firstName[0]}
                      {selectedStudent.lastName[0]}
                    </span>
                  </div>
                  <h4 className="text-lg font-medium text-gray-900">
                    {selectedStudent.firstName} {selectedStudent.lastName}
                  </h4>
                  <p className="text-sm text-gray-500">{selectedStudent.studentId}</p>
                  <p className="text-xs text-gray-400 mt-1">
                    {selectedStudent.program} - Semester {selectedStudent.semester}
                  </p>
                </div>

                {/* Key Metrics */}
                <div className="grid grid-cols-2 gap-4">
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-2xl font-bold text-gray-900">
                      {selectedStudent.gpa.toFixed(2)}
                    </p>
                    <p className="text-xs text-gray-500">GPA</p>
                  </div>
                  <div className="text-center p-3 bg-gray-50 rounded-lg">
                    <p className="text-2xl font-bold text-primary-600">
                      {selectedStudent.overallAttainment}%
                    </p>
                    <p className="text-xs text-gray-500">Attainment</p>
                  </div>
                </div>

                {/* PLO Radar Chart */}
                <div>
                  <h5 className="text-sm font-medium text-gray-700 mb-2">
                    PLO Attainment Profile
                  </h5>
                  <div className="h-48">
                    <ResponsiveContainer width="100%" height="100%">
                      <RadarChart data={selectedStudent.ploAttainments}>
                        <PolarGrid />
                        <PolarAngleAxis dataKey="plo" tick={{ fontSize: 12 }} />
                        <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                        <Tooltip />
                        <Radar
                          name="Attainment"
                          dataKey="attainment"
                          stroke="#3B82F6"
                          fill="#3B82F6"
                          fillOpacity={0.4}
                        />
                      </RadarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Recommendations (for at-risk students) */}
                {selectedStudent.atRisk && (
                  <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                    <h5 className="text-sm font-medium text-red-800 flex items-center">
                      <ExclamationTriangleIcon className="w-4 h-4 mr-2" />
                      Recommendations
                    </h5>
                    <ul className="mt-2 text-xs text-red-700 space-y-1">
                      <li>• Schedule academic counseling session</li>
                      <li>• Focus on PLO2 and PLO5 improvement</li>
                      <li>• Consider peer tutoring program</li>
                    </ul>
                  </div>
                )}

                {/* Action Buttons */}
                <div className="flex gap-2 pt-2">
                  <button className="btn-secondary flex-1 text-sm">
                    View Details
                  </button>
                  <button className="btn-primary flex-1 text-sm">
                    Get Insights
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="card">
              <div className="card-body text-center py-12">
                <UserGroupIcon className="mx-auto h-12 w-12 text-gray-400" />
                <h3 className="mt-2 text-sm font-medium text-gray-900">
                  Select a student
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  Click on a student to view their profile and attainment data.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Students;
