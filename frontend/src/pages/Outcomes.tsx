/**
 * Outcomes Page Component.
 *
 * Displays and manages learning outcomes (CLOs, PLOs, GAs) with
 * attainment visualization and mapping relationships.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  AcademicCapIcon,
  ChartBarIcon,
  ArrowPathIcon,
  PlusIcon,
  ChevronDownIcon,
  ChevronRightIcon,
} from '@heroicons/react/24/outline';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell,
} from 'recharts';

// =============================================================================
// Types
// =============================================================================

interface LearningOutcome {
  id: number;
  code: string;
  description: string;
  bloomLevel: string;
  attainment: number;
  target: number;
  status: 'achieved' | 'partial' | 'not_achieved';
}

interface PLO {
  id: number;
  code: string;
  description: string;
  attainment: number;
  target: number;
  clos: LearningOutcome[];
}

// =============================================================================
// Mock Data
// =============================================================================

const mockPLOs: PLO[] = [
  {
    id: 1,
    code: 'PLO1',
    description: 'Apply knowledge of computing fundamentals and mathematics appropriate to the discipline',
    attainment: 76,
    target: 70,
    clos: [
      { id: 1, code: 'CLO1.1', description: 'Understand fundamental programming concepts', bloomLevel: 'Understand', attainment: 82, target: 70, status: 'achieved' },
      { id: 2, code: 'CLO1.2', description: 'Apply mathematical principles to algorithm design', bloomLevel: 'Apply', attainment: 71, target: 70, status: 'achieved' },
      { id: 3, code: 'CLO1.3', description: 'Analyze computational complexity', bloomLevel: 'Analyze', attainment: 68, target: 70, status: 'partial' },
    ],
  },
  {
    id: 2,
    code: 'PLO2',
    description: 'Analyze a complex computing problem and apply principles of computing to identify solutions',
    attainment: 72,
    target: 70,
    clos: [
      { id: 4, code: 'CLO2.1', description: 'Identify and define computing problems', bloomLevel: 'Analyze', attainment: 78, target: 70, status: 'achieved' },
      { id: 5, code: 'CLO2.2', description: 'Design algorithmic solutions', bloomLevel: 'Create', attainment: 69, target: 70, status: 'partial' },
      { id: 6, code: 'CLO2.3', description: 'Evaluate solution alternatives', bloomLevel: 'Evaluate', attainment: 65, target: 70, status: 'not_achieved' },
    ],
  },
  {
    id: 3,
    code: 'PLO3',
    description: 'Design, implement, and evaluate computing-based solutions to meet requirements',
    attainment: 68,
    target: 70,
    clos: [
      { id: 7, code: 'CLO3.1', description: 'Implement software solutions using modern practices', bloomLevel: 'Apply', attainment: 75, target: 70, status: 'achieved' },
      { id: 8, code: 'CLO3.2', description: 'Test and debug software systems', bloomLevel: 'Evaluate', attainment: 62, target: 70, status: 'not_achieved' },
      { id: 9, code: 'CLO3.3', description: 'Design scalable system architectures', bloomLevel: 'Create', attainment: 58, target: 70, status: 'not_achieved' },
    ],
  },
  {
    id: 4,
    code: 'PLO4',
    description: 'Communicate effectively in professional contexts',
    attainment: 81,
    target: 70,
    clos: [
      { id: 10, code: 'CLO4.1', description: 'Write clear technical documentation', bloomLevel: 'Apply', attainment: 83, target: 70, status: 'achieved' },
      { id: 11, code: 'CLO4.2', description: 'Present technical concepts effectively', bloomLevel: 'Apply', attainment: 79, target: 70, status: 'achieved' },
    ],
  },
];

const bloomColors: Record<string, string> = {
  Remember: '#93C5FD',
  Understand: '#86EFAC',
  Apply: '#FDE047',
  Analyze: '#FDBA74',
  Evaluate: '#F9A8D4',
  Create: '#C4B5FD',
};

// =============================================================================
// Helper Functions
// =============================================================================

/**
 * Get status badge styling.
 */
const getStatusStyle = (status: string): string => {
  switch (status) {
    case 'achieved':
      return 'bg-green-100 text-green-800';
    case 'partial':
      return 'bg-yellow-100 text-yellow-800';
    case 'not_achieved':
      return 'bg-red-100 text-red-800';
    default:
      return 'bg-gray-100 text-gray-800';
  }
};

/**
 * Get bar chart color based on attainment vs target.
 */
const getBarColor = (attainment: number, target: number): string => {
  if (attainment >= target) return '#10B981';
  if (attainment >= target * 0.9) return '#F59E0B';
  return '#EF4444';
};

// =============================================================================
// Component
// =============================================================================

