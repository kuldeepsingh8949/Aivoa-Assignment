from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import asdict

from app.services.interaction_service import InteractionService, FormFillData

router = APIRouter()

# Pydantic schemas
class FormFillRequest(BaseModel):
    """Request model for AI form auto-fill"""
    input_text: str = Field(..., description="The text input containing interaction details")
    user_id: Optional[str] = Field(None, description="Optional user identifier")

class FormFillResponse(BaseModel):
    """Response model for AI form auto-fill"""
    success: bool
    form_data: Dict[str, Any]
    confidence_score: float
    extracted_entities: Dict[str, Any]
    processing_time_ms: int
    timestamp: datetime

class FormDataSchema(BaseModel):
    """Schema for the extracted form data"""
    hcp_name: str
    hcp_specialty: str
    interaction_type: str
    location: str
    duration_minutes: int
    products_discussed: List[str]
    key_topics: List[str]
    notes: str
    sentiment: str
    follow_up_needed: bool
    follow_up_timeline: str

@router.post("/auto-fill", response_model=FormFillResponse)
async def auto_fill_form(request: FormFillRequest):
    """Process text input and extract structured form data using AI"""

    try:
        import time
        start_time = time.time()

        # Initialize the interaction service
        service = InteractionService()

        # Process the input text
        form_data = service.auto_fill_form(request.input_text)

        processing_time = int((time.time() - start_time) * 1000)

        # Convert form data to dict
        form_data_dict = asdict(form_data)

        # Get AI processing results for additional metadata
        ai_result = service.langgraph_agent.process_interaction(request.input_text)

        return FormFillResponse(
            success=True,
            form_data=form_data_dict,
            confidence_score=0.85,  # Could be calculated based on extraction quality
            extracted_entities=ai_result.get("extracted_entities", {}),
            processing_time_ms=processing_time,
            timestamp=datetime.now()
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing form auto-fill: {str(e)}"
        )

@router.post("/preview")
async def preview_form_fill(request: FormFillRequest):
    """Preview what the form auto-fill would extract without processing"""

    try:
        # Quick validation - check if input has minimum content
        if len(request.input_text.strip()) < 10:
            return {
                "success": False,
                "message": "Input text is too short. Please provide more details about the interaction.",
                "preview": {}
            }

        # Basic keyword extraction for preview
        preview_data = {
            "has_hcp_mention": any(keyword in request.input_text.lower() for keyword in ['dr', 'doctor', 'hcp']),
            "has_location": any(keyword in request.input_text.lower() for keyword in ['hospital', 'clinic', 'office', 'center']),
            "has_duration": any(keyword in request.input_text.lower() for keyword in ['minute', 'hour', 'min', 'hr']),
            "estimated_fields": 5  # Rough estimate
        }

        return {
            "success": True,
            "message": "Ready for AI processing",
            "preview": preview_data
        }

    except Exception as e:
        return {
            "success": False,
            "message": f"Preview error: {str(e)}",
            "preview": {}
        }

@router.get("/supported-fields")
async def get_supported_fields():
    """Get information about what fields the AI can extract"""

    return {
        "fields": [
            {
                "name": "hcp_name",
                "description": "Healthcare Professional name (Dr. Smith, etc.)",
                "examples": ["Dr. John Smith", "Doctor Jane Doe"]
            },
            {
                "name": "hcp_specialty",
                "description": "Medical specialty",
                "examples": ["Cardiology", "Oncology", "Dermatology"]
            },
            {
                "name": "interaction_type",
                "description": "Type of interaction",
                "examples": ["in_person", "phone", "video", "email"]
            },
            {
                "name": "location",
                "description": "Location of interaction",
                "examples": ["City Hospital", "Regional Clinic"]
            },
            {
                "name": "duration_minutes",
                "description": "Duration in minutes",
                "examples": [30, 45, 60]
            },
            {
                "name": "products_discussed",
                "description": "Products mentioned in the interaction",
                "examples": ["Product A", "Treatment Y"]
            },
            {
                "name": "key_topics",
                "description": "Key topics discussed",
                "examples": ["clinical trials", "treatment options"]
            },
            {
                "name": "sentiment",
                "description": "Overall sentiment of the interaction",
                "examples": ["positive", "negative", "neutral"]
            },
            {
                "name": "follow_up_needed",
                "description": "Whether follow-up is needed",
                "examples": [True, False]
            }
        ],
        "supported_languages": ["en"],
        "ai_model": "LangGraph Agent"
    }