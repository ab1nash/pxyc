import React, { useState, useEffect, useCallback } from 'react';
import { useSelector } from 'react-redux';
import { aiApi } from '../services/api';
import { Button } from '@mui/material';
import { Refresh as RefreshIcon } from '@mui/icons-material';
import { useTheme } from '../contexts/ThemeContext';
import './UserManagement.css';
import './AIManagement.css';

const AIManagement = () => {
  const [config, setConfig] = useState(null);
  const [usageSummary, setUsageSummary] = useState(null);
  const [cptStats, setCptStats] = useState(null);
  const [detailedUsage, setDetailedUsage] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');
  const [selectedService, setSelectedService] = useState(null);
  const [usageDays, setUsageDays] = useState(30);

  const currentUser = useSelector((state) => state.auth.user);
  const isAdmin = currentUser?.role === 'admin';
  const { colors } = useTheme();

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      const [configRes, summaryRes, statsRes] = await Promise.all([
        aiApi.getConfig(),
        aiApi.getUsageSummary(usageDays),
        aiApi.getCPTStats(usageDays)
      ]);
      
      setConfig(configRes.data);
      setUsageSummary(summaryRes.data);
      setCptStats(statsRes.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load AI management data');
    } finally {
      setLoading(false);
    }
  }, [usageDays]);

  useEffect(() => {
    if (!isAdmin) {
      setError('Unauthorized: Admin access required');
      setLoading(false);
      return;
    }
    fetchData();
  }, [isAdmin, fetchData]);

  const fetchDetailedUsage = async (serviceName = null) => {
    try {
      const response = await aiApi.getDetailedUsage(serviceName, 7, 100);
      setDetailedUsage(response.data.records || []);
    } catch (err) {
      console.error('Failed to fetch detailed usage:', err);
    }
  };

  const handleToggleFeature = async (featureName) => {
    if (!config) return;

    const currentValue = config[featureName];
    const newValue = !currentValue;
    const featureLabel = featureName.replace('_enabled', '').replace(/_/g, ' ');

    // Optimistically update the UI
    const previousConfig = { ...config };
    setConfig({ ...config, [featureName]: newValue });

    try {
      const updates = { [featureName]: newValue };
      const response = await aiApi.updateConfig(updates);

      // Update state with the returned config from backend
      setConfig(response.data.config);
      alert(`✓ ${featureLabel} ${newValue ? 'enabled' : 'disabled'}`);
    } catch (err) {
      // Revert to previous state on error
      setConfig(previousConfig);
      alert(`✗ Failed to update: ${err.response?.data?.detail || 'Unknown error'}`);
    }
  };

  const formatNumber = (num) => {
    return num?.toLocaleString() || '0';
  };

  const formatDuration = (seconds) => {
    if (!seconds) return '0m';
    const minutes = Math.floor(seconds / 60);
    return `${minutes}m`;
  };

  if (!isAdmin) {
    return (
      <div className="user-management">
        <div className="error-message">
          <p>⚠️ Unauthorized: Admin access required</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="user-management">
        <div className="loading-spinner">Loading AI Management...</div>
      </div>
    );
  }

  return (
    <div className="user-management">
      <div className="user-management-header">
        <h1>🤖 AI Service Management</h1>
        <p className="subtitle">Configure AI features and monitor usage</p>
        <Button
          variant="contained"
          onClick={fetchData}
          disabled={loading}
          startIcon={<RefreshIcon />}
          sx={{
            background: colors.gradient,
            color: 'white',
            fontWeight: 600,
            '&:hover': {
              background: colors.gradient,
              filter: 'brightness(1.1)',
            },
            '&.Mui-disabled': {
              background: colors.gradient,
              color: 'white',
              filter: 'grayscale(1) opacity(0.6)',
            }
          }}
        >
          {loading ? 'Refreshing...' : 'Refresh Data'}
        </Button>
      </div>

      {error && (
        <div className="error-message">
          <p>{error}</p>
        </div>
      )}

      {/* Tabs */}
      <div className="tabs">
        <button
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button
          className={`tab ${activeTab === 'features' ? 'active' : ''}`}
          onClick={() => setActiveTab('features')}
        >
          Feature Toggles
        </button>
        <button
          className={`tab ${activeTab === 'usage' ? 'active' : ''}`}
          onClick={() => {
            setActiveTab('usage');
            if (detailedUsage.length === 0) fetchDetailedUsage();
          }}
        >
          Detailed Usage
        </button>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="tab-content">
          <div className="stats-grid">
            {/* Overall Stats */}
            <div className="stat-card">
              <h3>Total API Calls</h3>
              <div className="stat-value">{formatNumber(usageSummary?.total_api_calls)}</div>
              <div className="stat-label">Last {usageDays} days</div>
            </div>

            <div className="stat-card">
              <h3>Success Rate</h3>
              <div className="stat-value">{usageSummary?.success_rate}%</div>
              <div className="stat-label">{usageSummary?.total_errors || 0} errors</div>
            </div>

            <div className="stat-card">
              <h3>CPT Prediction Accuracy</h3>
              <div className="stat-value">{cptStats?.acceptance_rate || 0}%</div>
              <div className="stat-label">{formatNumber(cptStats?.total_predictions)} predictions</div>
            </div>

            <div className="stat-card">
              <h3>Active Services</h3>
              <div className="stat-value">{usageSummary?.services?.length || 0}</div>
              <div className="stat-label">AI features enabled</div>
            </div>
          </div>

          {/* Service Breakdown */}
          <div className="section">
            <h2>Service Usage Breakdown</h2>
            <div className="time-filter">
              <label>Time period: </label>
              <select value={usageDays} onChange={(e) => setUsageDays(Number(e.target.value))}>
                <option value={7}>Last 7 days</option>
                <option value={30}>Last 30 days</option>
                <option value={90}>Last 90 days</option>
              </select>
            </div>
            
            <table className="data-table">
              <thead>
                <tr>
                  <th>Service</th>
                  <th>Total Calls</th>
                  <th>Success</th>
                  <th>Failed</th>
                  <th>Audio/Text Volume</th>
                  <th>Avg Processing Time</th>
                </tr>
              </thead>
              <tbody>
                {usageSummary && usageSummary.services && usageSummary.services.length > 0 ? (
                  usageSummary.services.map((service, idx) => (
                  <tr key={idx}>
                    <td>
                      <strong>{service.service_name.replace(/_/g, ' ').toUpperCase()}</strong>
                    </td>
                    <td>{formatNumber(service.total_calls)}</td>
                    <td className="success-count">{formatNumber(service.successful_calls)}</td>
                    <td className={service.failed_calls > 0 ? 'error-count' : ''}>
                      {formatNumber(service.failed_calls)}
                    </td>
                    <td>
                      {service.total_audio_minutes > 0 
                        ? `${service.total_audio_minutes.toFixed(1)} min audio`
                        : `${formatNumber(service.total_input_tokens + service.total_output_tokens)} tokens`
                      }
                    </td>
                    <td>{service.avg_processing_time_ms}ms</td>
                  </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '20px' }}>
                      No usage data available for the selected period
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* CPT Prediction Stats */}
          {cptStats && cptStats.total_predictions > 0 && (
            <div className="section">
              <h2>CPT Prediction Insights</h2>
              <div className="stats-grid">
                <div className="stat-card">
                  <h4>Acceptance Rate</h4>
                  <div className="stat-value">{cptStats.acceptance_rate || 0}%</div>
                  <div className="stat-label">
                    {cptStats.accepted_predictions || 0} of {cptStats.total_predictions || 0} accepted
                  </div>
                </div>
                <div className="stat-card">
                  <h4>Common Override Reasons</h4>
                  <ul className="override-list">
                    {cptStats.common_overrides && cptStats.common_overrides.length > 0 ? (
                      cptStats.common_overrides.slice(0, 5).map((override, idx) => (
                        <li key={idx}>
                          {override.reason}: <strong>{override.count}</strong>
                        </li>
                      ))
                    ) : (
                      <li>No overrides recorded</li>
                    )}
                  </ul>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Feature Toggles Tab */}
      {activeTab === 'features' && (
        <div className="tab-content">
          {!config ? (
            <div className="loading-spinner">Loading configuration...</div>
          ) : (
            <div className="section">
              <h2>AI Feature Configuration</h2>
              <p className="info-message">
                Enable or disable AI features for your clinic. Changes take effect immediately.
              </p>

              <div className="feature-toggles">
              <FeatureToggle
                name="Speech-to-Text"
                description="Convert audio dictation to clinical notes using medical terminology model"
                enabled={config.speech_to_text_enabled}
                onToggle={() => handleToggleFeature('speech_to_text_enabled')}
              />
              
              <FeatureToggle
                name="CPT Code Prediction"
                description="AI-powered CPT code suggestions based on session duration and clinical documentation"
                enabled={config.cpt_prediction_enabled}
                onToggle={() => handleToggleFeature('cpt_prediction_enabled')}
              />
              
              <FeatureToggle
                name="Rules Engine"
                description="Geo-aware billing compliance checks and payer-specific guidance"
                enabled={config.rules_engine_enabled}
                onToggle={() => handleToggleFeature('rules_engine_enabled')}
              />
              
              <FeatureToggle
                name="Denial Prediction"
                description="Predict claim denial risk before submission (minimal MVP)"
                enabled={config.denial_prediction_enabled}
                onToggle={() => handleToggleFeature('denial_prediction_enabled')}
              />
              
              <FeatureToggle
                name="Appeals Generation"
                description="AI-assisted appeal letter generation (placeholder for future)"
                enabled={config.appeals_generation_enabled}
                onToggle={() => handleToggleFeature('appeals_generation_enabled')}
              />
              
              <FeatureToggle
                name="Authorization Tracking"
                description="Smart dashboard for pre-authorization and session management"
                enabled={config.authorization_tracking_enabled}
                onToggle={() => handleToggleFeature('authorization_tracking_enabled')}
              />
            </div>

              <div className="config-meta">
                <p>
                  <strong>Last Updated:</strong> {config.updated_at ? new Date(config.updated_at).toLocaleString() : 'Never'}
                </p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Detailed Usage Tab */}
      {activeTab === 'usage' && (
        <div className="tab-content">
          <div className="section">
            <h2>Detailed Usage Log</h2>
            <div className="filter-row">
              <label>Filter by service: </label>
              <select 
                value={selectedService || ''} 
                onChange={(e) => {
                  setSelectedService(e.target.value || null);
                  fetchDetailedUsage(e.target.value || null);
                }}
              >
                <option value="">All Services</option>
                {usageSummary?.services?.map((svc, idx) => (
                  <option key={idx} value={svc.service_name}>{svc.service_name}</option>
                ))}
              </select>
            </div>

            <table className="data-table detailed-usage">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Service</th>
                  <th>User</th>
                  <th>Status</th>
                  <th>Duration</th>
                  <th>Tokens</th>
                </tr>
              </thead>
              <tbody>
                {detailedUsage.map((record, idx) => (
                  <tr key={idx}>
                    <td>{new Date(record.created_at).toLocaleString()}</td>
                    <td>{record.service_name}</td>
                    <td>{record.user_id?.substring(0, 8)}...</td>
                    <td>
                      <span className={`status-badge ${record.success ? 'success' : 'error'}`}>
                        {record.success ? '✓ Success' : '✗ Failed'}
                      </span>
                    </td>
                    <td>{record.processing_time_ms ? `${record.processing_time_ms}ms` : '-'}</td>
                    <td>
                      {record.audio_duration_seconds > 0
                        ? formatDuration(record.audio_duration_seconds)
                        : `${record.input_tokens + record.output_tokens}`
                      }
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            
            {detailedUsage.length === 0 && (
              <p className="no-data">No usage records found for the selected filters.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

// Feature Toggle Component
const FeatureToggle = ({ name, description, enabled, onToggle }) => {
  const isEnabled = Boolean(enabled);

  return (
    <div className="feature-toggle-item">
      <div className="feature-info">
        <h3>{name}</h3>
        <p>{description}</p>
      </div>
      <div className="toggle-switch">
        <label className="switch">
          <input
            type="checkbox"
            checked={isEnabled}
            onChange={onToggle}
          />
          <span className="slider"></span>
        </label>
        <span className={`status-text ${isEnabled ? 'enabled' : 'disabled'}`}>
          {isEnabled ? 'Enabled' : 'Disabled'}
        </span>
      </div>
    </div>
  );
};

export default AIManagement;

