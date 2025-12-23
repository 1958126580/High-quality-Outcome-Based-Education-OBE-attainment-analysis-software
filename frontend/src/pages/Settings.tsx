/**
 * Settings Page Component.
 *
 * Provides system configuration options including OBE thresholds,
 * user preferences, and integration settings.
 *
 * @author OBE Analysis Team
 * @version 1.0.0
 */

import React, { useState } from 'react';
import {
  Cog6ToothIcon,
  UserCircleIcon,
  BellIcon,
  ShieldCheckIcon,
  AdjustmentsHorizontalIcon,
  CloudIcon,
  BeakerIcon,
  CheckIcon,
} from '@heroicons/react/24/outline';

// =============================================================================
// Types
// =============================================================================

interface SettingsSection {
  id: string;
  name: string;
  icon: React.ElementType;
}

// =============================================================================
// Constants
// =============================================================================

const settingsSections: SettingsSection[] = [
  { id: 'profile', name: 'Profile', icon: UserCircleIcon },
  { id: 'obe', name: 'OBE Configuration', icon: AdjustmentsHorizontalIcon },
  { id: 'notifications', name: 'Notifications', icon: BellIcon },
  { id: 'security', name: 'Security', icon: ShieldCheckIcon },
  { id: 'integrations', name: 'Integrations', icon: CloudIcon },
  { id: 'advanced', name: 'Advanced', icon: BeakerIcon },
];

// =============================================================================
// Component
// =============================================================================