const Outcomes: React.FC = () => {
  const [expandedPLOs, setExpandedPLOs] = useState<number[]>([1]);
  const [activeTab, setActiveTab] = useState<'plo' | 'clo' | 'ga'>('plo');

  const togglePLO = (ploId: number) => {
    setExpandedPLOs((prev) =>
      prev.includes(ploId) ? prev.filter((id) => id !== ploId) : [...prev, ploId]
    );
  };

  // Prepare chart data
  const ploChartData = mockPLOs.map((plo) => ({
    name: plo.code,
    attainment: plo.attainment,
    target: plo.target,
  }));

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Learning Outcomes</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage and track CLOs, PLOs, and Graduate Attributes
          </p>
        </div>
        <div className="flex gap-2">
          <button className="btn-secondary">
            <ArrowPathIcon className="w-4 h-4 mr-2" />
            Refresh Data
          </button>
          <button className="btn-primary">
            <PlusIcon className="w-4 h-4 mr-2" />
            Add Outcome
          </button>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {[
            { key: 'plo', label: 'Program Learning Outcomes' },
            { key: 'clo', label: 'Course Learning Outcomes' },
            { key: 'ga', label: 'Graduate Attributes' },
          ].map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as 'plo' | 'clo' | 'ga')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.key
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* PLO Attainment Overview Chart */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-medium text-gray-900">PLO Attainment Overview</h3>
        </div>
        <div className="card-body">
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={ploChartData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" domain={[0, 100]} />
                <YAxis dataKey="name" type="category" width={60} />
                <Tooltip
                  formatter={(value: number) => [`${value}%`, '']}
                  contentStyle={{ borderRadius: '8px' }}
                />
                <Legend />
                <Bar dataKey="attainment" name="Attainment" radius={[0, 4, 4, 0]}>
                  {ploChartData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={getBarColor(entry.attainment, entry.target)}
                    />
                  ))}
                </Bar>
                <Bar dataKey="target" name="Target" fill="#94A3B8" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* PLO Accordion List */}
      <div className="space-y-4">
        {mockPLOs.map((plo) => (
          <div key={plo.id} className="card overflow-hidden">
            {/* PLO Header */}
            <button
              onClick={() => togglePLO(plo.id)}
              className="w-full card-body flex items-center justify-between hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center">
                {expandedPLOs.includes(plo.id) ? (
                  <ChevronDownIcon className="w-5 h-5 text-gray-400 mr-3" />
                ) : (
                  <ChevronRightIcon className="w-5 h-5 text-gray-400 mr-3" />
                )}
                <div className="p-2 bg-primary-100 rounded-lg mr-4">
                  <AcademicCapIcon className="w-5 h-5 text-primary-600" />
                </div>
                <div className="text-left">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-gray-900">{plo.code}</span>
                    <span
                      className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                        plo.attainment >= plo.target
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {plo.attainment >= plo.target ? 'Achieved' : 'Below Target'}
                    </span>
                  </div>
                  <p className="text-sm text-gray-500 mt-1 max-w-2xl">
                    {plo.description}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-6">
                <div className="text-right">
                  <p className="text-2xl font-bold text-gray-900">{plo.attainment}%</p>
                  <p className="text-xs text-gray-500">Target: {plo.target}%</p>
                </div>
                <ChartBarIcon className="w-6 h-6 text-gray-400" />
              </div>
            </button>

            {/* CLO List (Expanded) */}
            {expandedPLOs.includes(plo.id) && (
              <div className="border-t border-gray-200 bg-gray-50">
                <div className="px-6 py-3">
                  <h4 className="text-sm font-medium text-gray-700 mb-3">
                    Mapped Course Learning Outcomes ({plo.clos.length})
                  </h4>
                  <div className="space-y-2">
                    {plo.clos.map((clo) => (
                      <div
                        key={clo.id}
                        className="bg-white rounded-lg p-4 flex items-center justify-between shadow-sm"
                      >
                        <div className="flex items-center flex-1">
                          <span className="font-medium text-gray-900 w-20">{clo.code}</span>
                          <span className="text-sm text-gray-600 flex-1">
                            {clo.description}
                          </span>
                          <span
                            className="px-2 py-1 rounded text-xs font-medium mr-4"
                            style={{
                              backgroundColor: `${bloomColors[clo.bloomLevel]}40`,
                              color: '#374151',
                            }}
                          >
                            {clo.bloomLevel}
                          </span>
                        </div>
                        <div className="flex items-center gap-4">
                          <div className="w-32 bg-gray-200 rounded-full h-2">
                            <div
                              className={`h-2 rounded-full ${
                                clo.attainment >= clo.target
                                  ? 'bg-green-500'
                                  : clo.attainment >= clo.target * 0.9
                                  ? 'bg-yellow-500'
                                  : 'bg-red-500'
                              }`}
                              style={{ width: `${clo.attainment}%` }}
                            />
                          </div>
                          <span className="text-sm font-medium text-gray-900 w-12 text-right">
                            {clo.attainment}%
                          </span>
                          <span
                            className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusStyle(
                              clo.status
                            )}`}
                          >
                            {clo.status.replace('_', ' ')}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Bloom's Taxonomy Legend */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-medium text-gray-900">Bloom's Taxonomy Levels</h3>
        </div>
        <div className="card-body">
          <div className="flex flex-wrap gap-4">
            {Object.entries(bloomColors).map(([level, color]) => (
              <div key={level} className="flex items-center gap-2">
                <div
                  className="w-4 h-4 rounded"
                  style={{ backgroundColor: color }}
                />
                <span className="text-sm text-gray-600">{level}</span>
              </div>
            ))}
          </div>
          <p className="mt-4 text-xs text-gray-500">
            Bloom's Taxonomy classifies learning objectives by cognitive complexity:
            Remember (lowest) → Understand → Apply → Analyze → Evaluate → Create (highest)
          </p>
        </div>
      </div>
    </div>
  );
};

export default Outcomes;
