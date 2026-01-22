from typing import Dict, Any, List, Optional
from datetime import datetime
import re
from dataclasses import dataclass, asdict

# Import the LangGraph agent from the demo
from demo_langgraph_agent import LangGraphAgent

@dataclass
class FormFillData:
    """Structured data extracted for form auto-fill"""
    hcp_name: str = ""
    hcp_specialty: str = ""
    interaction_type: str = "in_person"  # in_person, phone, video, email
    location: str = ""
    duration_minutes: int = 30
    products_discussed: List[str] = None
    key_topics: List[str] = None
    notes: str = ""
    sentiment: str = "neutral"
    follow_up_needed: bool = False
    follow_up_timeline: str = ""

    def __post_init__(self):
        if self.products_discussed is None:
            self.products_discussed = []
        if self.key_topics is None:
            self.key_topics = []

class InteractionService:
    """Service for processing interactions with AI tools"""

    def __init__(self):
        self.langgraph_agent = LangGraphAgent()

    async def process_with_ai(self, interaction, db) -> Dict[str, Any]:
        """Process an existing interaction with AI tools"""
        # Combine all interaction text
        interaction_text = f"{interaction.notes or ''} {interaction.summary or ''}"

        # Process with LangGraph agent
        result = self.langgraph_agent.process_interaction(interaction_text, interaction.id)

        return {
            "ai_summary": result["ai_summary"],
            "entities_extracted": result["extracted_entities"],
            "sentiment_score": int(result["sentiment_score"] * 100),  # Convert to 0-100 scale
        }

    def auto_fill_form(self, input_text: str) -> FormFillData:
        """Extract structured data from input text for form auto-fill"""

        # Process with LangGraph agent
        result = self.langgraph_agent.process_interaction(input_text)

        # Extract structured form data
        form_data = self._extract_form_data(input_text, result)

        return form_data

    def _extract_form_data(self, input_text: str, ai_result: Dict[str, Any]) -> FormFillData:
        """Extract structured form data from AI processing results"""

        form_data = FormFillData()

        # Extract HCP name
        form_data.hcp_name = self._extract_hcp_name(input_text)

        # Extract specialty
        form_data.hcp_specialty = self._extract_specialty(input_text)

        # Extract interaction type
        form_data.interaction_type = self._extract_interaction_type(input_text)

        # Extract location
        form_data.location = self._extract_location(input_text)

        # Extract duration
        form_data.duration_minutes = self._extract_duration(input_text)

        # Extract products from AI results
        entities = ai_result.get("extracted_entities", {})
        form_data.products_discussed = entities.get("products_discussed", [])

        # Extract key topics
        form_data.key_topics = entities.get("key_topics", [])

        # Set notes to original input
        form_data.notes = input_text

        # Extract sentiment
        sentiment_score = ai_result.get("sentiment_score", 0.5)
        if sentiment_score > 0.6:
            form_data.sentiment = "positive"
        elif sentiment_score < 0.4:
            form_data.sentiment = "negative"
        else:
            form_data.sentiment = "neutral"

        # Determine if follow-up is needed
        form_data.follow_up_needed = self._needs_follow_up(input_text)

        # Extract follow-up timeline
        form_data.follow_up_timeline = self._extract_follow_up_timeline(input_text)

        return form_data

    def _extract_hcp_name(self, text: str) -> str:
        """Extract HCP name from text"""
        # Look for patterns like "Dr. John Smith", "Doctor Jane Doe", etc.
        patterns = [
            r'Dr\.?\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Dr. John Smith
            r'Doctor\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Doctor Jane Doe
            r'Met with\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Met with John Smith
            r'Spoke with\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Spoke with Jane Doe
            r'Called\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',  # Called John Smith
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)

        # Fallback: look for any capitalized names
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in ['dr', 'doctor'] and i + 2 < len(words):
                return f"{words[i+1]} {words[i+2]}"

        return ""

    def _extract_specialty(self, text: str) -> str:
        """Extract medical specialty from text"""
        specialties = {
            'cardiologist': 'Cardiology',
            'cardiology': 'Cardiology',
            'oncologist': 'Oncology',
            'oncology': 'Oncology',
            'dermatologist': 'Dermatology',
            'dermatology': 'Dermatology',
            'neurologist': 'Neurology',
            'neurology': 'Neurology',
            'pediatrician': 'Pediatrics',
            'pediatrics': 'Pediatrics',
            'surgeon': 'Surgery',
            'psychiatrist': 'Psychiatry',
            'psychiatry': 'Psychiatry',
            'radiologist': 'Radiology',
            'radiology': 'Radiology',
            'endocrinologist': 'Endocrinology',
            'endocrinology': 'Endocrinology',
        }

        text_lower = text.lower()
        for keyword, specialty in specialties.items():
            if keyword in text_lower:
                return specialty

        return ""

    def _extract_interaction_type(self, text: str) -> str:
        """Extract interaction type from text"""
        text_lower = text.lower()

        if any(word in text_lower for word in ['called', 'phone', 'telephone', 'spoke on phone']):
            return 'phone'
        elif any(word in text_lower for word in ['video', 'zoom', 'teams', 'webex', 'virtual']):
            return 'video'
        elif any(word in text_lower for word in ['email', 'emailed', 'message']):
            return 'email'
        elif any(word in text_lower for word in ['met', 'meeting', 'in person', 'face to face', 'visited']):
            return 'in_person'
        else:
            return 'in_person'  # Default

    def _extract_location(self, text: str) -> str:
        """Extract location from text"""
        # Look for healthcare facility patterns
        facility_patterns = [
            r'at\s+([A-Z][a-zA-Z\s]+(?:Hospital|Clinic|Center|Medical Center|Medical Office|Practice))',
            r'(?:Hospital|Clinic|Center|Medical Center|Medical Office|Practice):\s*([A-Z][a-zA-Z\s]+)',
            r'([A-Z][a-zA-Z\s]*(?:Hospital|Clinic|Center|Medical))',
        ]

        for pattern in facility_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                # Clean up common endings
                location = re.sub(r'\s+(?:Hospital|Clinic|Center|Medical)$', '', location, flags=re.IGNORECASE)
                return location.title()

        # Look for city/state patterns
        city_pattern = r'in\s+([A-Z][a-zA-Z\s]+(?:,\s*[A-Z]{2})?)'
        match = re.search(city_pattern, text)
        if match:
            return match.group(1).strip()

        # Fallback to simple keywords
        locations = ["hospital", "clinic", "office", "conference", "virtual", "remote"]
        for loc in locations:
            if loc in text.lower():
                return loc.title()

        return "Office"  # Default

    def _extract_duration(self, text: str) -> int:
        """Extract duration in minutes from text"""
        # Look for explicit time mentions
        time_patterns = [
            r'(\d+)\s*minutes?',
            r'(\d+)\s*mins?',
            r'(\d+)\s*hours?',
            r'(\d+)\s*hrs?',
            r'(\d+):(\d+)',  # HH:MM format
            r'half\s+hour',
            r'quarter\s+hour',
        ]

        for pattern in time_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if pattern == r'half\s+hour':
                    return 30
                elif pattern == r'quarter\s+hour':
                    return 15
                elif ':' in pattern and match.groups():
                    hours, minutes = match.groups()
                    total_minutes = int(hours) * 60 + int(minutes)
                    return min(total_minutes, 480)  # Cap at 8 hours
                else:
                    duration = int(match.group(1))
                    if 'hour' in text.lower() or 'hr' in text.lower():
                        duration *= 60
                    return min(duration, 480)  # Cap at 8 hours

        # Keyword-based estimation
        text_lower = text.lower()
        if any(word in text_lower for word in ['brief', 'short', 'quick']):
            return 15
        elif any(word in text_lower for word in ['long', 'extended', 'comprehensive']):
            return 60
        elif 'lunch' in text_lower:
            return 60
        else:
            return 30  # Default

    def _needs_follow_up(self, text: str) -> bool:
        """Determine if follow-up is needed"""
        follow_up_keywords = [
            'follow up', 'follow-up', 'followup', 'next week', 'next month',
            'call back', 'schedule', 'meeting again', 'touch base',
            'check in', 'reach out', 'get back to'
        ]

        text_lower = text.lower()
        return any(keyword in text_lower for keyword in follow_up_keywords)

    def _extract_follow_up_timeline(self, text: str) -> str:
        """Extract follow-up timeline from text"""
        timeline_patterns = [
            r'follow.?up\s+in\s+(\d+)\s*(days?|weeks?|months?)',
            r'next\s+(\w+)',
            r'in\s+(\d+)\s*(days?|weeks?|months?)',
        ]

        for pattern in timeline_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) >= 2:
                    number = match.group(1)
                    unit = match.group(2)
                    return f"{number} {unit}"
                else:
                    return match.group(1)

        # Common follow-up patterns
        if 'next week' in text.lower():
            return '1 week'
        elif 'next month' in text.lower():
            return '1 month'
        elif 'tomorrow' in text.lower():
            return '1 day'
        elif 'soon' in text.lower():
            return 'within 1 week'

        return '2 weeks'  # Default