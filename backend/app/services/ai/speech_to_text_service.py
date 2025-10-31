"""
Speech-to-Text Service
Google Cloud Speech-to-Text API wrapper for medical dictation
Per AI-Tech Spec Section III
"""
from typing import Dict, Any, Optional, List
from google.cloud import speech_v1p1beta1 as speech
from google.cloud.speech_v1p1beta1 import types
from app.core.ai_core.vertex_client import VertexAIClient
from app.core.logging_core import Logger, LogAction


class SpeechToTextService(VertexAIClient):
    """
    Speech-to-Text service for medical dictation
    
    Uses Google Cloud Speech-to-Text with medical_dictation model
    Features:
    - Medical terminology recognition
    - Spoken punctuation support
    - Real-time streaming capability
    - Speech adaptation for behavioral health terms
    """
    
    def __init__(self):
        super().__init__()
        self.speech_client = speech.SpeechClient()
        
        # Behavioral health vocabulary hints for speech adaptation
        self.medical_phrases = [
            # Common therapy modalities
            "cognitive behavioral therapy",
            "dialectical behavior therapy",
            "motivational interviewing",
            "psychoeducation",
            "behavioral activation",
            
            # Common diagnoses
            "generalized anxiety disorder",
            "major depressive disorder",
            "post traumatic stress disorder",
            "bipolar disorder",
            "obsessive compulsive disorder",
            
            # Clinical terms
            "suicidal ideation",
            "homicidal ideation",
            "psychosis",
            "delusions",
            "hallucinations",
            "anhedonia",
            "affect",
            
            # Assessment tools
            "PHQ-9",
            "GAD-7",
            "PCL-5",
            "AUDIT-C"
        ]
    
    def transcribe_audio(
        self,
        audio_content: bytes,
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
        session_id: Optional[str] = None,
        enable_automatic_punctuation: bool = True,
        enable_spoken_punctuation: bool = True,
        language_code: str = "en-US"
    ) -> Dict[str, Any]:
        """
        Transcribe audio to text using medical dictation model
        
        Args:
            audio_content: Raw audio bytes
            user_id: Provider ID (for logging)
            clinic_id: Clinic ID (for logging)
            session_id: Session ID (for logging)
            enable_automatic_punctuation: Auto-add punctuation
            enable_spoken_punctuation: Recognize spoken punctuation commands
            language_code: Language code (default: en-US)
            
        Returns:
            Dictionary with transcript and metadata
        """
        try:
            self._log_ai_request(
                service="speech_to_text",
                operation="transcribe",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"session_id": session_id}
            )
            
            # Configure audio
            audio = types.RecognitionAudio(content=audio_content)
            
            # Configure recognition with medical model
            config = types.RecognitionConfig(
                encoding=types.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code=language_code,
                
                # Use medical_dictation model for healthcare terminology
                model="medical_dictation",
                use_enhanced=True,
                
                # Enable punctuation features
                enable_automatic_punctuation=enable_automatic_punctuation,
                enable_spoken_punctuation=enable_spoken_punctuation,
                
                # Speech adaptation for behavioral health terms
                speech_contexts=[
                    types.SpeechContext(phrases=self.medical_phrases)
                ],
                
                # Get word-level timestamps for future features
                enable_word_time_offsets=True
            )
            
            # Perform transcription
            response = self.speech_client.recognize(config=config, audio=audio)
            
            # Extract transcript and confidence
            if not response.results:
                return {
                    "success": False,
                    "transcript": "",
                    "confidence": 0.0,
                    "message": "No speech detected in audio"
                }
            
            # Combine all results
            transcript_parts = []
            total_confidence = 0.0
            word_count = 0
            
            for result in response.results:
                alternative = result.alternatives[0]
                transcript_parts.append(alternative.transcript)
                total_confidence += alternative.confidence
                word_count += len(alternative.words) if alternative.words else 0
            
            full_transcript = " ".join(transcript_parts)
            avg_confidence = total_confidence / len(response.results) if response.results else 0.0
            
            result_data = {
                "success": True,
                "transcript": full_transcript,
                "confidence": avg_confidence,
                "word_count": word_count,
                "audio_duration_seconds": None  # Could be calculated from timestamps
            }
            
            self._log_ai_response(
                service="speech_to_text",
                operation="transcribe",
                success=True,
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={
                    "session_id": session_id,
                    "word_count": word_count,
                    "confidence": avg_confidence
                }
            )
            
            # Log for HIPAA compliance - audio was processed
            Logger.log(
                action=LogAction.SDH_DATA_ACCESSED,
                user_id=user_id,
                clinic_id=clinic_id,
                resource_type="audio_transcription",
                resource_id=session_id,
                details={
                    "operation": "transcribe",
                    "word_count": word_count,
                    "audio_stored": False  # Audio NOT stored per security requirements
                }
            )
            
            return result_data
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="transcribe_audio",
                context={
                    "session_id": session_id,
                    "user_id": user_id,
                    "clinic_id": clinic_id
                }
            )
    
    def transcribe_streaming(
        self,
        audio_generator,
        user_id: Optional[str] = None,
        clinic_id: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Streaming transcription for real-time feedback
        
        Args:
            audio_generator: Generator yielding audio chunks
            user_id: Provider ID
            clinic_id: Clinic ID
            session_id: Session ID
            
        Returns:
            Dictionary with final transcript and interim results
        """
        try:
            self._log_ai_request(
                service="speech_to_text",
                operation="transcribe_streaming",
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"session_id": session_id}
            )
            
            # Streaming configuration
            config = types.RecognitionConfig(
                encoding=types.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code="en-US",
                model="medical_dictation",
                use_enhanced=True,
                enable_automatic_punctuation=True,
                enable_spoken_punctuation=True,
                speech_contexts=[types.SpeechContext(phrases=self.medical_phrases)]
            )
            
            streaming_config = types.StreamingRecognitionConfig(
                config=config,
                interim_results=True  # Get interim results for real-time display
            )
            
            # Create streaming request generator
            def request_generator():
                yield types.StreamingRecognizeRequest(
                    streaming_config=streaming_config
                )
                for audio_chunk in audio_generator:
                    yield types.StreamingRecognizeRequest(audio_content=audio_chunk)
            
            # Perform streaming recognition
            responses = self.speech_client.streaming_recognize(request_generator())
            
            # Collect results
            final_transcript = ""
            interim_transcripts = []
            
            for response in responses:
                for result in response.results:
                    transcript = result.alternatives[0].transcript
                    
                    if result.is_final:
                        final_transcript += transcript + " "
                    else:
                        interim_transcripts.append(transcript)
            
            result_data = {
                "success": True,
                "final_transcript": final_transcript.strip(),
                "interim_count": len(interim_transcripts)
            }
            
            self._log_ai_response(
                service="speech_to_text",
                operation="transcribe_streaming",
                success=True,
                user_id=user_id,
                clinic_id=clinic_id,
                metadata={"session_id": session_id}
            )
            
            return result_data
            
        except Exception as e:
            return self._handle_vertex_error(
                error=e,
                operation="transcribe_streaming",
                context={"session_id": session_id}
            )
    
    def add_custom_vocabulary(self, phrases: List[str]):
        """
        Add custom vocabulary for speech adaptation
        
        Args:
            phrases: List of additional medical/clinical phrases
        """
        self.medical_phrases.extend(phrases)

