import React, { useState, useRef, useCallback, useEffect } from 'react';
import {
  Box,
  Button,
  Typography,
  CircularProgress,
  Alert,
  LinearProgress,
  TextField,
  Snackbar,
} from '@mui/material';
import {
  Mic,
  Stop,
  PlayArrow,
  Pause,
  Delete,
} from '@mui/icons-material';
import api from '../services/api';
import { sessionApi } from '../services/api';
import AIBadge from './AIBadge';

const AudioRecorder = ({ sessionId, clinicId, onTranscriptReady, initialNotes = '', onNotesChange }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [transcript, setTranscript] = useState('');
  const [notes, setNotes] = useState(initialNotes);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [error, setError] = useState(null);
  const [recordingDuration, setRecordingDuration] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [saveSnackbar, setSaveSnackbar] = useState({ open: false, message: '' });
  const [permissionStatus, setPermissionStatus] = useState('prompt'); // 'prompt', 'granted', 'denied'
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);
  const audioRef = useRef(null);

  // Sync with external notes changes
  useEffect(() => {
    setNotes(initialNotes);
  }, [initialNotes]);

  // Check microphone permission status on mount
  useEffect(() => {
    const checkPermission = async () => {
      try {
        if (navigator.permissions && navigator.permissions.query) {
          const result = await navigator.permissions.query({ name: 'microphone' });
          setPermissionStatus(result.state);
          
          // Listen for permission changes
          result.onchange = () => {
            setPermissionStatus(result.state);
          };
        }
      } catch (err) {
        console.log('Permission API not supported, will request on record');
      }
    };
    
    checkPermission();
  }, []);

  const startRecording = useCallback(async () => {
    try {
      setError(null);
      
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        } 
      });
      
      // Permission granted
      setPermissionStatus('granted');
      
      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: 'audio/webm',
      });
      
      audioChunksRef.current = [];
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };
      
      mediaRecorderRef.current.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        setAudioBlob(blob);
        
        // Stop all tracks
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorderRef.current.start();
      setIsRecording(true);
      setRecordingDuration(0);
      
      // Start timer
      timerRef.current = setInterval(() => {
        setRecordingDuration(prev => prev + 1);
      }, 1000);
      
    } catch (err) {
      setPermissionStatus('denied');
      if (err.name === 'NotAllowedError' || err.name === 'PermissionDeniedError') {
        setError('Microphone access denied. Please click "Start Recording" again and allow microphone access when prompted, or enable it in your browser settings.');
      } else if (err.name === 'NotFoundError') {
        setError('No microphone found. Please connect a microphone and try again.');
      } else {
        setError('Unable to access microphone. Please check your browser settings.');
      }
      console.error('Error accessing microphone:', err);
    }
  }, []);

  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    }
  }, [isRecording]);

  const autoSaveNotes = useCallback(async (notesToSave) => {
    try {
      await sessionApi.updateSession(sessionId, { notes: notesToSave });
      setSaveSnackbar({ open: true, message: '✓ Notes auto-saved' });
    } catch (err) {
      console.error('Auto-save failed:', err);
      // Don't show error to user - silent fail for auto-save
    }
  }, [sessionId]);

  const transcribeAudio = useCallback(async () => {
    if (!audioBlob) return;
    
    setIsTranscribing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio_file', audioBlob, 'recording.webm');
      
      const response = await api.post(
        `/api/v1/documentation/transcribe${sessionId ? `?session_id=${sessionId}` : ''}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );
      
      if (response.data.success) {
        const newTranscript = response.data.transcript;
        setTranscript(newTranscript);
        
        // Append to existing notes or create new
        const updatedNotes = notes
          ? `${notes}\n\n${newTranscript}`
          : newTranscript;

        setNotes(updatedNotes);

        // Notify parent component with updated notes
        if (onNotesChange) {
          onNotesChange(updatedNotes);
        }

        if (onTranscriptReady) {
          onTranscriptReady({
            transcript: newTranscript,
            confidence: response.data.confidence,
            wordCount: response.data.word_count
          });
        }

        // Auto-save notes after transcription
        if (sessionId) {
          autoSaveNotes(updatedNotes);
        }
      } else {
        setError('Transcription failed. Please try again.');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Error transcribing audio');
      console.error('Transcription error:', err);
    } finally {
      setIsTranscribing(false);
    }
  }, [audioBlob, sessionId, notes, onTranscriptReady, onNotesChange, autoSaveNotes]);

  const playAudio = useCallback(() => {
    if (audioBlob && audioRef.current) {
      const audioUrl = URL.createObjectURL(audioBlob);
      audioRef.current.src = audioUrl;
      audioRef.current.play();
      setIsPlaying(true);
    }
  }, [audioBlob]);

  const pauseAudio = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }
  }, []);

  const handleAudioEnded = useCallback(() => {
    setIsPlaying(false);
  }, []);

  const clearRecording = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.src = '';
    }
    setAudioBlob(null);
    setTranscript('');
    setRecordingDuration(0);
    setError(null);
    setIsPlaying(false);
  }, []);

  const handleNotesChange = useCallback((e) => {
    const newNotes = e.target.value;
    setNotes(newNotes);
    if (onNotesChange) {
      onNotesChange(newNotes);
    }
  }, [onNotesChange]);

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <Box sx={{ p: 2, border: '1px solid', borderColor: 'divider', borderRadius: 1, overflow: 'visible' }}>
      {/* Hidden audio element for playback */}
      <audio
        ref={audioRef}
        onEnded={handleAudioEnded}
        style={{ display: 'none' }}
      />

      <Typography variant="h6" gutterBottom>
        Audio Dictation
        <AIBadge
          message="AI-powered speech-to-text transcription. Transcripts should be reviewed and edited by clinicians before finalizing."
          sx={{ ml: 1 }}
        />
      </Typography>
      
      <Typography variant="caption" color="textSecondary" display="block" sx={{ mb: 2 }}>
        Dictate your clinical notes. Use commands like "period", "new paragraph", "comma" for punctuation.
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
          {error}
        </Alert>
      )}

      <Box sx={{ mb: 2 }}>
        {!isRecording && !audioBlob && (
          <Button
            variant="outlined"
            color="success"
            startIcon={<Mic />}
            onClick={startRecording}
          >
            Start Recording
          </Button>
        )}

        {isRecording && (
          <Box>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <CircularProgress size={20} sx={{ mr: 1, color: 'error.main' }} />
              <Typography variant="body1" color="error">
                Recording... {formatDuration(recordingDuration)}
              </Typography>
            </Box>
            <Button
              variant="outlined"
              color="error"
              startIcon={<Stop />}
              onClick={stopRecording}
            >
              Stop Recording
            </Button>
          </Box>
        )}

        {audioBlob && !transcript && (
          <Box>
            <Alert severity="success" sx={{ mb: 2 }}>
              Recording complete ({formatDuration(recordingDuration)})
            </Alert>
            <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
              <Button
                variant="outlined"
                size="small"
                color={isPlaying ? "secondary" : "primary"}
                onClick={isPlaying ? pauseAudio : playAudio}
                disabled={isTranscribing}
                startIcon={isPlaying ? <Pause /> : <PlayArrow />}
              >
                {isPlaying ? 'Pause' : 'Play'}
              </Button>
              <Button
                variant="outlined"
                size="small"
                color="error"
                onClick={clearRecording}
                disabled={isTranscribing}
                startIcon={<Delete />}
              >
                Clear
              </Button>
            </Box>
            <Button
              variant="outlined"
              color="primary"
              onClick={transcribeAudio}
              disabled={isTranscribing}
              startIcon={isTranscribing ? <CircularProgress size={16} /> : <PlayArrow />}
            >
              {isTranscribing ? 'Transcribing...' : 'Transcribe Audio'}
            </Button>
          </Box>
        )}

        {isTranscribing && (
          <Box sx={{ mt: 2 }}>
            <LinearProgress />
            <Typography variant="caption" color="textSecondary" sx={{ mt: 1 }}>
              Processing audio with medical dictation model...
            </Typography>
          </Box>
        )}
      </Box>

      {/* Editable Notes Field */}
      <Box sx={{ mt: 2 }}>
        <TextField
          fullWidth
          multiline
          rows={6}
          label="Session Notes"
          placeholder="Audio transcriptions will appear here. You can edit them freely."
          value={notes}
          onChange={handleNotesChange}
          helperText={transcript ? "✓ Latest transcription added" : "Record audio to automatically transcribe notes"}
          InputProps={{
            sx: {
              fontFamily: 'monospace',
            }
          }}
          sx={{
            '& textarea': {
              resize: 'vertical',
            }
          }}
        />
        {transcript && (
          <Box sx={{ mt: 1, display: 'flex', gap: 1 }}>
            <Button
              size="small"
              variant="outlined"
              onClick={clearRecording}
            >
              Record Another
            </Button>
          </Box>
        )}
      </Box>

      {/* Auto-save notification */}
      <Snackbar
        open={saveSnackbar.open}
        autoHideDuration={2000}
        onClose={() => setSaveSnackbar({ open: false, message: '' })}
        message={saveSnackbar.message}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
        sx={{
          '& .MuiSnackbarContent-root': {
            backgroundColor: 'success.main',
            fontSize: '0.875rem',
            minWidth: 'auto',
            padding: '8px 16px',
          }
        }}
      />
    </Box>
  );
};

export default AudioRecorder;

