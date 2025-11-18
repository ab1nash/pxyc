import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AudioRecorder from '../AudioRecorder';

// Mock the API
jest.mock('../../services/api', () => ({
  __esModule: true,
  default: {
    post: jest.fn(),
  },
  sessionApi: {
    updateSession: jest.fn(),
  },
}));

describe('AudioRecorder Component', () => {
  let mockGetUserMedia;
  let mockPermissionsQuery;
  
  beforeEach(() => {
    // Mock MediaRecorder
    global.MediaRecorder = jest.fn().mockImplementation(() => ({
      start: jest.fn(),
      stop: jest.fn(),
      ondataavailable: null,
      onstop: null,
      state: 'inactive',
    }));
    
    // Mock navigator.mediaDevices.getUserMedia
    mockGetUserMedia = jest.fn();
    global.navigator.mediaDevices = {
      getUserMedia: mockGetUserMedia,
    };
    
    // Mock navigator.permissions
    mockPermissionsQuery = jest.fn();
    global.navigator.permissions = {
      query: mockPermissionsQuery,
    };
  });
  
  afterEach(() => {
    jest.clearAllMocks();
  });
  
  test('renders audio recorder component', () => {
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    expect(screen.getByText('Audio Dictation')).toBeInTheDocument();
    expect(screen.getByText('Start Recording')).toBeInTheDocument();
  });
  
  test('checks microphone permission on mount', async () => {
    mockPermissionsQuery.mockResolvedValue({
      state: 'granted',
      onchange: null,
    });
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    await waitFor(() => {
      expect(mockPermissionsQuery).toHaveBeenCalledWith({ name: 'microphone' });
    });
  });
  
  test('requests microphone access when start recording is clicked', async () => {
    mockGetUserMedia.mockResolvedValue({
      getTracks: () => [{ stop: jest.fn() }],
    });
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    const startButton = screen.getByText('Start Recording');
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(mockGetUserMedia).toHaveBeenCalledWith({
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
        },
      });
    });
  });
  
  test('shows error message when microphone access is denied', async () => {
    const permissionError = new Error('Permission denied');
    permissionError.name = 'NotAllowedError';
    mockGetUserMedia.mockRejectedValue(permissionError);
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    const startButton = screen.getByText('Start Recording');
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(screen.getByText(/Microphone access denied/i)).toBeInTheDocument();
      expect(screen.getByText(/Please click "Start Recording" again/i)).toBeInTheDocument();
    });
  });
  
  test('shows error message when no microphone is found', async () => {
    const notFoundError = new Error('No microphone found');
    notFoundError.name = 'NotFoundError';
    mockGetUserMedia.mockRejectedValue(notFoundError);
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    const startButton = screen.getByText('Start Recording');
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(screen.getByText(/No microphone found/i)).toBeInTheDocument();
    });
  });
  
  test('allows retry after permission is denied', async () => {
    const permissionError = new Error('Permission denied');
    permissionError.name = 'NotAllowedError';
    
    // First attempt fails
    mockGetUserMedia.mockRejectedValueOnce(permissionError);
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    const startButton = screen.getByText('Start Recording');
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(screen.getByText(/Microphone access denied/i)).toBeInTheDocument();
    });
    
    // Second attempt succeeds
    mockGetUserMedia.mockResolvedValue({
      getTracks: () => [{ stop: jest.fn() }],
    });
    
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(mockGetUserMedia).toHaveBeenCalledTimes(2);
      expect(screen.getByText('Stop Recording')).toBeInTheDocument();
    });
  });
  
  test('displays recording duration when recording', async () => {
    jest.useFakeTimers();
    
    mockGetUserMedia.mockResolvedValue({
      getTracks: () => [{ stop: jest.fn() }],
    });
    
    render(<AudioRecorder sessionId="test-session" clinicId="test-clinic" />);
    
    const startButton = screen.getByText('Start Recording');
    fireEvent.click(startButton);
    
    await waitFor(() => {
      expect(screen.getByText('Stop Recording')).toBeInTheDocument();
    });
    
    // Fast-forward time
    jest.advanceTimersByTime(5000);
    
    await waitFor(() => {
      expect(screen.getByText(/Recording\.\.\. 0:05/)).toBeInTheDocument();
    });
    
    jest.useRealTimers();
  });
});

