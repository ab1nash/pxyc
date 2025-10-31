/**
 * Tests for Enhanced SessionsList
 * Tests search, filters, and status indicators
 */
import React from 'react';
import { render, screen, fireEvent, within } from '@testing-library/react';
import SessionsList from '../SessionsList';

describe('SessionsList - Search and Filters', () => {
  const mockSessions = [
    {
      id: 'session_1',
      patient_name: 'John Doe',
      session_date: '2025-10-31T14:00:00Z',
      duration: 55,
      service_type: 'Individual_Therapy',
      assessment: 'Patient reports anxiety symptoms',
      diagnosis: 'Generalized Anxiety Disorder (F41.1)',
      treatment_plan: 'Weekly CBT',
      notes: 'Progress notes',
      cpt_code: '90837'
    },
    {
      id: 'session_2',
      patient_name: 'Jane Smith',
      session_date: '2025-10-30T10:00:00Z',
      duration: 45,
      service_type: 'Individual_Therapy',
      assessment: 'Depression assessment',
      diagnosis: 'Major Depressive Disorder (F33.1)',
      treatment_plan: '',
      notes: '',
      cpt_code: null
    },
    {
      id: 'session_3',
      patient_name: 'Bob Johnson',
      session_date: '2025-10-29T15:00:00Z',
      duration: 30,
      service_type: 'Individual_Therapy',
      assessment: '',
      diagnosis: '',
      treatment_plan: '',
      notes: '',
      cpt_code: null
    }
  ];

  const defaultProps = {
    sessions: mockSessions,
    loading: false,
    refreshing: false,
    onSessionSelect: jest.fn(),
    searchParams: new URLSearchParams()
  };

  test('renders all sessions initially', () => {
    render(<SessionsList {...defaultProps} />);
    
    expect(screen.getByText('John Doe')).toBeInTheDocument();
    expect(screen.getByText('Jane Smith')).toBeInTheDocument();
    expect(screen.getByText('Bob Johnson')).toBeInTheDocument();
  });

  test('search filters by patient name', () => {
    render(<SessionsList {...defaultProps} />);
    
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: 'John' } });
    
    expect(screen.getByText('John Doe')).toBeInTheDocument();
    expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
    expect(screen.queryByText('Bob Johnson')).not.toBeInTheDocument();
  });

  test('search filters by diagnosis', () => {
    render(<SessionsList {...defaultProps} />);
    
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: 'anxiety' } });
    
    expect(screen.getByText('John Doe')).toBeInTheDocument();
    expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
  });

  test('search filters by CPT code', () => {
    render(<SessionsList {...defaultProps} />);
    
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: '90837' } });
    
    expect(screen.getByText('John Doe')).toBeInTheDocument();
    expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
  });

  test('documentation status filter works', () => {
    render(<SessionsList {...defaultProps} />);
    
    // Open status filter
    const statusSelect = screen.getByLabelText(/documentation status/i);
    fireEvent.mouseDown(statusSelect);
    
    // Select "Complete"
    const completeOption = screen.getByRole('option', { name: /^complete$/i });
    fireEvent.click(completeOption);
    
    // Should only show John Doe (100% complete)
    expect(screen.getByText('John Doe')).toBeInTheDocument();
  });

  test('coding status filter works', () => {
    render(<SessionsList {...defaultProps} />);
    
    // Open coding filter
    const codingSelect = screen.getByLabelText(/coding status/i);
    fireEvent.mouseDown(codingSelect);
    
    // Select "Fully Coded"
    const codedOption = screen.getByRole('option', { name: /fully coded/i });
    fireEvent.click(codedOption);
    
    // Should only show session 1 (has CPT + diagnosis)
    expect(screen.getByText('John Doe')).toBeInTheDocument();
    expect(screen.queryByText('Bob Johnson')).not.toBeInTheDocument();
  });

  test('shows count of filtered results', () => {
    render(<SessionsList {...defaultProps} />);
    
    // Initially shows all
    expect(screen.getByText('3 of 3')).toBeInTheDocument();
    
    // Search for John
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: 'John' } });
    
    // Should show 1 of 3
    expect(screen.getByText('1 of 3')).toBeInTheDocument();
  });

  test('shows no results message when no matches', () => {
    render(<SessionsList {...defaultProps} />);
    
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: 'NonexistentPatient' } });
    
    expect(screen.getByText(/no sessions match your filters/i)).toBeInTheDocument();
  });

  test('combines search and filters', () => {
    render(<SessionsList {...defaultProps} />);
    
    // Search for "Doe"
    const searchInput = screen.getByPlaceholderText(/search by patient name/i);
    fireEvent.change(searchInput, { target: { value: 'Smith' } });
    
    // Filter by coded
    const codingSelect = screen.getByLabelText(/coding status/i);
    fireEvent.mouseDown(codingSelect);
    const notCodedOption = screen.getByRole('option', { name: /not coded/i });
    fireEvent.click(notCodedOption);
    
    // Should show Jane Smith (matches name + not coded)
    expect(screen.getByText('Jane Smith')).toBeInTheDocument();
  });
});

