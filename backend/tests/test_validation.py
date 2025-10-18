"""
Validation tests.
"""
import pytest
from pydantic import ValidationError

from app.core.validation import (
    SecureNameRequest,
    SecureMotivationRequest,
    sanitize_input,
    detect_sql_injection,
    detect_xss,
    validate_file_upload
)


class TestSecureNameRequest:
    """Test secure name request validation."""
    
    def test_valid_name(self):
        """Test valid name."""
        request = SecureNameRequest(name="John Doe")
        assert request.name == "John Doe"
    
    def test_name_with_hyphen(self):
        """Test name with hyphen."""
        request = SecureNameRequest(name="Mary-Jane Smith")
        assert request.name == "Mary-Jane Smith"
    
    def test_name_with_apostrophe(self):
        """Test name with apostrophe."""
        request = SecureNameRequest(name="O'Connor")
        assert request.name == "O'Connor"
    
    def test_empty_name(self):
        """Test empty name."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="")
    
    def test_whitespace_only_name(self):
        """Test whitespace only name."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="   ")
    
    def test_name_with_numbers(self):
        """Test name with numbers."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="John123")
    
    def test_name_with_special_characters(self):
        """Test name with special characters."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="John@Doe")
    
    def test_name_too_long(self):
        """Test name that's too long."""
        long_name = "A" * 101
        with pytest.raises(ValidationError):
            SecureNameRequest(name=long_name)
    
    def test_xss_attempt(self):
        """Test XSS attempt in name."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="<script>alert('xss')</script>")
    
    def test_sql_injection_attempt(self):
        """Test SQL injection attempt in name."""
        with pytest.raises(ValidationError):
            SecureNameRequest(name="'; DROP TABLE users; --")


class TestSecureMotivationRequest:
    """Test secure motivation request validation."""
    
    def test_valid_request(self):
        """Test valid motivation request."""
        request = SecureMotivationRequest(
            name="John Doe",
            category="fitness",
            intensity=8
        )
        assert request.name == "John Doe"
        assert request.category == "fitness"
        assert request.intensity == 8
    
    def test_invalid_category(self):
        """Test invalid category."""
        with pytest.raises(ValidationError):
            SecureMotivationRequest(
                name="John Doe",
                category="invalid_category"
            )
    
    def test_intensity_too_low(self):
        """Test intensity too low."""
        with pytest.raises(ValidationError):
            SecureMotivationRequest(
                name="John Doe",
                intensity=0
            )
    
    def test_intensity_too_high(self):
        """Test intensity too high."""
        with pytest.raises(ValidationError):
            SecureMotivationRequest(
                name="John Doe",
                intensity=11
            )


class TestSanitization:
    """Test input sanitization."""
    
    def test_sanitize_normal_input(self):
        """Test sanitizing normal input."""
        result = sanitize_input("John Doe")
        assert result == "John Doe"
    
    def test_sanitize_html_tags(self):
        """Test sanitizing HTML tags."""
        result = sanitize_input("<script>alert('xss')</script>")
        assert "<" not in result
        assert ">" not in result
    
    def test_sanitize_quotes(self):
        """Test sanitizing quotes."""
        result = sanitize_input('John "Doe"')
        assert '"' not in result
    
    def test_sanitize_empty_input(self):
        """Test sanitizing empty input."""
        result = sanitize_input("")
        assert result == ""
    
    def test_sanitize_whitespace(self):
        """Test sanitizing whitespace."""
        result = sanitize_input("  John Doe  ")
        assert result == "John Doe"


class TestSecurityDetection:
    """Test security detection functions."""
    
    def test_detect_sql_injection_union(self):
        """Test detecting UNION SQL injection."""
        assert detect_sql_injection("' UNION SELECT * FROM users --")
    
    def test_detect_sql_injection_drop(self):
        """Test detecting DROP SQL injection."""
        assert detect_sql_injection("'; DROP TABLE users; --")
    
    def test_detect_sql_injection_normal(self):
        """Test normal input doesn't trigger SQL injection detection."""
        assert not detect_sql_injection("John Doe")
    
    def test_detect_xss_script(self):
        """Test detecting script XSS."""
        assert detect_xss("<script>alert('xss')</script>")
    
    def test_detect_xss_javascript(self):
        """Test detecting javascript XSS."""
        assert detect_xss("javascript:alert('xss')")
    
    def test_detect_xss_onclick(self):
        """Test detecting onclick XSS."""
        assert detect_xss("<img onclick='alert(1)'>")
    
    def test_detect_xss_normal(self):
        """Test normal input doesn't trigger XSS detection."""
        assert not detect_xss("John Doe")


class TestFileValidation:
    """Test file upload validation."""
    
    def test_validate_valid_image(self):
        """Test validating valid image."""
        assert validate_file_upload("test.jpg", "image/jpeg", 1024)
    
    def test_validate_invalid_type(self):
        """Test validating invalid file type."""
        assert not validate_file_upload("test.exe", "application/x-executable", 1024)
    
    def test_validate_invalid_extension(self):
        """Test validating invalid file extension."""
        assert not validate_file_upload("test.exe", "image/jpeg", 1024)
    
    def test_validate_file_too_large(self):
        """Test validating file that's too large."""
        assert not validate_file_upload("test.jpg", "image/jpeg", 2 * 1024 * 1024)
    
    def test_validate_valid_text_file(self):
        """Test validating valid text file."""
        assert validate_file_upload("test.txt", "text/plain", 1024)
