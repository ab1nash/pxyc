import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import CodesTab from '../CodesTab';
import { aiApi } from '../../../services/api';

// Mock the API
jest.mock('../../../services/api', () => ({
  aiApi: {
    predictCPT: jest.fn(),
    predictDiagnosis: jest.fn(),
    recordCPTFeedback: jest.fn(),
  },
}));

describe('CodesTab Component', () => {
  const mockFormData = {
    cpt_code: '',
    cpt_description: '',
    cpt_codes: [],
    icd_code: '',
    icd_description: '',
    icd_codes: [],
    modifiers: [],
  };
  
  const mockHandleInputChange = jest.fn();
  const mockHandleSelectCptCode = jest.fn();
  
  const mockSessionData = {
    id: 'test-session-123',
    duration: 45,
  };
  
  const mockDocumentation = {
    interventions_used: ['CBT', 'Active listening'],
    subjective_report: 'Patient reports anxiety',
    audio_transcript: 'Test transcript',
    content_of_therapy: 'Discussed coping strategies',
    progress_toward_goals: 'Making progress',
  };
  
  beforeEach(() => {
    jest.clearAllMocks();
  });
  
  test('renders CPT codes section', () => {
    render(
      <CodesTab
        formData={mockFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    expect(screen.getByText('CPT Codes')).toBeInTheDocument();
    expect(screen.getByText('AI Suggest CPT')).toBeInTheDocument();
  });
  
  test('renders ICD codes section', () => {
    render(
      <CodesTab
        formData={mockFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    expect(screen.getByText('Diagnosis Codes (ICD-10)')).toBeInTheDocument();
    expect(screen.getByText('AI Suggest Diagnosis')).toBeInTheDocument();
  });
  
  test('calls diagnosis prediction API when AI Suggest button is clicked', async () => {
    aiApi.predictDiagnosis.mockResolvedValue({
      data: {
        success: true,
        predictions: [
          {
            icd10_code: 'F41.1',
            dsm5_description: 'Generalized Anxiety Disorder',
            confidence: 0.85,
            justification: 'Patient reports anxiety symptoms',
          },
        ],
      },
    });
    
    render(
      <CodesTab
        formData={mockFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    const suggestButton = screen.getByText('AI Suggest Diagnosis');
    fireEvent.click(suggestButton);
    
    await waitFor(() => {
      expect(aiApi.predictDiagnosis).toHaveBeenCalledWith({
        session_id: 'test-session-123',
        subjective_report: 'Patient reports anxiety',
        audio_transcript: 'Test transcript',
        clinical_summary: undefined,
        standardized_assessments: [],
      });
    });
  });
  
  test('adds manual CPT code with description', async () => {
    const { rerender } = render(
      <CodesTab
        formData={mockFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Enter CPT code
    const cptCodeInput = screen.getByLabelText('CPT Code');
    fireEvent.change(cptCodeInput, { target: { name: 'cpt_code', value: '90834' } });
    
    // Enter description
    const descriptionInput = screen.getByLabelText('Description (Optional)');
    fireEvent.change(descriptionInput, { 
      target: { name: 'cpt_description', value: 'Psychotherapy, 45 minutes' } 
    });
    
    // Update formData with the values
    const updatedFormData = {
      ...mockFormData,
      cpt_code: '90834',
      cpt_description: 'Psychotherapy, 45 minutes',
    };
    
    rerender(
      <CodesTab
        formData={updatedFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Click Add Code button
    const addButton = screen.getAllByText('Add Code')[0];
    fireEvent.click(addButton);
    
    // Verify handleInputChange was called with correct data
    await waitFor(() => {
      expect(mockHandleInputChange).toHaveBeenCalledWith({
        target: {
          name: 'cpt_codes',
          value: [
            {
              code: '90834',
              description: 'Psychotherapy, 45 minutes',
            },
          ],
        },
      });
    });
  });
  
  test('adds manual ICD code with description', async () => {
    const { rerender } = render(
      <CodesTab
        formData={mockFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Enter ICD code
    const icdCodeInput = screen.getByLabelText('ICD-10 Code');
    fireEvent.change(icdCodeInput, { target: { name: 'icd_code', value: 'F41.1' } });
    
    // Enter diagnosis description
    const diagnosisInput = screen.getByLabelText('Diagnosis Description');
    fireEvent.change(diagnosisInput, { 
      target: { name: 'icd_description', value: 'Generalized Anxiety Disorder' } 
    });
    
    // Update formData with the values
    const updatedFormData = {
      ...mockFormData,
      icd_code: 'F41.1',
      icd_description: 'Generalized Anxiety Disorder',
    };
    
    rerender(
      <CodesTab
        formData={updatedFormData}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Click Add Code button
    const addButton = screen.getAllByText('Add Code')[1];
    fireEvent.click(addButton);
    
    // Verify handleInputChange was called with correct data
    await waitFor(() => {
      expect(mockHandleInputChange).toHaveBeenCalledWith({
        target: {
          name: 'icd_codes',
          value: [
            {
              code: 'F41.1',
              description: 'Generalized Anxiety Disorder',
            },
          ],
        },
      });
    });
  });
  
  test('displays added CPT codes with descriptions', () => {
    const formDataWithCodes = {
      ...mockFormData,
      cpt_codes: [
        { code: '90834', description: 'Psychotherapy, 45 minutes' },
        { code: '90837', description: 'Psychotherapy, 60 minutes' },
      ],
    };
    
    render(
      <CodesTab
        formData={formDataWithCodes}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    expect(screen.getByText('90834: Psychotherapy, 45 minutes')).toBeInTheDocument();
    expect(screen.getByText('90837: Psychotherapy, 60 minutes')).toBeInTheDocument();
  });
  
  test('displays added ICD codes with descriptions', () => {
    const formDataWithCodes = {
      ...mockFormData,
      icd_codes: [
        { code: 'F41.1', description: 'Generalized Anxiety Disorder' },
        { code: 'F32.9', description: 'Major Depressive Disorder' },
      ],
    };
    
    render(
      <CodesTab
        formData={formDataWithCodes}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    expect(screen.getByText('F41.1: Generalized Anxiety Disorder')).toBeInTheDocument();
    expect(screen.getByText('F32.9: Major Depressive Disorder')).toBeInTheDocument();
  });
  
  test('allows editing of CPT codes', () => {
    const formDataWithCodes = {
      ...mockFormData,
      cpt_codes: [
        { code: '90834', description: 'Psychotherapy, 45 minutes' },
      ],
    };
    
    render(
      <CodesTab
        formData={formDataWithCodes}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Click on the chip to edit
    const chip = screen.getByText('90834: Psychotherapy, 45 minutes');
    fireEvent.click(chip);
    
    // Verify the code was removed from the list and populated in inputs
    expect(mockHandleInputChange).toHaveBeenCalledWith({
      target: { name: 'cpt_code', value: '90834' },
    });
    expect(mockHandleInputChange).toHaveBeenCalledWith({
      target: { name: 'cpt_description', value: 'Psychotherapy, 45 minutes' },
    });
  });
  
  test('prevents adding duplicate CPT codes', () => {
    const formDataWithCodes = {
      ...mockFormData,
      cpt_code: '90834',
      cpt_description: 'Psychotherapy, 45 minutes',
      cpt_codes: [
        { code: '90834', description: 'Psychotherapy, 45 minutes' },
      ],
    };
    
    // Mock alert
    const alertMock = jest.spyOn(window, 'alert').mockImplementation(() => {});
    
    render(
      <CodesTab
        formData={formDataWithCodes}
        handleInputChange={mockHandleInputChange}
        handleSelectCptCode={mockHandleSelectCptCode}
        sessionData={mockSessionData}
        documentation={mockDocumentation}
      />
    );
    
    // Try to add the same code again
    const addButton = screen.getAllByText('Add Code')[0];
    fireEvent.click(addButton);
    
    expect(alertMock).toHaveBeenCalledWith('This CPT code is already added');
    
    alertMock.mockRestore();
  });
});

