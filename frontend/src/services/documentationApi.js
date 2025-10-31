/**
 * Documentation Engine API Service
 * Handles audio transcription and clinical note composition
 */
import api from './api';

/**
 * Transcribe audio to text
 * @param {File} audioFile - Audio file blob
 * @param {string} sessionId - Session ID
 * @param {string} clinicId - Clinic ID
 * @returns {Promise} Transcription result
 */
export const transcribeAudio = async (audioFile, sessionId, clinicId) => {
  const formData = new FormData();
  formData.append('audio_file', audioFile);

  const response = await api.post(
    `/documentation/transcribe?session_id=${sessionId}&clinic_id=${clinicId}`,
    formData,
    {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    }
  );

  return response.data;
};

/**
 * Compose a complete clinical note
 * @param {Object} compositeNote - Complete composite note data
 * @returns {Promise} Composed note with validation
 */
export const composeClinicalNote = async (compositeNote) => {
  const response = await api.post('/documentation/compose-note', compositeNote);
  return response.data;
};

/**
 * Validate a clinical note
 * @param {Object} compositeNote - Clinical note to validate
 * @returns {Promise} Validation result
 */
export const validateClinicalNote = async (compositeNote) => {
  const response = await api.post('/documentation/validate-note', compositeNote);
  return response.data;
};

/**
 * Get AI-ready features from a session
 * @param {string} sessionId - Session ID
 * @returns {Promise} Feature extraction result
 */
export const getSessionFeatures = async (sessionId) => {
  const response = await api.get(`/documentation/session/${sessionId}/features`);
  return response.data;
};

export default {
  transcribeAudio,
  composeClinicalNote,
  validateClinicalNote,
  getSessionFeatures,
};

