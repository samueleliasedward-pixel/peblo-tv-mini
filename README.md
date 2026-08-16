# Peblo TV Mini

A complete Netflix-style content platform with CMS, API, and viewer UI built for Peblo's take-home challenge.

---

## Quick Start

### With Docker (Recommended)
docker compose up --build

### Manual Setup (3 Windows)
Window 1 - Backend:
cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Window 2 - CMS:
cd frontend-cms && npm run dev

Window 3 - Viewer:
cd frontend-viewer && npm run dev

### Access Points
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- CMS Admin: http://localhost:3000
- Viewer: http://localhost:3001

### Demo Credentials
- Admin: admin@peblo.com / admin123
- Editor: editor@peblo.com / editor123

---

## Architecture

CMS (React) -> FastAPI -> PostgreSQL -> Publish -> catalogue.json -> Viewer (React)

---

## Features

### Backend API (FastAPI + PostgreSQL)
- JWT Authentication with admin/editor roles
- Artwork Upload with validation (poster, banner, thumbnail)
- CRUD Operations for shows, seasons, episodes
- Atomic Publishing with temp file + rename
- Language Grouping (content_group collapse)
- Search with filters (q, category, language, section)
- Validation Report for publish blocking issues
- Storage Abstraction (Local -> Cloudflare R2)

### CMS Admin (React + TypeScript)
- Login with role-based access
- Show list with search, filters, pagination
- Create/Edit show form
- Validation report with blocking issues
- Publish with history tracking

### Viewer UI (React + TypeScript)
- Netflix-style homepage with hero banner
- Horizontal rows by section
- Right artwork per surface (banner, poster, thumbnail)
- Show detail with seasons and episodes
- Language badges for multi-language content
- Season 0 (trailers) hidden
- Glass Playground premium theme

---

## Architecture Decisions

### Atomic Publishing
The publish job writes to a temporary file then atomically replaces the live file using os.replace(). Readers see either the old or new complete catalogue, never a half-written file.

If the process dies mid-publish: The existing catalogue remains unchanged. The temporary file is cleaned up on the next publish.

### Storage Abstraction
StorageBackend interface allows swapping local disk with Cloudflare R2 by changing STORAGE_TYPE in .env.

To switch to R2:
1. Set STORAGE_TYPE=r2 in .env
2. Add R2 credentials
3. Implement R2Storage class

### Search Implementation
Current catalogue is small (~83 episodes), so searching the published JSON in-memory is fast.

Scale limit: ~10,000 episodes

Next steps: PostgreSQL full-text search or Elasticsearch

### Why Pre-published Catalogue?
Faster than querying the database per request and reduces database load.

Trade-off: New content isnt visible until the next publish - acceptable for a CMS-driven platform.

---

## Data Models

- Users: Authentication and authorization (admin/editor)
- Shows: Top-level content containers with section and status
- Seasons: Episodes grouped by season (Season 0 = trailers)
- Episodes: Individual content with language variants (content_group)
- Artwork: Images (poster/banner/thumbnail) linked to episodes
- PublishRuns: Audit trail of catalogue publications

### Key Validation Rules
1. Episode cant be published without artwork and duration
2. (content_group, language) must be unique
3. Published show must have a section
4. Artwork validation: aspect ratio, dimensions, <=200KB

---

## Known Deliberate Issues (From Seed Data)

- No artwork uploaded: ep_0036 (Blocking)
- Invalid section (null): ep_0085-0092 (Blocking)
- Duplicate content_group: ep_9001 (Blocking)
- Season 0 trailers: ep_0093-0094 (Warning)
- Title case issues: ep_0071, ep_0078 (Data quality)

---

## Technology Stack

### Backend
- Framework: FastAPI
- Database: PostgreSQL (SQLite for development)
- ORM: SQLAlchemy
- Authentication: JWT with bcrypt
- Image Processing: Pillow

### Frontend
- Framework: React 18 + TypeScript
- Build Tool: Vite
- Data Fetching: TanStack Query
- Routing: React Router v6
- HTTP Client: Axios

### DevOps
- Containerization: Docker + Docker Compose
- CI/CD: GitHub Actions
- Environment: .env configuration

---

## AI Usage

Used AI for:
- Project structure scaffolding
- Database model design
- React component patterns
- CSS theme development

All AI outputs were reviewed, understood, and modified as needed. The Glass Playground theme and architecture decisions were human-driven.

---

## Time Spent

- Backend API: ~3 hours
- CMS Frontend: ~2 hours
- Viewer Frontend: ~2 hours
- Docker and Pipeline: ~1 hour
- Testing and Polish: ~1 hour
- Total: ~9 hours

---

## Environment Variables

See .env.example for all required variables:

DATABASE_URL=postgresql://peblo:peblo123@db:5432/peblo_tv
STORAGE_TYPE=local
LOCAL_STORAGE_PATH=./uploads
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]

---

## What's Left Out (Time Constraints)

- Versioned catalogue with rollback - Complex, not core to challenge
- Publish dry-run with diff - Nice-to-have, not required
- Audit log - Could be added with triggers
- Full episode CRUD in CMS - Focused on publish pipeline first

### Trade-offs
- SQLite instead of PostgreSQL for local dev - Simpler setup, PostgreSQL compatible via SQLAlchemy
- Manual testing only - Time constraint, core functionality verified
- Minimal pagination - Small dataset, not necessary yet

---

## Test Results

- Health Check: PASSED
- Authentication: PASSED
- Catalog API: PASSED
- Search: PASSED
- Unauthorized Access: PASSED

---

## License

This project is for evaluation purposes only.

---

Built with love for Peblo's take-home challenge

Total Time: ~9 hours