const Settings: React.FC = () => {
  const [activeSection, setActiveSection] = useState('profile');
  const [saved, setSaved] = useState(false);

  // Profile settings state
  const [profile, setProfile] = useState({
    fullName: 'Dr. John Smith',
    email: 'john.smith@university.edu',
    department: 'Computer Science',
    role: 'Program Coordinator',
  });

  // OBE settings state
  const [obeSettings, setObeSettings] = useState({
    attainmentThreshold: 70,
    excellenceThreshold: 85,
    warningThreshold: 60,
    calculationMethod: 'weighted',
    includeFormative: true,
    bloomWeighting: true,
  });

  // Notification settings state
  const [notifications, setNotifications] = useState({
    emailAlerts: true,
    atRiskAlerts: true,
    reportReady: true,
    weeklyDigest: false,
    monthlyReport: true,
  });

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const renderProfileSettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">Profile Settings</h3>
        <p className="mt-1 text-sm text-gray-500">
          Update your personal information and preferences.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Full Name
          </label>
          <input
            type="text"
            value={profile.fullName}
            onChange={(e) => setProfile({ ...profile, fullName: e.target.value })}
            className="input w-full"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Email Address
          </label>
          <input
            type="email"
            value={profile.email}
            onChange={(e) => setProfile({ ...profile, email: e.target.value })}
            className="input w-full"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Department
          </label>
          <select
            value={profile.department}
            onChange={(e) => setProfile({ ...profile, department: e.target.value })}
            className="input w-full"
          >
            <option>Computer Science</option>
            <option>Electrical Engineering</option>
            <option>Mechanical Engineering</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Role
          </label>
          <input
            type="text"
            value={profile.role}
            disabled
            className="input w-full bg-gray-50"
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Profile Picture
        </label>
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center">
            <span className="text-xl font-bold text-primary-600">JS</span>
          </div>
          <button className="btn-secondary">Change Photo</button>
        </div>
      </div>
    </div>
  );

  const renderOBESettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">OBE Configuration</h3>
        <p className="mt-1 text-sm text-gray-500">
          Configure outcome attainment thresholds and calculation methods.
        </p>
      </div>

      {/* Thresholds */}
      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Attainment Thresholds</h4>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm text-gray-700 mb-1">
              Target Threshold (%)
            </label>
            <input
              type="number"
              value={obeSettings.attainmentThreshold}
              onChange={(e) =>
                setObeSettings({
                  ...obeSettings,
                  attainmentThreshold: parseInt(e.target.value),
                })
              }
              min="0"
              max="100"
              className="input w-full"
            />
            <p className="text-xs text-gray-500 mt-1">
              Minimum attainment for success
            </p>
          </div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">
              Excellence Threshold (%)
            </label>
            <input
              type="number"
              value={obeSettings.excellenceThreshold}
              onChange={(e) =>
                setObeSettings({
                  ...obeSettings,
                  excellenceThreshold: parseInt(e.target.value),
                })
              }
              min="0"
              max="100"
              className="input w-full"
            />
            <p className="text-xs text-gray-500 mt-1">
              Threshold for excellent attainment
            </p>
          </div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">
              Warning Threshold (%)
            </label>
            <input
              type="number"
              value={obeSettings.warningThreshold}
              onChange={(e) =>
                setObeSettings({
                  ...obeSettings,
                  warningThreshold: parseInt(e.target.value),
                })
              }
              min="0"
              max="100"
              className="input w-full"
            />
            <p className="text-xs text-gray-500 mt-1">
              Threshold for at-risk alerts
            </p>
          </div>
        </div>
      </div>

      {/* Calculation Method */}
      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Calculation Method</h4>

        <div>
          <label className="block text-sm text-gray-700 mb-2">
            Attainment Calculation
          </label>
          <div className="space-y-2">
            {[
              { value: 'direct', label: 'Direct Method', desc: 'Average of all scores' },
              {
                value: 'threshold',
                label: 'Threshold Method',
                desc: 'Percentage above threshold',
              },
              {
                value: 'weighted',
                label: 'Weighted Method',
                desc: 'Assessment type weighted average',
              },
            ].map((method) => (
              <label
                key={method.value}
                className={`flex items-start p-3 rounded-lg border cursor-pointer ${
                  obeSettings.calculationMethod === method.value
                    ? 'border-primary-500 bg-primary-50'
                    : 'border-gray-200 hover:bg-gray-50'
                }`}
              >
                <input
                  type="radio"
                  name="calculationMethod"
                  value={method.value}
                  checked={obeSettings.calculationMethod === method.value}
                  onChange={(e) =>
                    setObeSettings({
                      ...obeSettings,
                      calculationMethod: e.target.value,
                    })
                  }
                  className="mt-1"
                />
                <div className="ml-3">
                  <span className="text-sm font-medium text-gray-900">
                    {method.label}
                  </span>
                  <p className="text-xs text-gray-500">{method.desc}</p>
                </div>
              </label>
            ))}
          </div>
        </div>
      </div>

      {/* Additional Options */}
      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Additional Options</h4>

        <div className="space-y-3">
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={obeSettings.includeFormative}
              onChange={(e) =>
                setObeSettings({
                  ...obeSettings,
                  includeFormative: e.target.checked,
                })
              }
              className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="ml-2 text-sm text-gray-700">
              Include formative assessments in calculations
            </span>
          </label>
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={obeSettings.bloomWeighting}
              onChange={(e) =>
                setObeSettings({
                  ...obeSettings,
                  bloomWeighting: e.target.checked,
                })
              }
              className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="ml-2 text-sm text-gray-700">
              Apply Bloom's Taxonomy weighting to outcomes
            </span>
          </label>
        </div>
      </div>
    </div>
  );

  const renderNotificationSettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">Notification Settings</h3>
        <p className="mt-1 text-sm text-gray-500">
          Configure how and when you receive notifications.
        </p>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Email Notifications</h4>

        <div className="space-y-3">
          {[
            {
              key: 'emailAlerts',
              label: 'Email Alerts',
              desc: 'Receive important system alerts via email',
            },
            {
              key: 'atRiskAlerts',
              label: 'At-Risk Student Alerts',
              desc: 'Get notified when students fall below thresholds',
            },
            {
              key: 'reportReady',
              label: 'Report Ready',
              desc: 'Notification when generated reports are available',
            },
            {
              key: 'weeklyDigest',
              label: 'Weekly Digest',
              desc: 'Weekly summary of attainment metrics',
            },
            {
              key: 'monthlyReport',
              label: 'Monthly Report',
              desc: 'Monthly comprehensive analysis report',
            },
          ].map((item) => (
            <label key={item.key} className="flex items-start">
              <input
                type="checkbox"
                checked={notifications[item.key as keyof typeof notifications]}
                onChange={(e) =>
                  setNotifications({
                    ...notifications,
                    [item.key]: e.target.checked,
                  })
                }
                className="mt-1 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
              />
              <div className="ml-3">
                <span className="text-sm font-medium text-gray-900">{item.label}</span>
                <p className="text-xs text-gray-500">{item.desc}</p>
              </div>
            </label>
          ))}
        </div>
      </div>
    </div>
  );

  const renderSecuritySettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">Security Settings</h3>
        <p className="mt-1 text-sm text-gray-500">
          Manage your account security and access.
        </p>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Password</h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-700 mb-1">Current Password</label>
            <input type="password" className="input w-full" placeholder="Enter current password" />
          </div>
          <div></div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">New Password</label>
            <input type="password" className="input w-full" placeholder="Enter new password" />
          </div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">Confirm Password</label>
            <input type="password" className="input w-full" placeholder="Confirm new password" />
          </div>
        </div>
        <button className="btn-secondary">Update Password</button>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Two-Factor Authentication</h4>
        <p className="text-sm text-gray-500">
          Add an extra layer of security to your account.
        </p>
        <button className="btn-primary">Enable 2FA</button>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Active Sessions</h4>
        <div className="space-y-2">
          <div className="flex items-center justify-between p-3 bg-white rounded border">
            <div>
              <p className="text-sm font-medium text-gray-900">Current Session</p>
              <p className="text-xs text-gray-500">Chrome on macOS - Active now</p>
            </div>
            <span className="text-xs text-green-600 font-medium">Current</span>
          </div>
        </div>
      </div>
    </div>
  );

  const renderIntegrationSettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">Integrations</h3>
        <p className="mt-1 text-sm text-gray-500">
          Connect with external services and APIs.
        </p>
      </div>

      <div className="space-y-4">
        {[
          {
            name: 'OpenAI',
            desc: 'GPT-4 for intelligent analysis',
            connected: true,
          },
          {
            name: 'Anthropic',
            desc: 'Claude for recommendations',
            connected: true,
          },
          {
            name: 'LMS Integration',
            desc: 'Connect to your Learning Management System',
            connected: false,
          },
          {
            name: 'Student Information System',
            desc: 'Sync student data automatically',
            connected: false,
          },
        ].map((integration) => (
          <div
            key={integration.name}
            className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
          >
            <div>
              <p className="text-sm font-medium text-gray-900">{integration.name}</p>
              <p className="text-xs text-gray-500">{integration.desc}</p>
            </div>
            {integration.connected ? (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                <CheckIcon className="w-3 h-3 mr-1" />
                Connected
              </span>
            ) : (
              <button className="btn-secondary text-sm">Connect</button>
            )}
          </div>
        ))}
      </div>
    </div>
  );

  const renderAdvancedSettings = () => (
    <div className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-gray-900">Advanced Settings</h3>
        <p className="mt-1 text-sm text-gray-500">
          Advanced configuration options for power users.
        </p>
      </div>

      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <p className="text-sm text-yellow-800">
          These settings affect system-wide behavior. Changes should be made with caution.
        </p>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Data Management</h4>
        <div className="space-y-2">
          <button className="btn-secondary w-full justify-center">Export All Data</button>
          <button className="btn-secondary w-full justify-center">Clear Cache</button>
          <button className="btn-secondary w-full justify-center text-red-600 hover:text-red-700">
            Reset to Defaults
          </button>
        </div>
      </div>

      <div className="bg-gray-50 rounded-lg p-4 space-y-4">
        <h4 className="text-sm font-medium text-gray-900">Debug Mode</h4>
        <label className="flex items-center">
          <input
            type="checkbox"
            className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
          />
          <span className="ml-2 text-sm text-gray-700">Enable debug logging</span>
        </label>
      </div>
    </div>
  );

  const renderContent = () => {
    switch (activeSection) {
      case 'profile':
        return renderProfileSettings();
      case 'obe':
        return renderOBESettings();
      case 'notifications':
        return renderNotificationSettings();
      case 'security':
        return renderSecuritySettings();
      case 'integrations':
        return renderIntegrationSettings();
      case 'advanced':
        return renderAdvancedSettings();
      default:
        return renderProfileSettings();
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your account and system configuration
          </p>
        </div>
        <button
          onClick={handleSave}
          className={`btn-primary ${saved ? 'bg-green-600 hover:bg-green-700' : ''}`}
        >
          {saved ? (
            <>
              <CheckIcon className="w-4 h-4 mr-2" />
              Saved
            </>
          ) : (
            <>
              <Cog6ToothIcon className="w-4 h-4 mr-2" />
              Save Changes
            </>
          )}
        </button>
      </div>

      <div className="flex flex-col md:flex-row gap-6">
        {/* Sidebar Navigation */}
        <div className="w-full md:w-64 flex-shrink-0">
          <nav className="space-y-1">
            {settingsSections.map((section) => {
              const Icon = section.icon;
              return (
                <button
                  key={section.id}
                  onClick={() => setActiveSection(section.id)}
                  className={`w-full flex items-center px-4 py-2 text-sm font-medium rounded-lg transition-colors ${
                    activeSection === section.id
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                  }`}
                >
                  <Icon className="w-5 h-5 mr-3" />
                  {section.name}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Settings Content */}
        <div className="flex-1">
          <div className="card">
            <div className="card-body">{renderContent()}</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;
