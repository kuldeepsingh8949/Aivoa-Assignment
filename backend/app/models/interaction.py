from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel

class InteractionType(enum.Enum):
    IN_PERSON = "in_person"
    PHONE = "phone"
    VIDEO = "video"
    EMAIL = "email"
    CHAT = "chat"

class InteractionStatus(enum.Enum):
    DRAFT = "draft"
    COMPLETED = "completed"
    PENDING_REVIEW = "pending_review"

class Interaction(BaseModel):
    __tablename__ = "interactions"

    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    representative_id = Column(String(100), nullable=False)  # Field rep identifier
    interaction_type = Column(Enum(InteractionType), nullable=False)
    status = Column(Enum(InteractionStatus), default=InteractionStatus.DRAFT)

    # Content
    summary = Column(Text)
    notes = Column(Text)
    key_points = Column(JSON)  # List of key discussion points
    products_discussed = Column(JSON)  # List of products mentioned
    action_items = Column(JSON)  # Follow-up actions

    # AI-generated content
    ai_summary = Column(Text)
    entities_extracted = Column(JSON)  # AI-extracted entities (HCP details, products, etc.)
    sentiment_score = Column(Integer)  # -1 to 1 sentiment analysis
    compliance_flags = Column(JSON)  # Any compliance issues detected

    # Metadata
    location = Column(String(255))  # Where the interaction took place
    duration_minutes = Column(Integer)
    follow_up_date = Column(DateTime(timezone=True))

    # Chat-based logging
    conversation_log = Column(JSON)  # Full conversation history if chat-based

    # Relationships
    hcp = relationship("HCP", back_populates="interactions")

    def __repr__(self):
        return f"<Interaction(id={self.id}, hcp_id={self.hcp_id}, type='{self.interaction_type.value}', status='{self.status.value}')>"