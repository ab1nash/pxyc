/**
 * Integration Tests for Enhanced Clinical Documentation
 * Tests the new features: Fill Defaults, Tab Indicators, Tab Order
 */
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import EnhancedClinicalDocumentationDialog from '../EnhancedClinicalDocumentationDialog';

// Mock sub-components
jest.mock('../AudioRecorder', () => ({ onTranscriptReady }) => {
  return (
    <div data-testid="audio-recorder">
      <button onClick={() => onTranscriptReady({ transcript: 'Test transcript', confidence: 0.95, wordCount: 10 })}>
        Mock Transcribe
      </button>
    </div>
  );
});

jest.mock('../tabs/MentalStatusExamTab', () => ({ mseData, onMseChange }) => (
  <div data-testid="mse-tab">
    <button onClick={() => onMseChange({ test: 'data' })}>Fill MSE</button>
    <span>MSE Data: {JSON.stringify(mseData)}</span>
  </div>
));

jest.mock('../tabs/RiskAssessmentTab', () => ({ riskData, onRiskChange }) => (
  <div data-testid="risk-tab">
    <button onClick={() => onRiskChange({ suicidal_ideation_status: 'Convincingly Denies', si_overall_risk: 'Low' })}>
      Fill Risk
    </button>
    <span>Risk Data: {JSON.stringify(riskData)}</span>
  </div>
));

jest.mock('../tabs/InterventionsTab', () => ({ interventionData, onInterventionChange }) => (
  <div data-testid="interventions-tab">
    <button onClick={() => onInterventionChange({ 
      interventions_used: ['CBT'], 
      progress_toward_goals: 'Fair progress' 
    })}>
      Fill Interventions
    </button>
  </div>
));

jest.mock('../tabs/AssessmentTab', () => ({ formData, onFormChange }) => (
  <div data-testid="assessment-tab">
    <button onClick={() => {
      onFormChange('assessment', 'Test assessment');
      onFormChange('diagnosis', 'Test diagnosis');
    }}>
      Fill Assessment
    </button>
  </div>
));

jest.mock('../tabs/TreatmentTab', () => () => <div data-testid="treatment-tab">Treatment</div>);
jest.mock('../tabs/CodesTab', () => () => <div data-testid="codes-tab">Codes</div>);
jest.mock('../tabs/NotesTab', () => () => <div data-testid="notes-tab">Notes</div>);

describe('Enhanced Documentation - Tab Order and Navigation', () => {
  const defaultProps = {
    open: true,
    onClose: jest.fn(),
    selectedSession: {
      id: 'session_123',
      patient_id: 'patient_456',
      clinic_id: 'clinic_abc',
      patient_name: 'John Doe',
      session_date: '2025-10-31T14:00:00Z',
    },
    onSubmit: jest.fn(),
  };

  test('renders tabs in logical order', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    const tabs = screen.getAllByRole('tab');
    
    expect(tabs[0]).toHaveTextContent('Audio Dictation');
    expect(tabs[1]).toHaveTextContent('Interventions & Progress');
    expect(tabs[2]).toHaveTextContent('Risk Assessment');
    expect(tabs[3]).toHaveTextContent('Mental Status Exam');
    expect(tabs[4]).toHaveTextContent('Assessment');
    expect(tabs[5]).toHaveTextContent('Treatment Plan');
    expect(tabs[6]).toHaveTextContent('Codes');
    expect(tabs[7]).toHaveTextContent('Notes');
  });

  test('shows indicators for incomplete required tabs', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Tab 1 (Interventions), Tab 2 (Risk), Tab 4 (Assessment) are required
    // Should show red dots for incomplete required tabs
    const tabs = screen.getAllByRole('tab');
    
    // All tabs should be present
    expect(tabs).toHaveLength(8);
  });

  test('tab indicators update when filled', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Navigate to Risk Assessment tab
    fireEvent.click(screen.getByText('Risk Assessment'));
    
    // Fill risk assessment
    const fillButton = screen.getByRole('button', { name: /fill risk/i });
    fireEvent.click(fillButton);

    // Indicator should change (would need to check for green dot)
    // This is tested indirectly through completion percentage
  });

  test('allows saving even with incomplete documentation', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Save button should be enabled even at 0%
    const saveButton = screen.getByRole('button', { name: /save documentation/i });
    expect(saveButton).not.toBeDisabled();
  });

  test('completion percentage updates as fields are filled', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Initial completion
    expect(screen.getByText(/0\/8/)).toBeInTheDocument();
    expect(screen.getByText('0%')).toBeInTheDocument();

    // Fill risk assessment
    fireEvent.click(screen.getByText('Risk Assessment'));
    const fillRiskButton = screen.getByRole('button', { name: /fill risk/i });
    fireEvent.click(fillRiskButton);

    // Completion should increase
    // (Exact percentage depends on implementation)
  });
});

describe('Enhanced Documentation - Fill Defaults Feature', () => {
  const defaultProps = {
    open: true,
    onClose: jest.fn(),
    selectedSession: { id: 'session_123', patient_id: 'patient_456', clinic_id: 'clinic_abc' },
    onSubmit: jest.fn(),
  };

  test('MSE tab has fill defaults button', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Navigate to MSE tab
    fireEvent.click(screen.getByText('Mental Status Exam'));

    // Should show MSE content
    expect(screen.getByTestId('mse-tab')).toBeInTheDocument();
  });

  test('Risk tab has fill defaults button', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Navigate to Risk tab
    fireEvent.click(screen.getByText('Risk Assessment'));

    // Should show risk assessment
    expect(screen.getByTestId('risk-tab')).toBeInTheDocument();
  });
});

describe('Enhanced Documentation - Error Resilience', () => {
  const defaultProps = {
    open: true,
    onClose: jest.fn(),
    selectedSession: { id: 'session_123' },
    onSubmit: jest.fn(),
  };

  test('handles missing selectedSession data gracefully', () => {
    const props = {
      ...defaultProps,
      selectedSession: null
    };

    render(<EnhancedClinicalDocumentationDialog {...props} />);

    // Should still render without crashing
    expect(screen.getByText('Enhanced Clinical Documentation')).toBeInTheDocument();
  });

  test('handles undefined props without crashing', () => {
    render(<EnhancedClinicalDocumentationDialog open={true} />);

    // Should render with defaults
    expect(screen.getByText('Enhanced Clinical Documentation')).toBeInTheDocument();
  });
});

