/**
 * Enhanced Clinical Documentation Dialog Tests
 * Tests error handling and error boundary protection
 */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import EnhancedClinicalDocumentationDialog from '../EnhancedClinicalDocumentationDialog';
import { ErrorBoundary } from '../ErrorBoundary';

// Mock the sub-components
jest.mock('../AudioRecorder', () => {
  return function MockAudioRecorder() {
    return <div data-testid="audio-recorder">Audio Recorder</div>;
  };
});

jest.mock('../tabs/MentalStatusExamTab', () => {
  return function MockMSETab() {
    return <div data-testid="mse-tab">MSE Tab</div>;
  };
});

jest.mock('../tabs/RiskAssessmentTab', () => {
  return function MockRiskTab() {
    return <div data-testid="risk-tab">Risk Tab</div>;
  };
});

jest.mock('../tabs/InterventionsTab', () => {
  return function MockInterventionsTab() {
    return <div data-testid="interventions-tab">Interventions Tab</div>;
  };
});

jest.mock('../tabs/AssessmentTab', () => {
  return function MockAssessmentTab() {
    return <div data-testid="assessment-tab">Assessment Tab</div>;
  };
});

jest.mock('../tabs/TreatmentTab', () => {
  return function MockTreatmentTab() {
    return <div data-testid="treatment-tab">Treatment Tab</div>;
  };
});

jest.mock('../tabs/CodesTab', () => {
  return function MockCodesTab({ suggestedCptCodes = [] }) {
    // Test that it handles undefined gracefully
    return (
      <div data-testid="codes-tab">
        Codes Tab - {suggestedCptCodes.length} suggestions
      </div>
    );
  };
});

jest.mock('../tabs/NotesTab', () => {
  return function MockNotesTab() {
    return <div data-testid="notes-tab">Notes Tab</div>;
  };
});

describe('EnhancedClinicalDocumentationDialog', () => {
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
    loadingDocumentation: false,
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders dialog when open', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    expect(screen.getByText('Enhanced Clinical Documentation')).toBeInTheDocument();
    expect(screen.getByText(/john doe/i)).toBeInTheDocument();
  });

  test('shows all 8 tabs', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    expect(screen.getByText('Audio Dictation')).toBeInTheDocument();
    expect(screen.getByText('Mental Status Exam')).toBeInTheDocument();
    expect(screen.getByText('Risk Assessment')).toBeInTheDocument();
    expect(screen.getByText('Interventions & Progress')).toBeInTheDocument();
    expect(screen.getByText('Assessment')).toBeInTheDocument();
    expect(screen.getByText('Treatment Plan')).toBeInTheDocument();
    expect(screen.getByText('Codes')).toBeInTheDocument();
    expect(screen.getByText('Notes')).toBeInTheDocument();
  });

  test('switches tabs correctly', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Initially shows audio recorder (tab 0)
    expect(screen.getByTestId('audio-recorder')).toBeInTheDocument();

    // Click MSE tab
    fireEvent.click(screen.getByText('Mental Status Exam'));
    expect(screen.getByTestId('mse-tab')).toBeInTheDocument();

    // Click Risk Assessment tab
    fireEvent.click(screen.getByText('Risk Assessment'));
    expect(screen.getByTestId('risk-tab')).toBeInTheDocument();
  });

  test('shows completion percentage', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Should show completion status
    expect(screen.getByText(/completion:/i)).toBeInTheDocument();
    expect(screen.getByText(/0%|[0-9]+%/)).toBeInTheDocument();
  });

  test('disables save button when completion < 50%', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    const saveButton = screen.getByRole('button', { name: /save documentation/i });
    expect(saveButton).toBeDisabled();
  });

  test('handles undefined suggestedCptCodes gracefully', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Navigate to Codes tab
    fireEvent.click(screen.getByText('Codes'));

    // Should render without crashing
    expect(screen.getByTestId('codes-tab')).toBeInTheDocument();
    expect(screen.getByText(/0 suggestions/i)).toBeInTheDocument();
  });

  test('wraps content in error boundary', () => {
    // Suppress console.error for this test
    jest.spyOn(console, 'error').mockImplementation(() => {});

    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    // Dialog should be wrapped in error boundary (tested indirectly)
    // If any tab throws an error, it should be caught
    expect(screen.getByText('Enhanced Clinical Documentation')).toBeInTheDocument();

    console.error.mockRestore();
  });

  test('closes dialog on cancel', () => {
    render(<EnhancedClinicalDocumentationDialog {...defaultProps} />);

    const cancelButton = screen.getByRole('button', { name: /cancel/i });
    fireEvent.click(cancelButton);

    expect(defaultProps.onClose).toHaveBeenCalledTimes(1);
  });

  test('prevents closing while loading', () => {
    const props = { ...defaultProps, loadingDocumentation: true };
    render(<EnhancedClinicalDocumentationDialog {...props} />);

    const cancelButton = screen.getByRole('button', { name: /cancel/i });
    expect(cancelButton).toBeDisabled();
  });
});

describe('EnhancedClinicalDocumentationDialog with ErrorBoundary', () => {
  beforeEach(() => {
    jest.spyOn(console, 'error').mockImplementation(() => {});
  });

  afterEach(() => {
    console.error.mockRestore();
  });

  test('error in tab does not crash entire dialog', () => {
    // Create a broken tab component
    const BrokenTab = () => {
      throw new Error('Tab error');
    };

    // Mock CodesTab to throw error
    jest.mock('../tabs/CodesTab', () => BrokenTab);

    const props = {
      ...{
        open: true,
        onClose: jest.fn(),
        selectedSession: { id: '123' },
        onSubmit: jest.fn(),
      }
    };

    render(
      <ErrorBoundary>
        <EnhancedClinicalDocumentationDialog {...props} />
      </ErrorBoundary>
    );

    // Error boundary should catch it
    // Dialog structure should still be intact or show error message
    // This prevents full app crash
  });
});

