# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

KarigorAI (Lekhok) is a full-stack AI-powered storytelling platform that generates character-based stories and image prompts. The system uses RAG (Retrieval-Augmented Generation) with Google Gemini for context-aware content generation.

## Architecture

### Backend (Python FastAPI)
- **Main API**: `api_server.py` - FastAPI server with authentication, rate limiting, and character management
- **Core Agent**: `main_agent.py` - Orchestrates character-based story generation
- **Auth System**: `clerk_only_auth_middleware.py` - Clerk-only authentication with role-based access control
- **LLM Handler**: `llm_handler.py` - Google Gemini integration for text generation
- **Retrieval**: `retrieval_module.py` - RAG implementation with embeddings and reranking
- **Database**: SQLite for history (`history.db`) and main data (`lekhok.db`)

### Frontend (Next.js)
- **Framework**: Next.js 15 with TypeScript, React 18
- **UI Library**: Radix UI components with Tailwind CSS
- **Auth**: Clerk authentication with built-in UI components (`ui/app/auth/page.tsx`)
- **Protected Routes**: Role-based access control (`ui/components/RoleBasedAccess.tsx`)
- **Main Pages**: `/generate`, `/characters`, `/history`, `/admin/*`

## Common Commands

### Backend Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run API server
python api_server.py
# OR
uvicorn api_server:app --reload --port 8000

# Run tests
python run_tests.py
pytest tests/ --cov

# Test specific modules
python test_caption_generation.py
```

### Frontend Development
```bash
# Navigate to UI directory
cd ui/

# Install dependencies
npm install

# Development server
npm run dev

# Build production
npm run build

# Run tests
npm test
npm run test:coverage

# Linting
npm run lint
```

### Environment Setup
Required environment variables:
- `GOOGLE_API_KEY` - Google Gemini API key
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` - Clerk publishable key for frontend
- `CLERK_SECRET_KEY` - Clerk secret key for backend authentication

## Key Workflows

### Adding a New Character
1. Create YAML config in `character_configs/`
2. Add persona text file in `personas/`
3. Update metadata JSON file
4. Restart API server to load new character

### Authentication Flow
1. User registers/logs in via Clerk UI components in `/auth`
2. Clerk JWT token automatically managed by Clerk SDK
3. Backend validates Clerk tokens using `clerk_only_auth_middleware.py`
4. Role-based permissions enforced via Clerk publicMetadata (general_user, organization_user, super_admin)
5. Manual approval workflow: new users require admin approval before access

### Story Generation Process
1. User selects character and provides story idea
2. Frontend sends request to `/api/generate`
3. Backend retrieves character context using RAG
4. LLM generates story maintaining character voice
5. Image prompt generated for visualization
6. Results saved to history database

## Testing Strategy

### Backend Tests
- Unit tests in `tests/unit/`
- Integration tests for auth flows
- Test coverage goal: 95%

### Frontend Tests
- Component tests in `ui/__tests__/`
- Integration tests for role-based UI
- Uses Jest + React Testing Library

## API Endpoints

### Core Endpoints
- `POST /api/generate` - Generate story and image prompt
- `GET /api/characters` - List available characters
- `GET /api/history` - Retrieve generation history
- Authentication handled by Clerk (no custom auth endpoints)

### Admin Endpoints (require admin role)
- User management handled via Clerk Dashboard and `ui/components/ClerkUserManager.tsx`
- `GET /api/admin/analytics` - Platform analytics

## Database Schema

### Authentication
- User data managed by Clerk (no local auth database)
- Roles and permissions stored in Clerk publicMetadata
- User approval status tracked in Clerk metadata

### History Database
- `generations` table: story_idea, story, image_prompt, character, user_id, timestamp

## Rate Limiting
- Default: 100 requests per minute per IP
- Story generation: 10 requests per minute per user
- Configurable in `ui/lib/rate-limiter.ts`

## Error Handling
- FastAPI exception handlers in `api_server.py`
- Frontend error boundaries in `ui/components/ErrorBoundary.tsx`
- Standardized error responses with status codes and messages

## Performance Considerations
- Embedding cache in `cache/` directory
- Database connection pooling
- React component memoization
- Next.js automatic code splitting

## Security Features
- Clerk-managed authentication with automatic token refresh
- CORS configuration for production domains
- Rate limiting and DDoS protection
- SQL injection prevention via parameterized queries
- XSS protection through React's default escaping

## Deployment Notes
- iOS compatibility middleware included
- Google OAuth and social logins managed by Clerk
- Email verification handled by Clerk
- Production deployment strategy documented

## Authentication System Migration

### Clerk-Only Architecture
The project has been migrated from a complex dual authentication system to a simplified Clerk-only approach:

**Previous System (Removed):**
- Custom JWT authentication with backend user management
- Complex auth middleware with multiple validation layers
- Custom login/register forms and email verification
- SQLite auth database (`auth.db`) with user sessions

**Current System:**
- Clerk-managed authentication and user data
- Simplified `clerk_only_auth_middleware.py` for token validation
- Built-in Clerk UI components for auth flows
- Role-based access control via Clerk publicMetadata
- Manual approval workflow for new users

**Benefits:**
- Eliminated JWT integration complexity and errors
- Professional authentication UI out of the box
- Reduced codebase by ~2000 lines
- Built-in security features (MFA, social login, password policies)
- Simplified maintenance and development

### Migration Resources
- `CLERK_ONLY_MIGRATION_GUIDE.md` - Complete migration documentation
- `migrate_to_clerk_only.py` - User data migration script
- `ui/components/ClerkUserManager.tsx` - Admin user management interface
- Backup: `auth_backup_*.tar.gz` - Original system backup for rollback