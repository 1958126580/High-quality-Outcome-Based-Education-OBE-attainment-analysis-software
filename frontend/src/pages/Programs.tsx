/**
 * Programs Page Component.
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React from 'react';
import { AcademicCapIcon, PlusIcon } from '@heroicons/react/24/outline';

const mockPrograms = [
  { id: 1, code: 'BSCS', name: 'Bachelor of Science in Computer Science', department: 'Computer Science', credits: 130, students: 450, attainment: 72 },
  { id: 2, code: 'BSEE', name: 'Bachelor of Science in Electrical Engineering', department: 'Electrical Engineering', credits: 135, students: 380, attainment: 68 },
  { id: 3, code: 'BSME', name: 'Bachelor of Science in Mechanical Engineering', department: 'Mechanical Engineering', credits: 132, students: 320, attainment: 71 },
];

const Programs: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Programs</h1>
          <p className="mt-1 text-sm text-gray-500">Manage academic degree programs</p>
        </div>
        <button className="btn-primary">
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Program
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {mockPrograms.map((program) => (
          <div key={program.id} className="card hover:shadow-md transition-shadow cursor-pointer">
            <div className="card-body">
              <div className="flex items-start justify-between">
                <div className="p-2 bg-primary-100 rounded-lg">
                  <AcademicCapIcon className="w-6 h-6 text-primary-600" />
                </div>
                <span className="badge-info">{program.code}</span>
              </div>
              <h3 className="mt-4 text-lg font-medium text-gray-900">{program.name}</h3>
              <p className="text-sm text-gray-500">{program.department}</p>
              <div className="mt-4 grid grid-cols-3 gap-4 text-center border-t pt-4">
                <div>
                  <p className="text-lg font-semibold text-gray-900">{program.credits}</p>
                  <p className="text-xs text-gray-500">Credits</p>
                </div>
                <div>
                  <p className="text-lg font-semibold text-gray-900">{program.students}</p>
                  <p className="text-xs text-gray-500">Students</p>
                </div>
                <div>
                  <p className="text-lg font-semibold text-primary-600">{program.attainment}%</p>
                  <p className="text-xs text-gray-500">Attainment</p>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Programs;
