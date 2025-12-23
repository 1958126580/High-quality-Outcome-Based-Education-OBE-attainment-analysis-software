/**
 * Dashboard Page Component.
 *
 * The main dashboard displays:
 * - Key metrics and KPIs
 * - Attainment overview charts
 * - Recent activity
 * - Quick actions
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React from 'react';
import {
  ChartBarIcon,
  AcademicCapIcon,
  UsersIcon,
  ClipboardDocumentCheckIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  Legend,
  LineChart,
  Line,
} from 'recharts';

// Mock data for demonstration
const kpiData = [
  {
    name: 'Overall Attainment',
    value: '72.5%',
    change: '+3.2%',
    trend: 'up',
    icon: ChartBarIcon,
    color: 'bg-blue-500',
  },
  {
    name: 'CLOs Meeting Target',
    value: '28/35',
    change: '+2',
    trend: 'up',
    icon: ClipboardDocumentCheckIcon,
    color: 'bg-green-500',
  },
  {
    name: 'Active Programs',
    value: '12',
    change: '0',
    trend: 'stable',
    icon: AcademicCapIcon,
    color: 'bg-purple-500',
  },
  {
    name: 'At-Risk Students',
    value: '23',
    change: '-5',
    trend: 'down',
    icon: UsersIcon,
    color: 'bg-orange-500',
  },
];

const cloAttainmentData = [
  { name: 'CLO1', attainment: 78, target: 60 },
  { name: 'CLO2', attainment: 65, target: 60 },
  { name: 'CLO3', attainment: 82, target: 60 },
  { name: 'CLO4', attainment: 55, target: 60 },
  { name: 'CLO5', attainment: 71, target: 60 },
  { name: 'CLO6', attainment: 68, target: 60 },
];

const ploRadarData = [
  { subject: 'PLO1', attainment: 75, fullMark: 100 },
  { subject: 'PLO2', attainment: 68, fullMark: 100 },
  { subject: 'PLO3', attainment: 82, fullMark: 100 },
  { subject: 'PLO4', attainment: 71, fullMark: 100 },
  { subject: 'PLO5', attainment: 65, fullMark: 100 },
  { subject: 'PLO6', attainment: 78, fullMark: 100 },
];

const trendData = [
  { period: 'Fall 2022', attainment: 65 },
  { period: 'Spring 2023', attainment: 68 },
  { period: 'Fall 2023', attainment: 71 },
  { period: 'Spring 2024', attainment: 72.5 },
];

const recentActivity = [
  {
    id: 1,
    action: 'CLO Analysis Completed',
    description: 'CS101 Introduction to Programming',
    time: '2 hours ago',
    status: 'success',
  },
  {
    id: 2,
    action: 'New Scores Uploaded',
    description: '45 scores added for Final Exam',
    time: '4 hours ago',
    status: 'info',
  },
  {
    id: 3,
    action: 'At-Risk Alert',
    description: '5 students below attainment threshold',
    time: '1 day ago',
    status: 'warning',
  },
  {
    id: 4,
    action: 'PLO Report Generated',
    description: 'BSCS Program Assessment Report',
    time: '2 days ago',
    status: 'success',
  },
];

/**
 * KPI Card Component.
 */
interface KPICardProps {
  name: string;
  value: string;
  change: string;
  trend: 'up' | 'down' | 'stable';
  icon: React.ComponentType<{ className?: string }>;
  color: string;
}

const KPICard: React.FC<KPICardProps> = ({
  name,
  value,
  change,
  trend,
  icon: Icon,
  color,
}) => (
  <div className="card">
    <div className="card-body">
      <div className="flex items-center justify-between">
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
        <div
          className={`flex items-center text-sm font-medium ${
            trend === 'up'
              ? 'text-green-600'
              : trend === 'down'
              ? 'text-red-600'
              : 'text-gray-500'
          }`}
        >
          {trend === 'up' && <ArrowTrendingUpIcon className="w-4 h-4 mr-1" />}
          {trend === 'down' && <ArrowTrendingDownIcon className="w-4 h-4 mr-1" />}
          {change}
        </div>
      </div>
      <div className="mt-4">
        <h3 className="text-2xl font-bold text-gray-900">{value}</h3>
        <p className="text-sm text-gray-500">{name}</p>
      </div>
    </div>
  </div>
);

/**
 * Dashboard Page Component.
 */
const Dashboard: React.FC = () => {
  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Overview of OBE attainment metrics and recent activity
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        {kpiData.map((kpi) => (
          <KPICard key={kpi.name} {...kpi} />
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* CLO Attainment Bar Chart */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">
              CLO Attainment Overview
            </h3>
            <p className="text-sm text-gray-500">
              Current semester performance vs target
            </p>
          </div>
          <div className="card-body">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={cloAttainmentData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Legend />
                  <Bar
                    dataKey="attainment"
                    fill="#3b82f6"
                    name="Attainment %"
                    radius={[4, 4, 0, 0]}
                  />
                  <Bar
                    dataKey="target"
                    fill="#e5e7eb"
                    name="Target"
                    radius={[4, 4, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* PLO Radar Chart */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">
              PLO Achievement Radar
            </h3>
            <p className="text-sm text-gray-500">
              Program learning outcomes distribution
            </p>
          </div>
          <div className="card-body">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={ploRadarData}>
                  <PolarGrid />
                  <PolarAngleAxis dataKey="subject" />
                  <PolarRadiusAxis domain={[0, 100]} />
                  <Radar
                    name="Attainment"
                    dataKey="attainment"
                    stroke="#3b82f6"
                    fill="#3b82f6"
                    fillOpacity={0.5}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      {/* Second Row */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Trend Chart */}
        <div className="card lg:col-span-2">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">
              Attainment Trend
            </h3>
            <p className="text-sm text-gray-500">
              Historical attainment performance
            </p>
          </div>
          <div className="card-body">
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trendData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="period" />
                  <YAxis domain={[50, 100]} />
                  <Tooltip />
                  <Line
                    type="monotone"
                    dataKey="attainment"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    dot={{ fill: '#3b82f6' }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">
              Recent Activity
            </h3>
          </div>
          <div className="card-body p-0">
            <ul className="divide-y divide-gray-100">
              {recentActivity.map((activity) => (
                <li key={activity.id} className="px-6 py-4">
                  <div className="flex items-start space-x-3">
                    <div
                      className={`
                        mt-1 w-2 h-2 rounded-full flex-shrink-0
                        ${
                          activity.status === 'success'
                            ? 'bg-green-500'
                            : activity.status === 'warning'
                            ? 'bg-yellow-500'
                            : 'bg-blue-500'
                        }
                      `}
                    />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-900">
                        {activity.action}
                      </p>
                      <p className="text-sm text-gray-500">
                        {activity.description}
                      </p>
                      <p className="text-xs text-gray-400 mt-1">
                        {activity.time}
                      </p>
                    </div>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Alerts Section */}
      <div className="card border-l-4 border-l-yellow-400">
        <div className="card-body">
          <div className="flex items-start">
            <ExclamationTriangleIcon className="w-6 h-6 text-yellow-500 flex-shrink-0" />
            <div className="ml-3">
              <h3 className="text-sm font-medium text-yellow-800">
                Attention Required
              </h3>
              <p className="mt-1 text-sm text-yellow-700">
                4 Course Learning Outcomes are below the 60% attainment target.
                Consider reviewing the assessment data and implementing improvement
                strategies.
              </p>
              <div className="mt-3">
                <button className="btn-primary text-xs">
                  View Details
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
