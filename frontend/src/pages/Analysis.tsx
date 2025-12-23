/**
 * Analysis Page Component.
 *
 * Provides comprehensive OBE analysis features:
 * - CLO attainment analysis
 * - PLO attainment analysis
 * - GA attainment analysis
 * - Trend analysis
 * - LLM-powered insights
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  ChartBarIcon,
  SparklesIcon,
  ArrowPathIcon,
  DocumentArrowDownIcon,
  AdjustmentsHorizontalIcon,
} from '@heroicons/react/24/outline';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  Cell,
} from 'recharts';

// Mock analysis data
const mockCLOResults = [
  { code: 'CLO1', name: 'Programming Fundamentals', attainment: 0.78, target: 0.6, level: 'good' },
  { code: 'CLO2', name: 'Algorithm Design', attainment: 0.65, target: 0.6, level: 'satisfactory' },
  { code: 'CLO3', name: 'Data Structures', attainment: 0.82, target: 0.6, level: 'excellent' },
  { code: 'CLO4', name: 'Complexity Analysis', attainment: 0.55, target: 0.6, level: 'needs_improvement' },
  { code: 'CLO5', name: 'Problem Solving', attainment: 0.71, target: 0.6, level: 'good' },
];

const getAttainmentColor = (level: string) => {
  switch (level) {
    case 'excellent':
      return '#22c55e';
    case 'good':
      return '#84cc16';
    case 'satisfactory':
      return '#eab308';
    case 'needs_improvement':
      return '#ef4444';
    default:
      return '#9ca3af';
  }
};

const getBadgeClass = (level: string) => {
  switch (level) {
    case 'excellent':
      return 'badge-excellent';
    case 'good':
      return 'badge-good';
    case 'satisfactory':
      return 'badge-satisfactory';
    case 'needs_improvement':
      return 'badge-needs-improvement';
    default:
      return 'badge-info';
  }
};

const Analysis: React.FC = () => {
  const [selectedOffering, setSelectedOffering] = useState<number>(1);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [showResults, setShowResults] = useState(true);
  const [insights, setInsights] = useState<string | null>(null);

  const handleRunAnalysis = async () => {
    setIsAnalyzing(true);
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 2000));
    setShowResults(true);
    setIsAnalyzing(false);
  };

  const handleGenerateInsights = async () => {
    setInsights('Loading insights...');
    // Simulate LLM call
    await new Promise((resolve) => setTimeout(resolve, 3000));
    setInsights(`
**Analysis Summary:**

The CLO attainment analysis reveals a mixed performance pattern across the course learning outcomes.

**Strengths:**
- CLO3 (Data Structures) shows excellent attainment at 82%, indicating strong student understanding
- CLO1 (Programming Fundamentals) and CLO5 (Problem Solving) are performing well above target

**Areas for Improvement:**
- CLO4 (Complexity Analysis) is below target at 55%, requiring immediate attention
- Consider adding more practical exercises for algorithm complexity topics

**Recommendations:**
1. Implement additional tutoring sessions for complexity analysis concepts
2. Add more visual aids and step-by-step examples in lectures
3. Create practice problem sets focusing on Big-O notation
4. Consider peer learning groups for struggling students

**Overall Assessment:**
4 out of 5 CLOs meet the 60% attainment target. Focus on CLO4 improvement strategies for the next semester.
    `);
  };

  const chartData = mockCLOResults.map((clo) => ({
    name: clo.code,
    attainment: Math.round(clo.attainment * 100),
    target: Math.round(clo.target * 100),
    level: clo.level,
  }));

  const overallAttainment =
    mockCLOResults.reduce((sum, clo) => sum + clo.attainment, 0) / mockCLOResults.length;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">OBE Analysis</h1>
          <p className="mt-1 text-sm text-gray-500">
            Analyze course and program learning outcome attainment
          </p>
        </div>
        <div className="flex space-x-3">
          <button className="btn-secondary">
            <DocumentArrowDownIcon className="w-4 h-4 mr-2" />
            Export Report
          </button>
        </div>
      </div>

      {/* Analysis Configuration */}
      <div className="card">
        <div className="card-header">
          <div className="flex items-center">
            <AdjustmentsHorizontalIcon className="w-5 h-5 mr-2 text-gray-400" />
            <h3 className="text-lg font-medium text-gray-900">Analysis Configuration</h3>
          </div>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="label">Course Offering</label>
              <select
                className="input"
                value={selectedOffering}
                onChange={(e) => setSelectedOffering(Number(e.target.value))}
              >
                <option value={1}>CS101 - Introduction to Programming (Fall 2024)</option>
                <option value={2}>CS201 - Data Structures (Fall 2024)</option>
                <option value={3}>CS301 - Algorithms (Fall 2024)</option>
              </select>
            </div>
            <div>
              <label className="label">Calculation Method</label>
              <select className="input">
                <option value="weighted_direct">Weighted Direct</option>
                <option value="threshold">Threshold Method</option>
                <option value="direct">Direct Average</option>
              </select>
            </div>
            <div>
              <label className="label">Target Threshold (%)</label>
              <input type="number" className="input" defaultValue={60} min={0} max={100} />
            </div>
          </div>
          <div className="mt-4">
            <button
              onClick={handleRunAnalysis}
              disabled={isAnalyzing}
              className="btn-primary"
            >
              {isAnalyzing ? (
                <>
                  <ArrowPathIcon className="w-4 h-4 mr-2 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>
                  <ChartBarIcon className="w-4 h-4 mr-2" />
                  Run Analysis
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Results Section */}
      {showResults && (
        <>
          {/* Summary Card */}
          <div className="card bg-gradient-to-r from-primary-600 to-primary-700">
            <div className="card-body text-white">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                <div>
                  <p className="text-primary-200 text-sm">Overall Attainment</p>
                  <p className="text-3xl font-bold">{(overallAttainment * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-primary-200 text-sm">CLOs Analyzed</p>
                  <p className="text-3xl font-bold">{mockCLOResults.length}</p>
                </div>
                <div>
                  <p className="text-primary-200 text-sm">Meeting Target</p>
                  <p className="text-3xl font-bold">
                    {mockCLOResults.filter((c) => c.attainment >= c.target).length}/
                    {mockCLOResults.length}
                  </p>
                </div>
                <div>
                  <p className="text-primary-200 text-sm">Students Analyzed</p>
                  <p className="text-3xl font-bold">50</p>
                </div>
              </div>
            </div>
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Bar Chart */}
            <div className="card">
              <div className="card-header">
                <h3 className="text-lg font-medium text-gray-900">CLO Attainment Chart</h3>
              </div>
              <div className="card-body">
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" />
                      <YAxis domain={[0, 100]} />
                      <Tooltip
                        formatter={(value: number) => [`${value}%`, 'Attainment']}
                      />
                      <ReferenceLine
                        y={60}
                        stroke="#ef4444"
                        strokeDasharray="5 5"
                        label={{ value: 'Target (60%)', position: 'right' }}
                      />
                      <Bar dataKey="attainment" radius={[4, 4, 0, 0]}>
                        {chartData.map((entry, index) => (
                          <Cell key={index} fill={getAttainmentColor(entry.level)} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            {/* Results Table */}
            <div className="card">
              <div className="card-header">
                <h3 className="text-lg font-medium text-gray-900">Detailed Results</h3>
              </div>
              <div className="card-body p-0">
                <table className="table">
                  <thead>
                    <tr>
                      <th>CLO</th>
                      <th>Attainment</th>
                      <th>Target</th>
                      <th>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {mockCLOResults.map((clo) => (
                      <tr key={clo.code}>
                        <td>
                          <div>
                            <p className="font-medium text-gray-900">{clo.code}</p>
                            <p className="text-xs text-gray-500">{clo.name}</p>
                          </div>
                        </td>
                        <td className="font-medium">
                          {(clo.attainment * 100).toFixed(1)}%
                        </td>
                        <td className="text-gray-500">
                          {(clo.target * 100).toFixed(0)}%
                        </td>
                        <td>
                          <span className={getBadgeClass(clo.level)}>
                            {clo.level.replace('_', ' ')}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* AI Insights Section */}
          <div className="card">
            <div className="card-header flex items-center justify-between">
              <div className="flex items-center">
                <SparklesIcon className="w-5 h-5 mr-2 text-purple-500" />
                <h3 className="text-lg font-medium text-gray-900">AI-Powered Insights</h3>
              </div>
              <button
                onClick={handleGenerateInsights}
                className="btn-secondary text-sm"
              >
                <SparklesIcon className="w-4 h-4 mr-1" />
                Generate Insights
              </button>
            </div>
            <div className="card-body">
              {insights ? (
                <div className="prose prose-sm max-w-none">
                  <pre className="whitespace-pre-wrap bg-gray-50 p-4 rounded-lg text-sm text-gray-700">
                    {insights}
                  </pre>
                </div>
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <SparklesIcon className="w-12 h-12 mx-auto text-gray-300 mb-3" />
                  <p>Click "Generate Insights" to get AI-powered analysis</p>
                </div>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default Analysis;
