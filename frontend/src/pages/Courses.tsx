/**
 * Courses Page Component.
 *
 * Displays and manages course information with CLO attainment metrics.
 * Supports filtering by program and semester.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  BookOpenIcon,
  PlusIcon,
  MagnifyingGlassIcon,
  FunnelIcon,
  ChartBarIcon,
} from '@heroicons/react/24/outline';

// =============================================================================
// Types
// =============================================================================

interface Course {
  id: number;
  code: string;
  name: string;
  credits: number;
  program: string;
  semester: string;
  instructor: string;
  cloCount: number;
  attainment: number;
  enrolledStudents: number;
}

// =============================================================================
// Mock Data
// =============================================================================

const mockCourses: Course[] = [
  {
    id: 1,
    code: 'CS101',
    name: 'Introduction to Programming',
    credits: 3,
    program: 'BSCS',
    semester: 'Fall 2024',
    instructor: 'Dr. Smith',
    cloCount: 5,
    attainment: 78,
    enrolledStudents: 45,
  },
  {
    id: 2,
    code: 'CS201',
    name: 'Data Structures and Algorithms',
    credits: 4,
    program: 'BSCS',
    semester: 'Fall 2024',
    instructor: 'Dr. Johnson',
    cloCount: 6,
    attainment: 72,
    enrolledStudents: 38,
  },
  {
    id: 3,
    code: 'CS301',
    name: 'Database Systems',
    credits: 3,
    program: 'BSCS',
    semester: 'Fall 2024',
    instructor: 'Dr. Williams',
    cloCount: 5,
    attainment: 81,
    enrolledStudents: 42,
  },
  {
    id: 4,
    code: 'EE101',
    name: 'Circuit Analysis',
    credits: 4,
    program: 'BSEE',
    semester: 'Fall 2024',
    instructor: 'Dr. Brown',
    cloCount: 7,
    attainment: 69,
    enrolledStudents: 35,
  },
  {
    id: 5,
    code: 'ME201',
    name: 'Thermodynamics',
    credits: 3,
    program: 'BSME',
    semester: 'Fall 2024',
    instructor: 'Dr. Davis',
    cloCount: 6,
    attainment: 74,
    enrolledStudents: 40,
  },
  {
    id: 6,
    code: 'CS401',
    name: 'Software Engineering',
    credits: 3,
    program: 'BSCS',
    semester: 'Fall 2024',
    instructor: 'Dr. Garcia',
    cloCount: 8,
    attainment: 76,
    enrolledStudents: 32,
  },
];

const programs = ['All Programs', 'BSCS', 'BSEE', 'BSME'];
const semesters = ['All Semesters', 'Fall 2024', 'Spring 2024', 'Fall 2023'];

// =============================================================================
// Helper Functions
// =============================================================================

/**
 * Get attainment level styling based on percentage.
 * @param attainment - Attainment percentage value
 * @returns CSS classes for the attainment badge
 */
const getAttainmentStyle = (attainment: number): string => {
  if (attainment >= 80) return 'bg-green-100 text-green-800';
  if (attainment >= 70) return 'bg-yellow-100 text-yellow-800';
  if (attainment >= 60) return 'bg-orange-100 text-orange-800';
  return 'bg-red-100 text-red-800';
};

// =============================================================================
// Component
// =============================================================================

const Courses: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedProgram, setSelectedProgram] = useState('All Programs');
  const [selectedSemester, setSelectedSemester] = useState('All Semesters');

  // Filter courses based on search and filters
  const filteredCourses = mockCourses.filter((course) => {
    const matchesSearch =
      course.code.toLowerCase().includes(searchTerm.toLowerCase()) ||
      course.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      course.instructor.toLowerCase().includes(searchTerm.toLowerCase());

    const matchesProgram =
      selectedProgram === 'All Programs' || course.program === selectedProgram;

    const matchesSemester =
      selectedSemester === 'All Semesters' || course.semester === selectedSemester;

    return matchesSearch && matchesProgram && matchesSemester;
  });

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Courses</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage courses and view CLO attainment metrics
          </p>
        </div>
        <button className="btn-primary">
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Course
        </button>
      </div>

      {/* Search and Filters */}
      <div className="card">
        <div className="card-body">
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search Input */}
            <div className="flex-1 relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search courses by code, name, or instructor..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="input pl-10 w-full"
              />
            </div>

            {/* Program Filter */}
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
            </div>

            {/* Semester Filter */}
            <div>
              <select
                value={selectedSemester}
                onChange={(e) => setSelectedSemester(e.target.value)}
                className="input"
              >
                {semesters.map((semester) => (
                  <option key={semester} value={semester}>
                    {semester}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Courses Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Course
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Program
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Instructor
                </th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Credits
                </th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  CLOs
                </th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Students
                </th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Attainment
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {filteredCourses.map((course) => (
                <tr key={course.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <div className="p-2 bg-primary-100 rounded-lg mr-3">
                        <BookOpenIcon className="w-5 h-5 text-primary-600" />
                      </div>
                      <div>
                        <div className="text-sm font-medium text-gray-900">
                          {course.code}
                        </div>
                        <div className="text-sm text-gray-500">{course.name}</div>
                      </div>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="badge-info">{course.program}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {course.instructor}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-center text-sm text-gray-900">
                    {course.credits}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-center text-sm text-gray-900">
                    {course.cloCount}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-center text-sm text-gray-900">
                    {course.enrolledStudents}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-center">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getAttainmentStyle(
                        course.attainment
                      )}`}
                    >
                      {course.attainment}%
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    <button className="text-primary-600 hover:text-primary-900 mr-3">
                      <ChartBarIcon className="w-5 h-5" />
                    </button>
                    <button className="text-gray-600 hover:text-gray-900">
                      Edit
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Empty State */}
        {filteredCourses.length === 0 && (
          <div className="text-center py-12">
            <BookOpenIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">No courses found</h3>
            <p className="mt-1 text-sm text-gray-500">
              Try adjusting your search or filter criteria.
            </p>
          </div>
        )}
      </div>

      {/* Pagination */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-500">
          Showing {filteredCourses.length} of {mockCourses.length} courses
        </p>
        <div className="flex gap-2">
          <button className="btn-secondary" disabled>
            Previous
          </button>
          <button className="btn-secondary" disabled>
            Next
          </button>
        </div>
      </div>
    </div>
  );
};

export default Courses;
