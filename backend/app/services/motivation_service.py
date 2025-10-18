"""
Motivation service for generating personalized motivational messages.
"""
import random
import uuid
from typing import List, Dict, Optional
from datetime import datetime

from ..core.logging import LoggerMixin
from ..core.exceptions import ValidationError


class MotivationService(LoggerMixin):
    """Service for generating motivational messages."""
    
    def __init__(self):
        """Initialize the motivation service."""
        self.motivational_phrases = {
            "general": [
                "Never give up, {name}! You've got this!",
                "Keep pushing forward, {name}! Success is just around the corner!",
                "Believe in yourself, {name}! You're capable of amazing things!",
                "Every step forward is progress, {name}! Keep going!",
                "You're stronger than you think, {name}! Don't stop now!",
                "Champions are made through hard work, {name}! Keep grinding!",
                "Your potential is limitless, {name}! Keep reaching for the stars!",
                "Every challenge is an opportunity, {name}! Embrace it!",
                "You're writing your success story, {name}! Make it epic!",
                "The best is yet to come, {name}! Stay focused!"
            ],
            "fitness": [
                "Sweat today, smile tomorrow, {name}! You're building a better you!",
                "Every rep counts, {name}! You're getting stronger!",
                "Pain is temporary, but pride is forever, {name}!",
                "Your body can do it, {name}! Your mind just needs to believe!",
                "Stronger than yesterday, {name}! Keep crushing it!"
            ],
            "career": [
                "Your career is your story, {name}! Make it legendary!",
                "Every expert was once a beginner, {name}! Keep learning!",
                "Success is the sum of small efforts, {name}! Keep building!",
                "Your network is your net worth, {name}! Keep connecting!",
                "Innovation distinguishes leaders, {name}! Keep innovating!"
            ],
            "personal": [
                "You are enough, {name}! Believe in your worth!",
                "Your journey is unique, {name}! Embrace your path!",
                "Self-care isn't selfish, {name}! You deserve it!",
                "Your mental health matters, {name}! Take care of yourself!",
                "You're growing every day, {name}! Celebrate your progress!"
            ]
        }
        
        self.intensity_modifiers = {
            1: ["You can do this", "Take it one step at a time"],
            2: ["Keep going", "You're making progress"],
            3: ["Stay focused", "You're on the right track"],
            4: ["Push through", "You're stronger than you know"],
            5: ["Give it your all", "You've got this"],
            6: ["Crush your goals", "You're unstoppable"],
            7: ["Dominate today", "You're a force to be reckoned with"],
            8: ["Conquer everything", "You're a champion"],
            9: ["Destroy all obstacles", "You're legendary"],
            10: ["Be unstoppable", "You're a superhero"]
        }
    
    def generate_motivation(
        self,
        name: str,
        category: Optional[str] = None,
        intensity: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Generate a personalized motivational message.
        
        Args:
            name: The person's name
            category: Optional category for the message
            intensity: Optional intensity level (1-10)
            
        Returns:
            Dictionary containing the motivational message and metadata
        """
        try:
            # Validate inputs
            if not name or not name.strip():
                raise ValidationError("Name cannot be empty")
            
            # Clean the name
            clean_name = name.strip().title()
            
            # Select category
            if not category or category not in self.motivational_phrases:
                category = "general"
            
            # Select intensity
            if intensity is None:
                intensity = random.randint(5, 8)  # Default to moderate-high intensity
            
            # Get base message
            base_phrases = self.motivational_phrases[category]
            base_message = random.choice(base_phrases)
            
            # Apply intensity modifier
            if intensity in self.intensity_modifiers:
                modifier = random.choice(self.intensity_modifiers[intensity])
                if intensity >= 7:
                    # High intensity - add exclamation and energy
                    base_message = f"{modifier.upper()}! {base_message}"
                else:
                    # Moderate intensity - gentle addition
                    base_message = f"{modifier}, {base_message}"
            
            # Format the message
            formatted_message = base_message.format(name=clean_name)
            
            # Generate response
            response = {
                "message": formatted_message,
                "name": clean_name,
                "timestamp": datetime.utcnow(),
                "message_id": f"msg_{uuid.uuid4().hex[:12]}",
                "category": category,
                "intensity": intensity,
                "metadata": {
                    "generated_at": datetime.utcnow().isoformat(),
                    "service_version": "1.0.0"
                }
            }
            
            self.log_info(
                "Generated motivational message",
                name=clean_name,
                category=category,
                intensity=intensity,
                message_id=response["message_id"]
            )
            
            return response
            
        except Exception as e:
            self.log_error(
                "Failed to generate motivational message",
                error=str(e),
                name=name,
                category=category,
                intensity=intensity
            )
            raise
    
    def get_available_categories(self) -> List[str]:
        """Get list of available motivation categories."""
        return list(self.motivational_phrases.keys())
    
    def get_random_quote(self, name: str) -> str:
        """Get a random motivational quote for the given name."""
        all_phrases = []
        for category_phrases in self.motivational_phrases.values():
            all_phrases.extend(category_phrases)
        
        quote = random.choice(all_phrases)
        return quote.format(name=name.title())
    
    def get_category_stats(self) -> Dict[str, int]:
        """Get statistics about available phrases per category."""
        return {
            category: len(phrases) 
            for category, phrases in self.motivational_phrases.items()
        }
