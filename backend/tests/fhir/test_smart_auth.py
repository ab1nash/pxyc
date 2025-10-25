"""
Tests for SMART on FHIR Backend Services Authentication
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from app.fhir.auth.smart_auth import SMARTAuthClient, get_payer_auth_client


class TestSMARTAuthClient:
    """Test OAuth 2.0 Client Credentials flow"""
    
    @patch('app.fhir.auth.smart_auth.requests.post')
    def test_acquire_token_success(self, mock_post):
        """Test successful token acquisition"""
        # Arrange
        mock_response = Mock()
        mock_response.json.return_value = {
            'access_token': 'test_token_12345',
            'token_type': 'bearer',
            'expires_in': 3600
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        client = SMARTAuthClient(
            payer_auth_url='https://test.com/oauth/token',
            client_id='test_client',
            client_secret='test_secret'
        )
        
        # Act
        token = client.get_access_token()
        
        # Assert
        assert token == 'test_token_12345'
        assert client.access_token == 'test_token_12345'
        assert client.token_expiry is not None
        
        # Verify API call
        mock_post.assert_called_once()
        call_kwargs = mock_post.call_args[1]
        assert call_kwargs['data']['grant_type'] == 'client_credentials'
        assert call_kwargs['data']['client_id'] == 'test_client'
        assert call_kwargs['data']['client_secret'] == 'test_secret'
    
    @patch('app.fhir.auth.smart_auth.requests.post')
    def test_token_caching(self, mock_post):
        """Test that valid tokens are reused without re-authentication"""
        # Arrange
        mock_response = Mock()
        mock_response.json.return_value = {
            'access_token': 'cached_token',
            'expires_in': 3600
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        client = SMARTAuthClient(
            payer_auth_url='https://test.com/oauth/token',
            client_id='test_client',
            client_secret='test_secret'
        )
        
        # Act - Get token twice
        token1 = client.get_access_token()
        token2 = client.get_access_token()
        
        # Assert
        assert token1 == token2
        mock_post.assert_called_once()  # Should only call once
    
    @patch('app.fhir.auth.smart_auth.requests.post')
    def test_token_refresh_on_expiry(self, mock_post):
        """Test token refresh when expired"""
        # Arrange
        mock_response1 = Mock()
        mock_response1.json.return_value = {
            'access_token': 'old_token',
            'expires_in': 1  # Expires in 1 second
        }
        mock_response1.raise_for_status = Mock()
        
        mock_response2 = Mock()
        mock_response2.json.return_value = {
            'access_token': 'new_token',
            'expires_in': 3600
        }
        mock_response2.raise_for_status = Mock()
        
        mock_post.side_effect = [mock_response1, mock_response2]
        
        client = SMARTAuthClient(
            payer_auth_url='https://test.com/oauth/token',
            client_id='test_client',
            client_secret='test_secret'
        )
        
        # Act
        token1 = client.get_access_token()
        
        # Force token expiry
        client.token_expiry = datetime.now() - timedelta(seconds=1)
        
        token2 = client.get_access_token()
        
        # Assert
        assert token1 == 'old_token'
        assert token2 == 'new_token'
        assert mock_post.call_count == 2
    
    def test_get_headers(self):
        """Test HTTP header generation"""
        client = SMARTAuthClient(
            payer_auth_url='https://test.com/oauth/token',
            client_id='test_client',
            client_secret='test_secret'
        )
        client.access_token = 'test_token'
        client.token_expiry = datetime.now() + timedelta(hours=1)
        
        headers = client.get_headers()
        
        assert headers['Authorization'] == 'Bearer test_token'
        assert headers['Content-Type'] == 'application/fhir+json'
        assert headers['Accept'] == 'application/fhir+json'
    
    @patch('app.fhir.auth.smart_auth.requests.post')
    def test_auth_failure_raises_error(self, mock_post):
        """Test authentication failure handling"""
        # Arrange
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("401 Unauthorized")
        mock_post.return_value = mock_response
        
        client = SMARTAuthClient(
            payer_auth_url='https://test.com/oauth/token',
            client_id='bad_client',
            client_secret='bad_secret'
        )
        
        # Act & Assert
        with pytest.raises(Exception):
            client.get_access_token()


class TestPayerAuthFactory:
    """Test payer-specific auth client factory"""
    
    @patch.dict('os.environ', {
        'PAYER_TEST_AUTH_URL': 'https://test-payer.com/oauth/token',
        'PAYER_TEST_CLIENT_ID': 'payer_client',
        'PAYER_TEST_CLIENT_SECRET': 'payer_secret'
    })
    def test_get_payer_auth_client_from_env(self):
        """Test loading payer credentials from environment"""
        client = get_payer_auth_client('test')
        
        assert client.auth_url == 'https://test-payer.com/oauth/token'
        assert client.client_id == 'payer_client'
        assert client.client_secret == 'payer_secret'
    
    @patch.dict('os.environ', {}, clear=True)
    def test_missing_credentials_returns_none(self):
        """Test returns None when payer credentials not configured"""
        client = get_payer_auth_client('unconfigured_payer')
        assert client is None, "Should return None for unconfigured payer"
    
    @patch.dict('os.environ', {
        'PAYER_TEST_AUTH_URL': 'https://test.com/oauth',
        'PAYER_TEST_CLIENT_ID': 'test_id',
        # Missing CLIENT_SECRET
    })
    def test_partial_credentials_raises_error(self):
        """Test error when some credentials are missing"""
        with pytest.raises(ValueError) as exc_info:
            get_payer_auth_client('test')
        
        assert 'Missing payer credentials' in str(exc_info.value)

