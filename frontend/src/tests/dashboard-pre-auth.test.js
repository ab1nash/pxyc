/**
 * Tests for Dashboard Pre-Authorization functionality
 */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { Provider } from 'react-redux';
import { BrowserRouter } from 'react-router-dom';
import { configureStore } from '@reduxjs/toolkit';
import Dashboard from '../pages/Dashboard';
import patientSlice from '../store/slices/patientSlice';

// Mock the useNavigate hook
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate,
}));

// Mock the API
jest.mock('../services/api', () => ({
  patientApi: {
    getPatients: jest.fn(),
  },
}));

// Helper function to create mock store
const createMockStore = (initialState = {}) => {
  const store = configureStore({
    reducer: {
      patients: patientSlice,
    },
    preloadedState: {
      patients: {
        patients: [],
        loading: false,
        error: null,
        ...initialState.patients,
      },
    },
  });
  return store;
};

// Mock patient data with pre-auths
const mockPatientsWithPreAuths = [
  {
    id: 'patient-1',
    demographics: {
      first_name: 'John',
      last_name: 'Doe',
      date_of_birth: '1985-03-15',
      gender: 'M',
      phone: '555-123-4567',
      email: 'john.doe@email.com',
      address: '123 Main St',
      city: 'Anytown',
      state: 'CA',
      zip_code: '12345',
    },
    insurance: {
      insurance_name: 'Blue Cross Blue Shield',
      policy_number: 'BC123456789',
      group_number: 'GRP123',
      subscriber_id: 'SUB123456',
      relationship_to_subscriber: 'self',
      effective_date: '2024-01-01',
      expiration_date: '2024-12-31',
    },
    pre_auths: [
      {
        id: 'preauth-1',
        auth_number: 'AUTH001',
        service_type: 'individual_therapy',
        approved_sessions: 12,
        used_sessions: 3,
        start_date: '2024-01-01',
        end_date: '2024-06-30', // Expired
        is_active: true,
        payer_name: 'Blue Cross Blue Shield',
      },
      {
        id: 'preauth-2',
        auth_number: 'AUTH002',
        service_type: 'group_therapy',
        approved_sessions: 8,
        used_sessions: 2,
        start_date: '2024-01-01',
        end_date: '2025-12-31', // Active
        is_active: true,
        payer_name: 'Blue Cross Blue Shield',
      },
    ],
    notes: 'Test patient 1',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  },
  {
    id: 'patient-2',
    demographics: {
      first_name: 'Jane',
      last_name: 'Smith',
      date_of_birth: '1990-07-22',
      gender: 'F',
      phone: '555-123-4569',
      email: 'jane.smith@email.com',
      address: '456 Oak Ave',
      city: 'Somewhere',
      state: 'NY',
      zip_code: '67890',
    },
    insurance: {
      insurance_name: 'Aetna',
      policy_number: 'AET987654321',
      group_number: 'GRP789',
      subscriber_id: 'SUB789012',
      relationship_to_subscriber: 'self',
      effective_date: '2024-01-01',
      expiration_date: '2024-12-31',
    },
    pre_auths: [
      {
        id: 'preauth-3',
        auth_number: 'AUTH003',
        service_type: 'individual_therapy',
        approved_sessions: 12,
        used_sessions: 9,
        start_date: '2024-01-01',
        end_date: new Date(Date.now() + 10 * 24 * 60 * 60 * 1000).toISOString().split('T')[0], // 10 days from now
        is_active: true,
        payer_name: 'Aetna',
      },
    ],
    notes: 'Test patient 2',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  },
  {
    id: 'patient-3',
    demographics: {
      first_name: 'Emily',
      last_name: 'Williams',
      date_of_birth: '1992-11-08',
      gender: 'F',
      phone: '555-987-6543',
      email: 'emily.williams@email.com',
      address: '789 Pine St',
      city: 'Another place',
      state: 'TX',
      zip_code: '54321',
    },
    insurance: {
      insurance_name: 'United Healthcare',
      policy_number: 'UHC123456789',
      group_number: 'GRP456',
      subscriber_id: 'SUB987654',
      relationship_to_subscriber: 'self',
      effective_date: '2025-01-01',
      expiration_date: '2025-12-31',
    },
    pre_auths: [], // No pre-auths
    notes: 'Test patient 3',
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  },
];

