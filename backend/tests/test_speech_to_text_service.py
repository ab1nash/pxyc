"""
Tests for Speech-to-Text Service
Following TDD approach with mocked Google Cloud API
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.ai.speech_to_text_service import SpeechToTextService


class TestSpeechToTextService:
    """Test Speech-to-Text Service"""
    
    @pytest.fixture
    def mock_speech_client(self):
        """Mock Google Cloud Speech client"""
        with patch('app.services.ai.speech_to_text_service.speech.SpeechClient') as mock:
            yield mock
    
    @pytest.fixture
    def speech_service(self, mock_speech_client):
        """Create Speech-to-Text service with mocked client"""
        with patch('app.core.ai_core.vertex_client.aiplatform'):
            service = SpeechToTextService()
            return service
    
    def test_service_initialization(self, speech_service):
        """Test service initializes correctly"""
        assert speech_service is not None
        assert len(speech_service.medical_phrases) > 0
        assert "cognitive behavioral therapy" in speech_service.medical_phrases
        assert "GAD-7" in speech_service.medical_phrases
    
    def test_transcribe_audio_success(self, speech_service):
        """Test successful audio transcription"""
        # Mock response
        mock_result = Mock()
        mock_alternative = Mock()
        mock_alternative.transcript = "Patient reports feeling anxious and depressed."
        mock_alternative.confidence = 0.95
        mock_alternative.words = [Mock() for _ in range(7)]  # 7 words
        mock_result.alternatives = [mock_alternative]
        
        mock_response = Mock()
        mock_response.results = [mock_result]
        
        speech_service.speech_client.recognize = Mock(return_value=mock_response)
        
        # Test transcription
        audio_data = b"fake_audio_content"
        result = speech_service.transcribe_audio(
            audio_content=audio_data,
            user_id="provider_123",
            clinic_id="clinic_abc",
            session_id="session_456"
        )
        
        assert result["success"] is True
        assert result["transcript"] == "Patient reports feeling anxious and depressed."
        assert result["confidence"] == 0.95
        assert result["word_count"] == 7
    
    def test_transcribe_audio_no_speech_detected(self, speech_service):
        """Test handling of empty audio (no speech)"""
        # Mock empty response
        mock_response = Mock()
        mock_response.results = []
        
        speech_service.speech_client.recognize = Mock(return_value=mock_response)
        
        audio_data = b"silent_audio"
        result = speech_service.transcribe_audio(
            audio_content=audio_data,
            session_id="session_789"
        )
        
        assert result["success"] is False
        assert result["transcript"] == ""
        assert "No speech detected" in result["message"]
    
    def test_transcribe_audio_multiple_results(self, speech_service):
        """Test transcription with multiple result segments"""
        # Mock multiple results (long audio broken into segments)
        mock_result1 = Mock()
        mock_alt1 = Mock()
        mock_alt1.transcript = "Patient reports anxiety symptoms."
        mock_alt1.confidence = 0.93
        mock_alt1.words = [Mock() for _ in range(4)]
        mock_result1.alternatives = [mock_alt1]
        
        mock_result2 = Mock()
        mock_alt2 = Mock()
        mock_alt2.transcript = "Started cognitive behavioral therapy."
        mock_alt2.confidence = 0.97
        mock_alt2.words = [Mock() for _ in range(4)]
        mock_result2.alternatives = [mock_alt2]
        
        mock_response = Mock()
        mock_response.results = [mock_result1, mock_result2]
        
        speech_service.speech_client.recognize = Mock(return_value=mock_response)
        
        result = speech_service.transcribe_audio(
            audio_content=b"audio",
            session_id="session_101"
        )
        
        assert result["success"] is True
        assert "anxiety symptoms" in result["transcript"]
        assert "cognitive behavioral therapy" in result["transcript"]
        assert result["word_count"] == 8
        assert 0.93 <= result["confidence"] <= 0.97  # Average of both
    
    def test_transcribe_audio_with_medical_terminology(self, speech_service):
        """Test transcription with medical terms"""
        mock_result = Mock()
        mock_alt = Mock()
        mock_alt.transcript = "Patient diagnosed with generalized anxiety disorder per GAD-7 score."
        mock_alt.confidence = 0.94
        mock_alt.words = [Mock() for _ in range(10)]
        mock_result.alternatives = [mock_alt]
        
        mock_response = Mock()
        mock_response.results = [mock_result]
        
        speech_service.speech_client.recognize = Mock(return_value=mock_response)
        
        result = speech_service.transcribe_audio(
            audio_content=b"audio",
            session_id="session_202"
        )
        
        assert result["success"] is True
        assert "generalized anxiety disorder" in result["transcript"]
        assert "GAD-7" in result["transcript"]
    
    def test_transcribe_audio_error_handling(self, speech_service):
        """Test error handling when API fails"""
        from google.api_core import exceptions as gcp_exceptions
        
        # Mock API error
        speech_service.speech_client.recognize = Mock(
            side_effect=gcp_exceptions.DeadlineExceeded("Timeout")
        )
        
        result = speech_service.transcribe_audio(
            audio_content=b"audio",
            session_id="session_303"
        )
        
        assert result["success"] is False
        assert "error" in result
        assert result["error"] == "Timeout"
    
    def test_add_custom_vocabulary(self, speech_service):
        """Test adding custom vocabulary"""
        initial_count = len(speech_service.medical_phrases)
        
        custom_phrases = [
            "exposure and response prevention",
            "acceptance and commitment therapy",
            "eye movement desensitization"
        ]
        
        speech_service.add_custom_vocabulary(custom_phrases)
        
        assert len(speech_service.medical_phrases) == initial_count + 3
        assert "acceptance and commitment therapy" in speech_service.medical_phrases
    
    def test_transcribe_with_punctuation_commands(self, speech_service):
        """Test transcription with spoken punctuation"""
        mock_result = Mock()
        mock_alt = Mock()
        # Simulating what the API would return with spoken punctuation
        mock_alt.transcript = "Chief Complaint: Patient reports anxiety. New paragraph. Started therapy last week."
        mock_alt.confidence = 0.92
        mock_alt.words = [Mock() for _ in range(12)]
        mock_result.alternatives = [mock_alt]
        
        mock_response = Mock()
        mock_response.results = [mock_result]
        
        speech_service.speech_client.recognize = Mock(return_value=mock_response)
        
        result = speech_service.transcribe_audio(
            audio_content=b"audio",
            enable_spoken_punctuation=True
        )
        
        assert result["success"] is True
        assert "Chief Complaint:" in result["transcript"]
        assert "." in result["transcript"]


class TestSpeechToTextStreaming:
    """Test streaming transcription"""
    
    @pytest.fixture
    def speech_service(self):
        """Create service with mocked dependencies"""
        with patch('app.core.ai_core.vertex_client.aiplatform'):
            with patch('app.services.ai.speech_to_text_service.speech.SpeechClient'):
                service = SpeechToTextService()
                return service
    
    def test_streaming_transcription(self, speech_service):
        """Test streaming transcription"""
        # Mock streaming response
        mock_result_interim = Mock()
        mock_result_interim.is_final = False
        mock_alt_interim = Mock()
        mock_alt_interim.transcript = "Patient reports"
        mock_result_interim.alternatives = [mock_alt_interim]
        
        mock_result_final = Mock()
        mock_result_final.is_final = True
        mock_alt_final = Mock()
        mock_alt_final.transcript = "Patient reports feeling anxious."
        mock_result_final.alternatives = [mock_alt_final]
        
        mock_response1 = Mock()
        mock_response1.results = [mock_result_interim]
        
        mock_response2 = Mock()
        mock_response2.results = [mock_result_final]
        
        speech_service.speech_client.streaming_recognize = Mock(
            return_value=[mock_response1, mock_response2]
        )
        
        # Create mock audio generator
        def audio_gen():
            yield b"chunk1"
            yield b"chunk2"
        
        result = speech_service.transcribe_streaming(
            audio_generator=audio_gen(),
            session_id="session_streaming_1"
        )
        
        assert result["success"] is True
        assert "feeling anxious" in result["final_transcript"]
        assert result["interim_count"] >= 1


class TestSpeechToTextIntegration:
    """Integration tests for Speech-to-Text"""
    
    @pytest.mark.skip(reason="Requires actual GCP credentials and API access")
    def test_real_transcription(self):
        """
        Real API test (skip in CI/CD)
        Requires: GOOGLE_APPLICATION_CREDENTIALS set
        """
        service = SpeechToTextService()
        
        # Would need actual audio file
        # with open("test_audio.wav", "rb") as f:
        #     audio_content = f.read()
        
        # result = service.transcribe_audio(audio_content)
        # assert result["success"] is True
        pass

