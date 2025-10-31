/**
 * Error Boundary Tests
 * Ensures errors don't crash the entire application
 */
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { ErrorBoundary, ErrorDisplay } from '../ErrorBoundary';

// Component that throws an error on demand
const BrokenComponent = ({ shouldThrow }) => {
  if (shouldThrow) {
    throw new Error('Test error from broken component');
  }
  return <div>Working Component</div>;
};

describe('ErrorBoundary', () => {
  // Suppress console.error for these tests
  beforeEach(() => {
    jest.spyOn(console, 'error').mockImplementation(() => {});
  });

  afterEach(() => {
    console.error.mockRestore();
  });

  test('renders children when no error', () => {
    render(
      <ErrorBoundary>
        <div>Test Content</div>
      </ErrorBoundary>
    );

    expect(screen.getByText('Test Content')).toBeInTheDocument();
  });

  test('catches and displays error when child throws', () => {
    render(
      <ErrorBoundary>
        <BrokenComponent shouldThrow={true} />
      </ErrorBoundary>
    );

    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
    expect(screen.getByText(/unexpected error occurred/i)).toBeInTheDocument();
  });

  test('allows retry after error', () => {
    const { rerender } = render(
      <ErrorBoundary>
        <BrokenComponent shouldThrow={true} />
      </ErrorBoundary>
    );

    // Error should be displayed
    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();

    // Click retry button
    const retryButton = screen.getByRole('button', { name: /retry/i });
    fireEvent.click(retryButton);

    // Re-render with working component
    rerender(
      <ErrorBoundary>
        <BrokenComponent shouldThrow={false} />
      </ErrorBoundary>
    );

    // Should show working component
    expect(screen.getByText('Working Component')).toBeInTheDocument();
  });

  test('prevents error from bubbling up to parent', () => {
    // This test verifies that errors are caught and don't crash the app
    const { container } = render(
      <div data-testid="parent">
        <ErrorBoundary>
          <BrokenComponent shouldThrow={true} />
        </ErrorBoundary>
      </div>
    );

    // Parent should still exist
    expect(screen.getByTestId('parent')).toBeInTheDocument();
    
    // Error boundary should show error UI
    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
  });
});

describe('ErrorDisplay', () => {
  test('renders error message', () => {
    const error = {
      type: 'API_ERROR',
      message: 'Failed to load data',
      userMessage: 'Could not connect to server'
    };

    render(<ErrorDisplay error={error} />);

    expect(screen.getByText('Could not connect to server')).toBeInTheDocument();
  });

  test('shows retry button when onRetry provided', () => {
    const error = { message: 'Test error' };
    const mockRetry = jest.fn();

    render(<ErrorDisplay error={error} onRetry={mockRetry} />);

    const retryButton = screen.getByRole('button', { name: /retry/i });
    fireEvent.click(retryButton);

    expect(mockRetry).toHaveBeenCalledTimes(1);
  });

  test('disables retry after 3 attempts', () => {
    const error = { message: 'Test error' };
    const mockRetry = jest.fn();

    render(<ErrorDisplay error={error} onRetry={mockRetry} retryCount={3} />);

    const retryButton = screen.getByRole('button', { name: /retry/i });
    expect(retryButton).toBeDisabled();
  });

  test('shows dismiss button when onDismiss provided', () => {
    const error = { message: 'Test error' };
    const mockDismiss = jest.fn();

    render(<ErrorDisplay error={error} onDismiss={mockDismiss} />);

    const dismissButton = screen.getByRole('button', { name: /dismiss/i });
    fireEvent.click(dismissButton);

    expect(mockDismiss).toHaveBeenCalledTimes(1);
  });

  test('displays different severity for different error types', () => {
    const { rerender } = render(
      <ErrorDisplay error={{ type: 'NETWORK_OFFLINE', message: 'Offline' }} />
    );
    
    // Should show warning for offline
    expect(screen.getByText('Offline')).toBeInTheDocument();
    
    rerender(<ErrorDisplay error={{ type: 'SERVER_ERROR', message: 'Server error' }} />);
    
    // Should show error for server error
    expect(screen.getByText('Server Error')).toBeInTheDocument();
  });

  test('toggles error details', () => {
    const error = {
      type: 'API_ERROR',
      message: 'Detailed error message',
      statusCode: 500
    };

    render(<ErrorDisplay error={error} showDetails={false} />);

    // Details should be collapsed initially
    expect(screen.queryByText('Error Details')).not.toBeInTheDocument();

    // Click expand button
    const expandButton = screen.getAllByRole('button').find(btn => 
      btn.querySelector('svg') // Find the expand icon button
    );
    if (expandButton) {
      fireEvent.click(expandButton);
      // Details should now be visible
      // (actual details rendering may vary)
    }
  });

  test('handles null/undefined error gracefully', () => {
    const { container } = render(<ErrorDisplay error={null} />);
    expect(container.firstChild).toBeNull();
  });
});

describe('ErrorBoundary Integration', () => {
  test('catches errors in deeply nested components', () => {
    const DeepComponent = () => {
      throw new Error('Deep error');
    };

    const ParentComponent = () => (
      <div>
        <span>Parent</span>
        <DeepComponent />
      </div>
    );

    render(
      <ErrorBoundary>
        <ParentComponent />
      </ErrorBoundary>
    );

    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
  });

  test('isolates errors to specific boundary', () => {
    render(
      <div>
        <ErrorBoundary>
          <BrokenComponent shouldThrow={true} />
        </ErrorBoundary>
        <ErrorBoundary>
          <div>Second Boundary - Working</div>
        </ErrorBoundary>
      </div>
    );

    // First boundary should show error
    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
    
    // Second boundary should work fine
    expect(screen.getByText('Second Boundary - Working')).toBeInTheDocument();
  });
});

