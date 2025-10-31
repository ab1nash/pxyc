import React, { useState, useRef, useCallback } from 'react';
import {
  Box,
  Button,
  Typography,
  CircularProgress,
  Alert,
  LinearProgress,
  Chip,
} from '@mui/material';
import {
  Mic,
  Stop,
  PlayArrow,
  Delete,
} from '@mui/icons-material';
import api from '../services/api';

const AudioRecorder = ({ sessionId, clinicId, onTranscriptReady }) => {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [transcript, setTranscript] = useState('');
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [error, setError] = useState(null);
  const [recordingDuration, setRecordingDuration] = useState(0);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);

  const startRecording = useCallback(async () => {
    try {
      setError(null);
      
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          channelCount: 1,
          sampleRate: 16000,
          echoCancellation: true,
          noiseSuppression: true
        } 
      });
      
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
      setError('Microphone access denied. Please enable microphone permissions.');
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

  const transcribeAudio = useCallback(async () => {
    if (!audioBlob) return;
    
    setIsTranscribing(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('audio_file', audioBlob, 'recording.webm');
      
      const response = await api.post(
        `/documentation/transcribe?session_id=${sessionId}&clinic_id=${clinicId}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );
      
      if (response.data.success) {
        setTranscript(response.data.transcript);
        
        // Notify parent component
        if (onTranscriptReady) {
          onTranscriptReady({
            transcript: response.data.transcript,
            confidence: response.data.confidence,
            wordCount: response.data.word_count
          });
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
  }, [audioBlob, sessionId, clinicId, onTranscriptReady]);

  const clearRecording = useCallback(() => {
    setAudioBlob(null);
    setTranscript('');
    setRecordingDuration(0);
    setError(null);
  }, []);

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <Box sx={{ p: 2, border: '1px solid', borderColor: 'divider', borderRadius: 1 }}>
      <Typography variant="h6" gutterBottom>
        Audio Dictation
        <Chip 
          label="AI-Assisted" 
          size="small" 
          color="primary" 
          sx={{ ml: 1, fontSize: '0.7rem' }}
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
            variant="contained"
            color="error"
            startIcon={<Mic />}
            onClick={startRecording}
            fullWidth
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
              variant="contained"
              color="primary"
              startIcon={<Stop />}
              onClick={stopRecording}
              fullWidth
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
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Button
                variant="contained"
                color="primary"
                onClick={transcribeAudio}
                disabled={isTranscribing}
                startIcon={isTranscribing ? <CircularProgress size={16} /> : <PlayArrow />}
                fullWidth
              >
                {isTranscribing ? 'Transcribing...' : 'Transcribe Audio'}
              </Button>
              <Button
                variant="outlined"
                color="error"
                onClick={clearRecording}
                disabled={isTranscribing}
                startIcon={<Delete />}
              >
                Clear
              </Button>
            </Box>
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

      {transcript && (
        <Box sx={{ mt: 2, p: 2, bgcolor: 'background.paper', borderRadius: 1, border: '1px solid', borderColor: 'divider' }}>
          <Typography variant="subtitle2" color="primary" gutterBottom>
            Transcript (AI-Generated)
          </Typography>
          <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
            {transcript}
          </Typography>
          <Box sx={{ mt: 2, display: 'flex', gap: 1 }}>
            <Button
              size="small"
              variant="outlined"
              onClick={clearRecording}
            >
              Record Again
            </Button>
          </Box>
        </Box>
      )}
    </Box>
  );
};

export default AudioRecorder;