describe('SessionsList - Status Indicators', () => {
  test('shows documentation completeness percentage', () => {
    const sessions = [
      {
        id: 'session_1',
        patient_name: 'Complete Patient',
        session_date: '2025-10-31T14:00:00Z',
        duration: 60,
        assessment: 'Test',
        diagnosis: 'Test',
        treatment_plan: 'Test',
        notes: 'Test',
        cpt_code: '90837'
      }
    ];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={jest.fn()}
        searchParams={new URLSearchParams()}
      />
    );

    expect(screen.getByText(/complete \(100%\)/i)).toBeInTheDocument();
  });

  test('shows coding status indicators', () => {
    const sessions = [
      {
        id: 'session_1',
        patient_name: 'Coded Patient',
        session_date: '2025-10-31T14:00:00Z',
        duration: 60,
        diagnosis: 'F41.1',
        cpt_code: '90837'
      },
      {
        id: 'session_2',
        patient_name: 'Not Coded Patient',
        session_date: '2025-10-30T14:00:00Z',
        duration: 45,
        diagnosis: '',
        cpt_code: null
      }
    ];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={jest.fn()}
        searchParams={new URLSearchParams()}
      />
    );

    expect(screen.getByText('Coded')).toBeInTheDocument();
    expect(screen.getByText('Not Coded')).toBeInTheDocument();
  });

  test('displays CPT code when present', () => {
    const sessions = [{
      id: 'session_1',
      patient_name: 'Test Patient',
      session_date: '2025-10-31T14:00:00Z',
      duration: 60,
      cpt_code: '90837'
    }];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={jest.fn()}
        searchParams={new URLSearchParams()}
      />
    );

    expect(screen.getByText('CPT Code')).toBeInTheDocument();
    expect(screen.getByText('90837')).toBeInTheDocument();
  });

  test('displays diagnosis when present', () => {
    const sessions = [{
      id: 'session_1',
      patient_name: 'Test Patient',
      session_date: '2025-10-31T14:00:00Z',
      duration: 60,
      diagnosis: 'Generalized Anxiety Disorder (F41.1)'
    }];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={jest.fn()}
        searchParams={new URLSearchParams()}
      />
    );

    expect(screen.getByText('Diagnosis')).toBeInTheDocument();
    expect(screen.getByText(/generalized anxiety disorder/i)).toBeInTheDocument();
  });
});

describe('SessionsList - User Interactions', () => {
  test('calls onSessionSelect when card clicked', () => {
    const mockSelect = jest.fn();
    const sessions = [{
      id: 'session_1',
      patient_name: 'Test Patient',
      session_date: '2025-10-31T14:00:00Z',
      duration: 60
    }];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={mockSelect}
        searchParams={new URLSearchParams()}
      />
    );

    const card = screen.getByText('Test Patient').closest('.MuiCard-root');
    fireEvent.click(card);

    expect(mockSelect).toHaveBeenCalledWith(sessions[0]);
  });

  test('shows hover effect on cards', () => {
    const sessions = [{
      id: 'session_1',
      patient_name: 'Test Patient',
      session_date: '2025-10-31T14:00:00Z',
      duration: 60
    }];

    render(
      <SessionsList 
        sessions={sessions}
        loading={false}
        refreshing={false}
        onSessionSelect={jest.fn()}
        searchParams={new URLSearchParams()}
      />
    );

    const card = screen.getByText('Test Patient').closest('.MuiCard-root');
    
    // Card should have cursor pointer
    expect(card).toHaveStyle({ cursor: 'pointer' });
  });
});

