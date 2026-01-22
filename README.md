# AI-First CRM - HCP Interaction Module

An AI-powered Customer Relationship Management system focused on Healthcare Professionals (HCPs) for life sciences field representatives.

## 🚀 Features

- **Dual Interaction Logging**: Structured form input and conversational chat-based logging
- **AI-Powered Tools**: Minimum 5 AI tools orchestrated by LangGraph agent
- **Modern Tech Stack**: React + Redux frontend, FastAPI backend, PostgreSQL database
- **LLM Integration**: Groq (gemma2-9b-it) with LangGraph orchestration

## 🏗️ Architecture

### Core AI Tools (Minimum 5)
1. **Log Interaction Tool**: LLM-powered summarization and entity extraction
2. **Edit Interaction Tool**: AI-assisted interaction editing and refinement
3. **Entity Recognition Tool**: Extract HCP details, products, and key topics
4. **Sentiment Analysis Tool**: Analyze interaction sentiment and tone
5. **Follow-up Recommendation Tool**: Suggest next steps and follow-up actions
6. **Compliance Check Tool**: Ensure regulatory compliance in interactions

### LangGraph Agent Orchestration
The LangGraph agent manages tool orchestration through:
- **State Management**: Maintains conversation context and interaction state
- **Tool Routing**: Dynamically selects appropriate tools based on user input
- **Memory Persistence**: Stores interaction history and learns from patterns
- **Conditional Logic**: Routes between tools based on task requirements
- **Error Handling**: Graceful fallback and recovery mechanisms

## 🛠️ Tech Stack

### Frontend
- React 18 with TypeScript
- Redux Toolkit for state management
- Material-UI for components
- Axios for API communication
- Google Inter font

### Backend
- Python 3.11+ with FastAPI
- SQLAlchemy ORM
- PostgreSQL database
- LangGraph for AI orchestration
- Groq API (gemma2-9b-it)

### AI Framework
- LangGraph: Agent orchestration and tool management
- LangChain: LLM integration and tool binding
- SpaCy: Natural language processing
- Transformers: Advanced NLP tasks

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ and npm
- Python 3.11+
- Groq API key

### Installation

1. **Clone and setup database:**
   ```bash
   git clone <repository-url>
   cd aivoa-crm
   docker-compose up -d
   ```

2. **Setup backend:**
   ```bash
   cd backend
   cp env.example .env
   # Edit .env with your API keys
   pip install -r requirements.txt
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

3. **Setup frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph agents
│   │   ├── models/          # Database models
│   │   ├── routers/         # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── tools/           # AI tools
│   │   └── utils/           # Utilities
│   ├── requirements.txt
│   └── env.example
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── store/           # Redux store
│   │   ├── services/        # API services
│   │   └── utils/           # Utilities
│   └── package.json
├── docker-compose.yml
└── README.md
```

## 🤖 AI Architecture

### LangGraph Agent Flow
```
User Input → Intent Classification → Tool Selection → Tool Execution → Response Generation
                              ↓
                       Context Update ← Memory Store
```

### Tool Orchestration
The LangGraph agent orchestrates tools through conditional routing:
- **Input Processing**: Classifies user intent and extracts entities
- **Tool Selection**: Routes to appropriate specialized tools
- **Execution**: Runs tools in sequence or parallel as needed
- **Synthesis**: Combines tool outputs into coherent responses
- **Memory Update**: Stores interaction context for future use

## 🔧 Development

### Running Tests
```bash
# Backend tests
cd backend && pytest

# Frontend tests
cd frontend && npm test
```

### Code Quality
```bash
# Backend formatting
cd backend && black . && isort .

# Frontend linting
cd frontend && npm run lint
```

## 📝 API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is proprietary software.