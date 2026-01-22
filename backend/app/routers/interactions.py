from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from app.database import get_db
from app.models import Interaction, HCP
from app.services.interaction_service import InteractionService

router = APIRouter()

# Pydantic schemas
class InteractionCreate(BaseModel):
    hcp_id: int
    representative_id: str = Field(..., description="Field representative identifier")
    interaction_type: str
    summary: Optional[str] = None
    notes: Optional[str] = None
    location: Optional[str] = None
    duration_minutes: Optional[int] = None

class AutoFillInteractionCreate(BaseModel):
    """Schema for creating interaction from AI auto-filled data"""
    hcp_name: str = Field(..., description="Healthcare Professional name")
    hcp_specialty: str = Field(..., description="Medical specialty")
    interaction_type: str
    location: str = ""
    duration_minutes: int = 30
    notes: str = Field(..., description="Interaction notes")
    products_discussed: List[str] = []
    key_topics: List[str] = []
    sentiment: str = "neutral"
    follow_up_needed: bool = False
    follow_up_timeline: str = ""
    representative_id: str = Field(..., description="Field representative identifier")
    ai_processed: bool = True

class InteractionUpdate(BaseModel):
    summary: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None
    key_points: Optional[List[str]] = None
    products_discussed: Optional[List[str]] = None
    action_items: Optional[List[str]] = None

class InteractionResponse(BaseModel):
    id: int
    hcp_id: int
    representative_id: str
    interaction_type: str
    status: str
    summary: Optional[str]
    notes: Optional[str]
    ai_summary: Optional[str]
    entities_extracted: Optional[dict]
    sentiment_score: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

@router.post("/", response_model=InteractionResponse)
async def create_interaction(
    interaction: InteractionCreate,
    db: Session = Depends(get_db)
):
    """Create a new interaction"""
    # Verify HCP exists
    hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    db_interaction = Interaction(
        hcp_id=interaction.hcp_id,
        representative_id=interaction.representative_id,
        interaction_type=interaction.interaction_type,
        summary=interaction.summary,
        notes=interaction.notes,
        location=interaction.location,
        duration_minutes=interaction.duration_minutes,
    )

    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

@router.get("/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(
    interaction_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific interaction by ID"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction

@router.get("/", response_model=List[InteractionResponse])
async def get_interactions(
    skip: int = 0,
    limit: int = 100,
    hcp_id: Optional[int] = None,
    representative_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all interactions with optional filtering"""
    query = db.query(Interaction)

    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    if representative_id:
        query = query.filter(Interaction.representative_id == representative_id)

    interactions = query.offset(skip).limit(limit).all()
    return interactions

@router.put("/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(
    interaction_id: int,
    interaction_update: InteractionUpdate,
    db: Session = Depends(get_db)
):
    """Update an interaction"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    update_data = interaction_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction

@router.delete("/{interaction_id}")
async def delete_interaction(
    interaction_id: int,
    db: Session = Depends(get_db)
):
    """Delete an interaction"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    db.delete(interaction)
    db.commit()
    return {"message": "Interaction deleted successfully"}

@router.post("/auto-fill-submit", response_model=InteractionResponse)
async def create_interaction_from_auto_fill(
    interaction_data: AutoFillInteractionCreate,
    db: Session = Depends(get_db)
):
    """Create a new interaction from AI auto-filled form data"""

    try:
        # Validate required fields
        if not interaction_data.hcp_name.strip():
            raise HTTPException(status_code=400, detail="HCP name is required")
        if not interaction_data.notes.strip():
            raise HTTPException(status_code=400, detail="Interaction notes are required")

        # Check if HCP exists, create if not
        hcp = db.query(HCP).filter(HCP.name.ilike(interaction_data.hcp_name)).first()
        if not hcp:
            # Create new HCP record
            hcp = HCP(
                name=interaction_data.hcp_name,
                specialty=interaction_data.hcp_specialty,
                location=interaction_data.location
            )
            db.add(hcp)
            db.commit()
            db.refresh(hcp)

        # Create the interaction
        summary = f"AI-processed interaction with {interaction_data.hcp_name}"
        if interaction_data.hcp_specialty:
            summary += f" ({interaction_data.hcp_specialty})"

        db_interaction = Interaction(
            hcp_id=hcp.id,
            representative_id=interaction_data.representative_id,
            interaction_type=interaction_data.interaction_type,
            summary=summary,
            notes=interaction_data.notes,
            location=interaction_data.location,
            duration_minutes=interaction_data.duration_minutes,
            key_points=interaction_data.key_topics,
            products_discussed=interaction_data.products_discussed,
            sentiment_score=0.5 if interaction_data.sentiment == "neutral" else (0.8 if interaction_data.sentiment == "positive" else 0.2),
            ai_summary=f"Auto-filled interaction: {summary}",
            entities_extracted={
                "hcp_name": interaction_data.hcp_name,
                "specialty": interaction_data.hcp_specialty,
                "interaction_type": interaction_data.interaction_type,
                "products_discussed": interaction_data.products_discussed,
                "key_topics": interaction_data.key_topics,
                "sentiment": interaction_data.sentiment,
                "follow_up_needed": interaction_data.follow_up_needed,
                "follow_up_timeline": interaction_data.follow_up_timeline
            }
        )

        db.add(db_interaction)
        db.commit()
        db.refresh(db_interaction)

        return db_interaction

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating interaction: {str(e)}")

@router.post("/{interaction_id}/ai-process")
async def process_interaction_with_ai(
    interaction_id: int,
    db: Session = Depends(get_db)
):
    """Process interaction with AI tools for summarization and entity extraction"""
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    # Use the interaction service to process with AI
    service = InteractionService()
    processed_data = await service.process_with_ai(interaction, db)

    # Update the interaction with AI-processed data
    for key, value in processed_data.items():
        setattr(interaction, key, value)

    db.commit()
    db.refresh(interaction)
    return {"message": "Interaction processed with AI", "data": processed_data}