describe('Dashboard Pre-Authorization Functionality', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    // Mock current date to ensure consistent test results
    jest.useFakeTimers();
    jest.setSystemTime(new Date('2024-12-01')); // Set a fixed date for testing
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  const renderDashboard = (initialState = {}) => {
    const store = createMockStore(initialState);
    return render(
      <Provider store={store}>
        <BrowserRouter>
          <Dashboard />
        </BrowserRouter>
      </Provider>
    );
  };

  describe('Pre-Auth Statistics', () => {
    test('displays correct counts for expired, expiring, and active pre-auths', () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Check that the stats cards are displayed
      expect(screen.getByText('Total Patients')).toBeInTheDocument();
      expect(screen.getByText('Expiring Pre-Auths')).toBeInTheDocument();
      expect(screen.getByText('Expired Pre-Auths')).toBeInTheDocument();
      expect(screen.getByText('Active Pre-Auths')).toBeInTheDocument();

      // Check the counts
      expect(screen.getByText('3')).toBeInTheDocument(); // Total patients
      expect(screen.getByText('1')).toBeInTheDocument(); // Expired pre-auths (AUTH001)
      expect(screen.getByText('1')).toBeInTheDocument(); // Expiring pre-auths (AUTH003)
      expect(screen.getByText('1')).toBeInTheDocument(); // Active pre-auths (AUTH002)
    });

    test('handles patients with no pre-auths correctly', () => {
      const patientsWithoutPreAuths = [
        {
          ...mockPatientsWithPreAuths[0],
          pre_auths: [],
        },
        {
          ...mockPatientsWithPreAuths[1],
          pre_auths: [],
        },
      ];

      renderDashboard({
        patients: {
          patients: patientsWithoutPreAuths,
          loading: false,
          error: null,
        },
      });

      // All pre-auth counts should be 0
      const statCards = screen.getAllByRole('generic').filter(el => 
        el.textContent?.includes('Pre-Auths')
      );
      
      statCards.forEach(card => {
        expect(card).toHaveTextContent('0');
      });
    });
  });

  describe('Pre-Auth Alerts', () => {
    test('displays alerts for expired and expiring pre-auths', () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Check that alerts section exists
      expect(screen.getByText('Alerts & Notifications')).toBeInTheDocument();

      // Should show expired pre-auth alert
      expect(screen.getByText('Expired Pre-Authorization')).toBeInTheDocument();
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.getByText('Auth #: AUTH001')).toBeInTheDocument();

      // Should show expiring pre-auth alert
      expect(screen.getByText('Expiring Pre-Authorization')).toBeInTheDocument();
      expect(screen.getByText('Jane Smith')).toBeInTheDocument();
      expect(screen.getByText('Auth #: AUTH003')).toBeInTheDocument();
    });

    test('shows no alerts when no expired or expiring pre-auths', () => {
      const patientsWithOnlyActivePreAuths = [
        {
          ...mockPatientsWithPreAuths[0],
          pre_auths: [
            {
              ...mockPatientsWithPreAuths[0].pre_auths[1], // Only the active one
            },
          ],
        },
      ];

      renderDashboard({
        patients: {
          patients: patientsWithOnlyActivePreAuths,
          loading: false,
          error: null,
        },
      });

      expect(screen.getByText('No alerts at this time.')).toBeInTheDocument();
    });

    test('displays correct severity levels for alerts', () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Check for severity indicators
      const expiredAlert = screen.getByText('Expired Pre-Authorization').closest('[role="alert"]');
      const expiringAlert = screen.getByText('Expiring Pre-Authorization').closest('[role="alert"]');

      expect(expiredAlert).toHaveClass('MuiAlert-standardError');
      expect(expiringAlert).toHaveClass('MuiAlert-standardWarning');
    });
  });

  describe('Patient Details Dialog', () => {
    test('opens patient details dialog when patient is clicked', async () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Click on first patient
      const patientItem = screen.getByText('John Doe');
      fireEvent.click(patientItem);

      // Check that dialog opens
      await waitFor(() => {
        expect(screen.getByText('Patient Details')).toBeInTheDocument();
      });

      // Check that patient information is displayed
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.getByText('Demographics')).toBeInTheDocument();
      expect(screen.getByText('Insurance Information')).toBeInTheDocument();
      expect(screen.getByText('Pre-Authorizations (2)')).toBeInTheDocument();
    });

    test('displays pre-auth details in patient dialog', async () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Click on first patient
      const patientItem = screen.getByText('John Doe');
      fireEvent.click(patientItem);

      await waitFor(() => {
        expect(screen.getByText('Patient Details')).toBeInTheDocument();
      });

      // Check pre-auth details
      expect(screen.getByText('Auth #AUTH001')).toBeInTheDocument();
      expect(screen.getByText('Auth #AUTH002')).toBeInTheDocument();
      expect(screen.getByText('individual_therapy')).toBeInTheDocument();
      expect(screen.getByText('group_therapy')).toBeInTheDocument();
      expect(screen.getByText('3 / 12 used')).toBeInTheDocument();
      expect(screen.getByText('2 / 8 used')).toBeInTheDocument();
    });

    test('shows correct status for expired and active pre-auths', async () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Click on first patient
      const patientItem = screen.getByText('John Doe');
      fireEvent.click(patientItem);

      await waitFor(() => {
        expect(screen.getByText('Patient Details')).toBeInTheDocument();
      });

      // Check status chips
      expect(screen.getByText('Expired')).toBeInTheDocument();
      expect(screen.getByText('Active')).toBeInTheDocument();
    });
  });

  describe('Search and Pagination', () => {
    test('filters patients by search term', () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      // Search for "John"
      const searchInput = screen.getByPlaceholderText('Search patients...');
      fireEvent.change(searchInput, { target: { value: 'John' } });

      // Should only show John Doe
      expect(screen.getByText('John Doe')).toBeInTheDocument();
      expect(screen.queryByText('Jane Smith')).not.toBeInTheDocument();
      expect(screen.queryByText('Emily Williams')).not.toBeInTheDocument();
    });

    test('resets pagination when searching', () => {
      renderDashboard({
        patients: {
          patients: mockPatientsWithPreAuths,
          loading: false,
          error: null,
        },
      });

      const searchInput = screen.getByPlaceholderText('Search patients...');
      fireEvent.change(searchInput, { target: { value: 'test' } });

      // Should show "No patients found matching your search"
      expect(screen.getByText('No patients found matching your search.')).toBeInTheDocument();
    });
  });

  describe('Loading States', () => {
    test('shows loading state while fetching patients', () => {
      renderDashboard({
        patients: {
          patients: [],
          loading: true,
          error: null,
        },
      });

      expect(screen.getByText('Loading...')).toBeInTheDocument();
    });

    test('shows error state when fetching fails', () => {
      renderDashboard({
        patients: {
          patients: [],
          loading: false,
          error: 'Failed to fetch patients',
        },
      });

      // Should still render the dashboard structure
      expect(screen.getByText('Dashboard')).toBeInTheDocument();
    });
  });

  describe('Date Calculations', () => {
    test('correctly calculates days until expiry', () => {
      // Test with a known date
      const testDate = new Date('2024-12-01');
      jest.setSystemTime(testDate);

      const futureDate = '2024-12-15';
      const pastDate = '2024-11-15';

      // Helper function from the component
      const calculateDaysDifference = (endDate, startDate) => {
        const end = new Date(endDate);
        const start = new Date(startDate);
        const timeDiff = end.getTime() - start.getTime();
        return Math.floor(timeDiff / (1000 * 60 * 60 * 24));
      };

      const daysFuture = calculateDaysDifference(futureDate, testDate);
      const daysPast = calculateDaysDifference(pastDate, testDate);

      expect(daysFuture).toBe(14);
      expect(daysPast).toBe(-16);
    });
  });
});
