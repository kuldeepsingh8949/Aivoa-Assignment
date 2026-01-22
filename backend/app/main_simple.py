from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import Dict, List, Optional
from pydantic import BaseModel
import json
from datetime import datetime

app = FastAPI(
    title="AI-First CRM API",
    description="Healthcare Professional Interaction Management System",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (replace with database later)
interactions_db = {}
hcps_db = {}

# Pydantic models
class InteractionCreate(BaseModel):
    hcp_id: int
    representative_id: str
    interaction_type: str
    summary: Optional[str] = None
    notes: Optional[str] = None
    location: Optional[str] = None
    duration_minutes: Optional[int] = None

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
    created_at: str

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: str

class ChatRequest(BaseModel):
    interaction_id: int
    message: str

# Mock LangGraph Agent Response
def mock_ai_processing(text: str) -> Dict:
    """Mock AI processing - replace with actual LangGraph agent later"""
    return {
        "ai_summary": f"AI Summary: {text[:100]}...",
        "entities_extracted": {
            "hcp_details": ["Dr. Smith", "Cardiologist"],
            "products_discussed": ["Product A", "Product B"],
            "key_topics": ["treatment options", "clinical trials"]
        },
        "sentiment_score": 0.8,
        "action_items": ["Follow up next week", "Send product information"]
    }

@app.get("/")
async def root():
    return {
        "message": "AI-First CRM API",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "AI-First CRM API"}

@app.post("/api/v1/interactions", response_model=InteractionResponse)
async def create_interaction(interaction: InteractionCreate):
    """Create a new interaction"""
    interaction_id = len(interactions_db) + 1

    new_interaction = {
        "id": interaction_id,
        "hcp_id": interaction.hcp_id,
        "representative_id": interaction.representative_id,
        "interaction_type": interaction.interaction_type,
        "status": "draft",
        "summary": interaction.summary,
        "notes": interaction.notes,
        "location": interaction.location,
        "duration_minutes": interaction.duration_minutes,
        "ai_summary": None,
        "entities_extracted": None,
        "sentiment_score": None,
        "created_at": datetime.now().isoformat()
    }

    interactions_db[interaction_id] = new_interaction
    return new_interaction

@app.get("/api/v1/interactions", response_model=List[InteractionResponse])
async def get_interactions():
    """Get all interactions"""
    return list(interactions_db.values())

@app.get("/api/v1/interactions/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(interaction_id: int):
    """Get a specific interaction"""
    if interaction_id not in interactions_db:
        return {"error": "Interaction not found"}
    return interactions_db[interaction_id]

@app.post("/api/v1/interactions/{interaction_id}/ai-process")
async def process_interaction_with_ai(interaction_id: int):
    """Process interaction with AI tools"""
    if interaction_id not in interactions_db:
        return {"error": "Interaction not found"}

    interaction = interactions_db[interaction_id]

    # Combine summary and notes for AI processing
    text_to_process = f"{interaction.get('summary', '')} {interaction.get('notes', '')}"

    # Mock AI processing (replace with actual LangGraph agent)
    ai_results = mock_ai_processing(text_to_process)

    # Update interaction with AI results
    interaction.update(ai_results)

    return {
        "message": "Interaction processed with AI",
        "ai_summary": ai_results["ai_summary"],
        "entities_extracted": ai_results["entities_extracted"],
        "sentiment_score": ai_results["sentiment_score"]
    }

@app.post("/api/v1/chat/{interaction_id}")
async def chat_with_ai(interaction_id: int, request: ChatRequest):
    """Chat-based interaction logging with AI assistance"""
    if interaction_id not in interactions_db:
        return {"error": "Interaction not found"}

    # Mock AI chat response (replace with actual LangGraph agent)
    ai_response = f"AI Assistant: I understand you want to log: '{request.message}'. I've extracted key information and will help structure this interaction."

    # In a real implementation, this would:
    # 1. Use LangGraph agent to process the message
    # 2. Extract entities and intent
    # 3. Update the interaction record
    # 4. Provide contextual responses

    return {
        "interaction_id": interaction_id,
        "user_message": request.message,
        "ai_response": ai_response,
        "suggested_actions": ["Update interaction summary", "Extract key points", "Check compliance"]
    }

@app.get("/api/v1/ai-tools")
async def get_available_ai_tools():
    """Get list of available AI tools orchestrated by LangGraph"""
    return {
        "tools": [
            {
                "name": "Log Interaction Tool",
                "description": "AI-powered summarization and entity extraction from interaction notes",
                "capabilities": ["summarization", "entity_extraction", "sentiment_analysis"]
            },
            {
                "name": "Edit Interaction Tool",
                "description": "AI-assisted interaction editing and refinement",
                "capabilities": ["content_editing", "consistency_check", "improvement_suggestions"]
            },
            {
                "name": "Entity Recognition Tool",
                "description": "Extract HCP details, products, and key topics",
                "capabilities": ["hcp_extraction", "product_recognition", "topic_modeling"]
            },
            {
                "name": "Sentiment Analysis Tool",
                "description": "Analyze interaction sentiment and tone",
                "capabilities": ["sentiment_scoring", "tone_analysis", "emotional_context"]
            },
            {
                "name": "Follow-up Recommendation Tool",
                "description": "Suggest next steps and follow-up actions",
                "capabilities": ["action_planning", "priority_suggestion", "timeline_creation"]
            },
            {
                "name": "Compliance Check Tool",
                "description": "Ensure regulatory compliance in interactions",
                "capabilities": ["regulation_check", "flag_detection", "compliance_reporting"]
            }
        ],
        "orchestration": {
            "framework": "LangGraph",
            "state_management": "Maintains conversation context and interaction state",
            "routing": "Dynamically selects appropriate tools based on user input",
            "memory": "Stores interaction history and learns from patterns",
            "error_handling": "Graceful fallback and recovery mechanisms"
        }
    }

if __name__ == "__main__":
    print("🚀 Starting AI-First CRM API...")
    print("📋 Available endpoints:")
    print("  GET  /                           - API info")
    print("  GET  /health                     - Health check")
    print("  POST /api/v1/interactions        - Create interaction")
    print("  GET  /api/v1/interactions        - List interactions")
    print("  GET  /api/v1/interactions/{id}   - Get interaction")
    print("  POST /api/v1/interactions/{id}/ai-process - AI processing")
    print("  POST /api/v1/chat/{id}           - Chat-based logging")
    print("  GET  /api/v1/ai-tools            - Available AI tools")
    print("\n🌐 Server will be available at: http://localhost:8000")
    print("📖 API docs at: http://localhost:8000/docs")

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)