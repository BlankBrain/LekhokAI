# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

KarigorAI is a character-driven AI storytelling platform with a Python FastAPI backend and Next.js frontend. The system generates Bengali stories and image prompts based on character personas using Google Gemini AI and RAG (Retrieval-Augmented Generation) techniques.

## Development Commands

### Backend (Python FastAPI)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
python api_server.py
# Alternative: uvicorn api_server:app --reload --host 0.0.0.0 --port 8000

# Run main agent (CLI interface)
python main_agent.py

# Run tests
pytest tests/ -v
pytest tests/ --coverage
python run_tests.py  # Custom test runner with detailed reporting

# Check test coverage
coverage report -m
```

### Frontend (Next.js)
```bash
# Navigate to UI directory first
cd ui

# Install dependencies
npm install

# Development server
npm run dev

# Build for production
npm run build
npm start

# Linting and testing
npm run lint
npm run test
npm run test:watch
npm run test:coverage
```

## Architecture Overview

### Core Components

**Backend (Python)**
- `api_server.py` - FastAPI application with CORS, authentication, and API endpoints
- `main_agent.py` - Core orchestration logic for character-based story generation
- `llm_handler.py` - Google Gemini AI integration and prompt management
- `retrieval_module.py` - RAG implementation with sentence transformers and reranking
- `persona_processor.py` - Character persona document processing and embedding
- `config_loader.py` - YAML configuration management

**Frontend (Next.js with TypeScript)**
- `/ui/app/` - Next.js 13+ app router structure
- `/ui/components/` - Reusable UI components with shadcn/ui
- `/ui/lib/` - Utility functions and API client logic

**Configuration System**
- `agent_config.yaml` - Main configuration (AI settings, directories, thresholds)
- `character_configs/` - Individual character YAML configs + persona text files
- Environment variables via `.env` (Google API key, etc.)

### Data Flow
1. User selects character → loads persona from `character_configs/`
2. Story prompt → RAG retrieval from persona embeddings → context enrichment
3. Enhanced prompt → Google Gemini → Bengali story + English image prompt
4. Results cached in `optimization_cache/` and stored in SQLite (`lekhok.db`)

### Key Directories
- `character_configs/` - Character YAML configs and metadata
- `personas/` - Character persona text files
- `cache/` - Embedding cache files
- `optimization_cache/` - Performance optimization cache
- `tests/` - Comprehensive test suite (97.8% success rate)
- `ui/` - Complete Next.js frontend application

## Environment Setup

Required environment variables:
```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

The system validates the API key on startup and logs authentication status.

## Database Schema

SQLite databases:
- `lekhok.db` - Main application data
- `auth.db` - User authentication (if auth features enabled)
- `history.db` - Story generation history

## Character System

Each character requires:
1. `character_configs/character_name.yaml` - Configuration metadata
2. `character_configs/character_name.meta.json` - Additional metadata
3. `personas/character_name.txt` - Character persona document

Character switching is dynamic - the system rebuilds embeddings and context automatically.

## Testing Strategy

- **Backend**: pytest with comprehensive fixtures in `tests/conftest.py`
- **Frontend**: Jest + React Testing Library + Playwright
- **Coverage**: Aim for >95% test coverage
- **Test Data**: Uses test-specific character configs to avoid production conflicts

Run full test suite: `python run_tests.py` (provides detailed reporting and coverage analysis)

## Performance Considerations

- GPU acceleration supported for transformers (CUDA)
- Multi-level caching: embeddings, contexts, stories, images
- Background processing for embedding generation
- Memory management with multiprocessing spawn method
- Rate limiting and request throttling built-in

## API Integration

REST API available at `http://localhost:8000` with endpoints:
- `/characters/` - Character management
- `/generate/` - Story generation
- `/history/` - Generation history
- `/analytics/` - Usage analytics
- `/settings/` - Configuration management

Full API documentation available in `API_REFERENCE.md`.

## Authentication

Optional authentication system with Google OAuth integration. Auth middleware in `auth_middleware.py` handles JWT tokens and protected routes.

## Troubleshooting

- Check `backend.log`, `frontend.log`, and `lekhok_api.log` for debugging
- Verify Google API key with the startup validation logs
- Character loading issues: ensure both YAML config and persona text file exist
- Performance issues: check GPU availability and cache directory permissions