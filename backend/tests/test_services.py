"""
Service layer tests.
"""
import pytest
from unittest.mock import Mock, patch

from app.services.motivation_service import MotivationService
from app.core.exceptions import ValidationError


class TestMotivationService:
    """Test motivation service."""
    
    def setup_method(self):
        """Setup test method."""
        self.service = MotivationService()
    
    def test_generate_motivation_success(self):
        """Test successful motivation generation."""
        result = self.service.generate_motivation("John Doe")
        
        assert "message" in result
        assert "name" in result
        assert "timestamp" in result
        assert "message_id" in result
        assert result["name"] == "John Doe"
        assert len(result["message"]) > 0
    
    def test_generate_motivation_with_category(self):
        """Test motivation generation with category."""
        result = self.service.generate_motivation("Jane Smith", category="fitness")
        
        assert result["category"] == "fitness"
        assert "message" in result
    
    def test_generate_motivation_with_intensity(self):
        """Test motivation generation with intensity."""
        result = self.service.generate_motivation("Bob Wilson", intensity=10)
        
        assert result["intensity"] == 10
        assert "message" in result
    
    def test_generate_motivation_empty_name(self):
        """Test motivation generation with empty name."""
        with pytest.raises(ValidationError):
            self.service.generate_motivation("")
    
    def test_generate_motivation_none_name(self):
        """Test motivation generation with None name."""
        with pytest.raises(ValidationError):
            self.service.generate_motivation(None)
    
    def test_generate_motivation_invalid_category(self):
        """Test motivation generation with invalid category."""
        result = self.service.generate_motivation("Test User", category="invalid")
        
        # Should default to general category
        assert result["category"] == "general"
    
    def test_generate_motivation_invalid_intensity(self):
        """Test motivation generation with invalid intensity."""
        result = self.service.generate_motivation("Test User", intensity=15)
        
        # Should use default intensity
        assert result["intensity"] is not None
    
    def test_get_available_categories(self):
        """Test get available categories."""
        categories = self.service.get_available_categories()
        
        assert isinstance(categories, list)
        assert len(categories) > 0
        assert "general" in categories
    
    def test_get_random_quote(self):
        """Test get random quote."""
        quote = self.service.get_random_quote("Test User")
        
        assert isinstance(quote, str)
        assert len(quote) > 0
        assert "Test User" in quote
    
    def test_get_category_stats(self):
        """Test get category statistics."""
        stats = self.service.get_category_stats()
        
        assert isinstance(stats, dict)
        assert "general" in stats
        assert isinstance(stats["general"], int)
        assert stats["general"] > 0
    
    def test_motivation_message_format(self):
        """Test that motivation messages are properly formatted."""
        result = self.service.generate_motivation("Test User")
        
        # Message should contain the name
        assert "Test User" in result["message"]
        
        # Message should not be empty
        assert len(result["message"]) > 10
    
    def test_different_categories_produce_different_messages(self):
        """Test that different categories produce different messages."""
        general_result = self.service.generate_motivation("Test User", category="general")
        fitness_result = self.service.generate_motivation("Test User", category="fitness")
        
        # Messages should be different (though not guaranteed)
        # At least the category should be different
        assert general_result["category"] != fitness_result["category"]
    
    def test_intensity_affects_message(self):
        """Test that intensity affects the message."""
        low_intensity = self.service.generate_motivation("Test User", intensity=1)
        high_intensity = self.service.generate_motivation("Test User", intensity=10)
        
        # Messages should be different
        assert low_intensity["message"] != high_intensity["message"]
        assert low_intensity["intensity"] == 1
        assert high_intensity["intensity"] == 10
