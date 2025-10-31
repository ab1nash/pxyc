/**
 * Tests for Fill Defaults Functionality
 * Tests the one-click fill defaults feature across all tabs
 */
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import MentalStatusExamTab from '../tabs/MentalStatusExamTab';
import RiskAssessmentTab from '../tabs/RiskAssessmentTab';
import InterventionsTab from '../tabs/InterventionsTab';

describe('MentalStatusExamTab - Fill Defaults', () => {
  test('has fill normal defaults button', () => {
    const mockOnChange = jest.fn();
    render(<MentalStatusExamTab mseData={{}} onMseChange={mockOnChange} />);

    expect(screen.getByRole('button', { name: /fill normal defaults/i })).toBeInTheDocument();
  });

  test('fills all MSE fields with normal values', () => {
    const mockOnChange = jest.fn();
    render(<MentalStatusExamTab mseData={{}} onMseChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill normal defaults/i });
    fireEvent.click(fillButton);

    expect(mockOnChange).toHaveBeenCalledWith(
      expect.objectContaining({
        appearance: expect.objectContaining({
          grooming_hygiene: 'Well-groomed',
          dress: 'Appropriate for setting'
        }),
        behavior: expect.objectContaining({
          attitude: 'Cooperative',
          eye_contact: 'Good'
        }),
        speech: expect.objectContaining({
          rate: 'Normal',
          volume: 'Normal'
        }),
        mood_affect: expect.objectContaining({
          stated_mood: 'Euthymic (Normal)',
          affect_range: 'Full range'
        }),
        thought: expect.objectContaining({
          thought_process: 'Logical',
          delusions: ['No delusions']
        }),
        perception: expect.objectContaining({
          hallucinations: ['No hallucinations']
        }),
        cognition: expect.objectContaining({
          alertness: 'Alert',
          orientation: ['Person', 'Place', 'Time', 'Situation']
        }),
        insight_judgment: expect.objectContaining({
          insight: 'Good',
          judgment: 'Good'
        })
      })
    );
  });

  test('fill defaults includes all required MSE domains', () => {
    const mockOnChange = jest.fn();
    render(<MentalStatusExamTab mseData={{}} onMseChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill normal defaults/i });
    fireEvent.click(fillButton);

    const filledData = mockOnChange.mock.calls[0][0];

    expect(filledData).toHaveProperty('appearance');
    expect(filledData).toHaveProperty('behavior');
    expect(filledData).toHaveProperty('speech');
    expect(filledData).toHaveProperty('mood_affect');
    expect(filledData).toHaveProperty('thought');
    expect(filledData).toHaveProperty('perception');
    expect(filledData).toHaveProperty('cognition');
    expect(filledData).toHaveProperty('insight_judgment');
  });
});

describe('RiskAssessmentTab - Fill Defaults', () => {
  test('has fill low risk button', () => {
    const mockOnChange = jest.fn();
    render(<RiskAssessmentTab riskData={{}} onRiskChange={mockOnChange} />);

    expect(screen.getByRole('button', { name: /fill low risk/i })).toBeInTheDocument();
  });

  test('fills low risk assessment', () => {
    const mockOnChange = jest.fn();
    render(<RiskAssessmentTab riskData={{}} onRiskChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill low risk/i });
    fireEvent.click(fillButton);

    expect(mockOnChange).toHaveBeenCalledWith(
      expect.objectContaining({
        suicidal_ideation_status: 'Convincingly Denies',
        si_overall_risk: 'Low',
        si_protective_factors: expect.arrayContaining([
          'Strong family/social support',
          'Engaged in treatment'
        ]),
        homicidal_ideation_status: 'Convincingly Denies',
        hi_overall_risk: 'Low',
        nssi_status: ['No history']
      })
    );
  });

  test('low risk has protective factors', () => {
    const mockOnChange = jest.fn();
    render(<RiskAssessmentTab riskData={{}} onRiskChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill low risk/i });
    fireEvent.click(fillButton);

    const filledData = mockOnChange.mock.calls[0][0];

    expect(filledData.si_protective_factors.length).toBeGreaterThan(0);
    expect(filledData.si_risk_factors).toEqual([]);
  });
});

describe('InterventionsTab - Fill Defaults', () => {
  test('has fill common session button', () => {
    const mockOnChange = jest.fn();
    render(<InterventionsTab interventionData={{}} onInterventionChange={mockOnChange} />);

    expect(screen.getByRole('button', { name: /fill common session/i })).toBeInTheDocument();
  });

  test('fills common interventions and progress', () => {
    const mockOnChange = jest.fn();
    render(<InterventionsTab interventionData={{}} onInterventionChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill common session/i });
    fireEvent.click(fillButton);

    expect(mockOnChange).toHaveBeenCalledWith(
      expect.objectContaining({
        subjective_report: expect.any(String),
        interventions_used: expect.arrayContaining([
          'Active listening',
          'Psychoeducation'
        ]),
        content_of_therapy: expect.any(String),
        progress_toward_goals: expect.any(String),
        progress_assessment: 'Fair Progress'
      })
    );
  });

  test('common session includes required fields', () => {
    const mockOnChange = jest.fn();
    render(<InterventionsTab interventionData={{}} onInterventionChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill common session/i });
    fireEvent.click(fillButton);

    const filledData = mockOnChange.mock.calls[0][0];

    // Must have interventions (required for medical necessity)
    expect(filledData.interventions_used.length).toBeGreaterThan(0);
    
    // Must have progress (Golden Thread requirement)
    expect(filledData.progress_toward_goals).toBeTruthy();
  });

  test('fills multiple common interventions', () => {
    const mockOnChange = jest.fn();
    render(<InterventionsTab interventionData={{}} onInterventionChange={mockOnChange} />);

    const fillButton = screen.getByRole('button', { name: /fill common session/i });
    fireEvent.click(fillButton);

    const filledData = mockOnChange.mock.calls[0][0];

    // Should include at least 3-4 common interventions
    expect(filledData.interventions_used.length).toBeGreaterThanOrEqual(3);
  });
});

describe('Fill Defaults - Integration', () => {
  test('fill defaults significantly increases completion score', () => {
    // Simulate completing a session using fill defaults
    const mockOnChange = jest.fn();
    
    // Fill MSE
    render(<MentalStatusExamTab mseData={{}} onMseChange={mockOnChange} />);
    fireEvent.click(screen.getByRole('button', { name: /fill normal defaults/i }));
    const mseData = mockOnChange.mock.calls[0][0];
    
    // Verify MSE has substance
    expect(Object.keys(mseData).length).toBeGreaterThan(5);
    
    // Fill Risk
    mockOnChange.mockClear();
    render(<RiskAssessmentTab riskData={{}} onRiskChange={mockOnChange} />);
    fireEvent.click(screen.getByRole('button', { name: /fill low risk/i }));
    const riskData = mockOnChange.mock.calls[0][0];
    
    // Verify required risk fields present
    expect(riskData.suicidal_ideation_status).toBe('Convincingly Denies');
    expect(riskData.si_overall_risk).toBe('Low');
    
    // Fill Interventions
    mockOnChange.mockClear();
    render(<InterventionsTab interventionData={{}} onInterventionChange={mockOnChange} />);
    fireEvent.click(screen.getByRole('button', { name: /fill common session/i }));
    const interventionData = mockOnChange.mock.calls[0][0];
    
    // Verify interventions present
    expect(interventionData.interventions_used.length).toBeGreaterThan(0);
    expect(interventionData.progress_toward_goals).toBeTruthy();
  });
});

