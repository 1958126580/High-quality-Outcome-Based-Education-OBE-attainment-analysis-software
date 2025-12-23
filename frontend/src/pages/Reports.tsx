/**
 * Reports Page Component.
 *
 * Provides comprehensive OBE reporting capabilities including
 * attainment reports, trend analysis, and exportable documents.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  DocumentTextIcon,
  ArrowDownTrayIcon,
  CalendarIcon,
  ChartBarIcon,
  AcademicCapIcon,
  UserGroupIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationCircleIcon,
} from '@heroicons/react/24/outline';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  AreaChart,
  Area,
} from 'recharts';

// =============================================================================
// Types
// =============================================================================

interface ReportTemplate {
  id: string;
  name: string;
  description: string;
  icon: React.ElementType;
  category: string;
}

interface GeneratedReport {
  id: number;
  name: string;
  type: string;
  generatedAt: string;
  generatedBy: string;
  status: 'completed' | 'processing' | 'failed';
  fileSize: string;
}

// =============================================================================
// Mock Data
// =============================================================================

const reportTemplates: ReportTemplate[] = [
  {
    id: 'program-attainment',
    name: 'Program Attainment Report',
    description: 'Comprehensive PLO attainment analysis for a program',
    icon: AcademicCapIcon,
    category: 'Program',
  },
  {
    id: 'course-attainment',
    name: 'Course Attainment Report',
    description: 'Detailed CLO attainment metrics for a course',
    icon: ChartBarIcon,
    category: 'Course',
  },
  {
    id: 'student-progress',
    name: 'Student Progress Report',
    description: 'Individual student outcome attainment tracking',
    icon: UserGroupIcon,
    category: 'Student',
  },
  {
    id: 'trend-analysis',
    name: 'Trend Analysis Report',
    description: 'Historical attainment trends over multiple semesters',
    icon: CalendarIcon,
    category: 'Analytics',
  },
  {
    id: 'accreditation',
    name: 'Accreditation Report',
    description: 'ABET/Washington Accord compliant documentation',
    icon: DocumentTextIcon,
    category: 'Compliance',
  },
  {
    id: 'improvement-plan',
    name: 'Improvement Plan Report',
    description: 'Data-driven recommendations for curriculum enhancement',
    icon: ClockIcon,
    category: 'Planning',
  },
];

const recentReports: GeneratedReport[] = [
  {
    id: 1,
    name: 'BSCS Program Attainment Report - Fall 2024',
    type: 'Program Attainment',
    generatedAt: '2024-12-20 14:30',
    generatedBy: 'Dr. Smith',
    status: 'completed',
    fileSize: '2.4 MB',
  },
  {
    id: 2,
    name: 'CS101 Course Analysis - Fall 2024',
    type: 'Course Attainment',
    generatedAt: '2024-12-19 10:15',
    generatedBy: 'Dr. Johnson',
    status: 'completed',
    fileSize: '1.8 MB',
  },
  {
    id: 3,
    name: 'Semester Trend Analysis 2022-2024',
    type: 'Trend Analysis',
    generatedAt: '2024-12-18 16:45',
    generatedBy: 'Admin',
    status: 'completed',
    fileSize: '3.1 MB',
  },
  {
    id: 4,
    name: 'ABET Self-Study Report Draft',
    type: 'Accreditation',
    generatedAt: '2024-12-18 09:00',
    generatedBy: 'Coordinator',
    status: 'processing',
    fileSize: '-',
  },
];

const trendData = [
  { semester: 'Fall 2022', plo1: 68, plo2: 65, plo3: 62, plo4: 70 },
  { semester: 'Spring 2023', plo1: 70, plo2: 67, plo3: 65, plo4: 72 },
  { semester: 'Fall 2023', plo1: 73, plo2: 70, plo3: 68, plo4: 75 },
  { semester: 'Spring 2024', plo1: 75, plo2: 72, plo3: 70, plo4: 78 },
  { semester: 'Fall 2024', plo1: 78, plo2: 74, plo3: 72, plo4: 81 },
];

// =============================================================================
// Component
// =============================================================================

const Reports: React.FC = () => {
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [selectedProgram, setSelectedProgram] = useState('BSCS');
  const [selectedSemester, setSelectedSemester] = useState('Fall 2024');

  const handleGenerateReport = () => {
    if (selectedTemplate) {
      alert(`Generating ${selectedTemplate} report for ${selectedProgram} - ${selectedSemester}`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
          <p className="mt-1 text-sm text-gray-500">
            Generate and download OBE analysis reports
          </p>
        </div>
      </div>

      {/* Report Generation Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Report Templates */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">Report Templates</h3>
            </div>
            <div className="card-body">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {reportTemplates.map((template) => {
                  const Icon = template.icon;
                  return (
                    <button
                      key={template.id}
                      onClick={() => setSelectedTemplate(template.id)}
                      className={`p-4 rounded-lg border-2 text-left transition-all ${
                        selectedTemplate === template.id
                          ? 'border-primary-500 bg-primary-50'
                          : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                      }`}
                    >
                      <div className="flex items-start">
                        <div
                          className={`p-2 rounded-lg ${
                            selectedTemplate === template.id
                              ? 'bg-primary-100'
                              : 'bg-gray-100'
                          }`}
                        >
                          <Icon
                            className={`w-5 h-5 ${
                              selectedTemplate === template.id
                                ? 'text-primary-600'
                                : 'text-gray-600'
                            }`}
                          />
                        </div>
                        <div className="ml-3 flex-1">
                          <div className="flex items-center justify-between">
                            <h4 className="text-sm font-medium text-gray-900">
                              {template.name}
                            </h4>
                            <span className="text-xs text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                              {template.category}
                            </span>
                          </div>
                          <p className="mt-1 text-xs text-gray-500">
                            {template.description}
                          </p>
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* Report Configuration */}
        <div className="lg:col-span-1">
          <div className="card">
            <div className="card-header">
              <h3 className="text-lg font-medium text-gray-900">Configure Report</h3>
            </div>
            <div className="card-body space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Program
                </label>
                <select
                  value={selectedProgram}
                  onChange={(e) => setSelectedProgram(e.target.value)}
                  className="input w-full"
                >
                  <option value="BSCS">BSCS - Computer Science</option>
                  <option value="BSEE">BSEE - Electrical Engineering</option>
                  <option value="BSME">BSME - Mechanical Engineering</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Semester
                </label>
                <select
                  value={selectedSemester}
                  onChange={(e) => setSelectedSemester(e.target.value)}
                  className="input w-full"
                >
                  <option value="Fall 2024">Fall 2024</option>
                  <option value="Spring 2024">Spring 2024</option>
                  <option value="Fall 2023">Fall 2023</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Output Format
                </label>
                <select className="input w-full">
                  <option value="pdf">PDF Document</option>
                  <option value="xlsx">Excel Spreadsheet</option>
                  <option value="docx">Word Document</option>
                </select>
              </div>
              <div className="pt-4">
                <button
                  onClick={handleGenerateReport}
                  disabled={!selectedTemplate}
                  className={`w-full btn-primary ${
                    !selectedTemplate ? 'opacity-50 cursor-not-allowed' : ''
                  }`}
                >
                  <DocumentTextIcon className="w-4 h-4 mr-2" />
                  Generate Report
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Trend Overview */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <h3 className="text-lg font-medium text-gray-900">
            PLO Attainment Trend (2022-2024)
          </h3>
          <button className="btn-secondary text-sm">
            <ArrowDownTrayIcon className="w-4 h-4 mr-1" />
            Export
          </button>
        </div>
        <div className="card-body">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="semester" />
                <YAxis domain={[50, 100]} />
                <Tooltip contentStyle={{ borderRadius: '8px' }} />
                <Legend />
                <Area
                  type="monotone"
                  dataKey="plo1"
                  name="PLO1"
                  stroke="#3B82F6"
                  fill="#3B82F680"
                  strokeWidth={2}
                />
                <Area
                  type="monotone"
                  dataKey="plo2"
                  name="PLO2"
                  stroke="#10B981"
                  fill="#10B98180"
                  strokeWidth={2}
                />
                <Area
                  type="monotone"
                  dataKey="plo3"
                  name="PLO3"
                  stroke="#F59E0B"
                  fill="#F59E0B80"
                  strokeWidth={2}
                />
                <Area
                  type="monotone"
                  dataKey="plo4"
                  name="PLO4"
                  stroke="#8B5CF6"
                  fill="#8B5CF680"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Reports */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-medium text-gray-900">Recent Reports</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Report
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Generated
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  By
                </th>
                <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {recentReports.map((report) => (
                <tr key={report.id} className="hover:bg-gray-50">
                  <td className="px-6 py-4">
                    <div className="flex items-center">
                      <DocumentTextIcon className="w-5 h-5 text-gray-400 mr-3" />
                      <span className="text-sm font-medium text-gray-900">
                        {report.name}
                      </span>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className="badge-info">{report.type}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {report.generatedAt}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {report.generatedBy}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-center">
                    {report.status === 'completed' ? (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        <CheckCircleIcon className="w-3 h-3 mr-1" />
                        Completed
                      </span>
                    ) : report.status === 'processing' ? (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                        <ClockIcon className="w-3 h-3 mr-1 animate-spin" />
                        Processing
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-100 text-red-800">
                        <ExclamationCircleIcon className="w-3 h-3 mr-1" />
                        Failed
                      </span>
                    )}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                    {report.status === 'completed' && (
                      <button className="text-primary-600 hover:text-primary-900">
                        <ArrowDownTrayIcon className="w-5 h-5" />
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Reports;
