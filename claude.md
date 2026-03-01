# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TianChat is a real-time chat application built with a modern architecture:

- **Backend**: FastAPI (Python) with MySQL database and Redis for online user management
- **Frontend**: Vue 3 with Vite, using Vue Router and Pinia for state management
- **Real-time Communication**: WebSocket for live messaging

The project has been recently refactored from a monolithic 1540-line `main.py` into a clean layered architecture.

## Common Development Commands

### Backend Development

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Start development server (with auto-reload)
python main_refactored.py

# Alternative start using uvicorn
uvicorn main_refactored:app --reload

# Run architecture tests
python test_refactored.py
```

The backend runs on `http://localhost:8001` with API docs at:
- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server (with HMR)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

The frontend dev server runs on `http://localhost:3000` with API proxy to backend.

### Database Setup

The project uses MySQL (migrated from SQLite). Database initialization happens automatically on startup via `core/init_db.py`. Ensure MySQL is running and credentials are configured in `backend/.env`.

## Backend Architecture

The backend follows a **layered architecture** pattern with clear separation of concerns:

```
backend/
├── main_refactored.py       # Application entry point (94 lines)
│
├── core/                     # Core/Infrastructure layer
│   ├── config.py            # Centralized configuration (uses Pydantic Settings)
│   ├── database.py          # Database connection and query helpers
│   ├── security.py          # JWT tokens, password hashing
│   ├── websocket.py         # WebSocket connection manager
│   ├── dependencies.py      # FastAPI dependency injection
│   └── init_db.py           # Database initialization
│
├── schemas/                  # Data models/Validation layer
│   ├── user.py              # User-related Pydantic models
│   ├── message.py           # Message models
│   ├── friend.py            # Friend models
│   └── room.py              # Room models
│
├── services/                 # Business logic layer
│   ├── user_service.py      # User CRUD operations
│   ├── auth_service.py      # Authentication logic
│   ├── friend_service.py    # Friend management
│   ├── message_service.py   # Message persistence
│   ├── room_service.py      # Room management
│   └── redis_service.py     # Redis for online users
│
├── api/                      # Routes/Presentation layer
│   ├── auth.py              # Authentication endpoints
│   ├── friends.py           # Friend endpoints
│   ├── messages.py          # Message endpoints
│   ├── rooms.py             # Room endpoints
│   └── websocket.py         # WebSocket handler
│
└── utils/                    # Utilities
    ├── validators.py        # Input validation helpers
    └── helpers.py           # Common helper functions
```

### Key Architectural Patterns

1. **Dependency Injection**: Use FastAPI's `Depends()` for injecting current user and other dependencies
2. **Service Layer Pattern**: All business logic lives in `services/`, not in API routes
3. **Schema Validation**: Pydantic models in `schemas/` handle request/response validation
4. **Configuration Management**: `core/config.py` uses `pydantic-settings` with `.env` file support

### Adding New Features

When adding new backend features, follow this pattern:

1. **Add Schema** (in `schemas/`): Define Pydantic models for request/response
2. **Implement Service** (in `services/`): Write business logic, database operations
3. **Create Route** (in `api/`): Define endpoint, use dependency injection
4. **Register Router** (in `api/__init__.py`): Add router to `api_router`

Example from `backend/ARCHITECTURE_SUMMARY.md`:
```python
# Step 1: Schema
class UserAvatarUpdate(BaseModel):
    avatar_url: str

# Step 2: Service
def update_user_avatar(user_id: int, avatar_url: str) -> dict:
    # Database logic here

# Step 3: Route
@router.put("/avatar")
async def update_avatar(
    avatar: UserAvatarUpdate,
    current_user: dict = Depends(get_current_user)
):
    return update_user_avatar(current_user["id"], avatar.avatar_url)

# Step 4: Register in api/__init__.py
```

### Configuration

All configuration is centralized in `core/config.py` using Pydantic Settings:
- Environment variables loaded from `backend/.env`
- JWT settings (SECRET_KEY, token expiry)
- MySQL connection details
- Redis configuration
- CORS settings
- WebSocket and message limits

### WebSocket Implementation

WebSocket connections are handled by:
- **Connection Manager**: `core/websocket.py` manages active connections per room
- **Handler**: `api/websocket.py` processes WebSocket messages
- **Endpoint**: `/ws/{room_id}?token={jwt_token}`

The frontend passes JWT token via query parameter for WebSocket authentication.

### Redis Integration

Redis is used for online user management:
- Stores active users with TTL
- Heartbeat mechanism to track online status
- Background cleanup task runs every 60 seconds

## Frontend Architecture

The frontend uses modern Vue 3 patterns:

```
frontend/
├── src/
│   ├── api/           # API call modules (auth.js, chat.js, rooms.js)
│   ├── components/    # Reusable Vue components
│   ├── router/        # Vue Router configuration
│   ├── stores/        # Pinia stores (auth state)
│   ├── views/         # Page components (Home, Login, Register, Chat, Rooms)
│   ├── App.vue        # Root component
│   └── main.js        # Entry point
├── index.html         # HTML template
├── vite.config.js     # Vite configuration (proxy, port, aliases)
└── package.json
```

### Frontend Key Points

- **State Management**: Pinia stores manage auth state and user data
- **Routing**: Vue Router for navigation, requires auth for protected routes
- **API Proxy**: Vite dev server proxies `/api` requests to backend
- **WebSocket**: Native WebSocket API for real-time messaging
- **Path Alias**: Use `@/` to reference `src/` directory

### Adding Frontend Features

1. Create view component in `src/views/`
2. Add route in `src/router/index.js`
3. Add API functions in `src/api/` if needed
4. Use Pinia store for shared state

## Database

- **MySQL** is the primary database (migrated from SQLite)
- **Connection**: Uses SQLAlchemy with PyMySQL driver
- **Initialization**: Automatic on startup via `core/init_db.py`
- **Tables**: users, messages, friends, rooms

## Important Notes

- The old `backend/main.py` (1540 lines) has been replaced by the refactored architecture
- All frontend HTML files have been migrated to Vue 3 SFCs in `src/views/`
- The project uses JWT for authentication with 30-minute token expiry
- WebSocket authentication requires passing JWT token via query parameter
- CORS is configured to allow all origins in development (`CORS_ORIGINS=["*"]`)
- Redis is optional but recommended for online user tracking

## Troubleshooting Lessons

### ⚠️ Backend Service Status Check Trap

**Problem Scenario**:
- User has already started the backend service using `uvicorn`
- Process exists, port is occupied (8001)
- But `curl` test fails to connect

**Common Mistake**:
- ❌ Seeing curl fail and assuming "backend is not running"
- ✅ **Reality**: Process may be hung, restarting, or has network issues

**Correct Diagnostic Steps**:
```bash
# 1. Check port occupation
netstat -ano | findstr :8001

# 2. Check process status
tasklist | findstr python

# 3. Check uvicorn console logs (MOST IMPORTANT!)
# Look for errors or exception messages

# 4. Test with verbose curl
curl -v http://localhost:8001/health

# 5. If restart needed, kill old process first
taskkill /PID <process_id> /F
```

**Key Takeaways**:
1. Port occupied ≠ Service running properly
2. curl connection failure ≠ Service not started
3. **Always check backend logs first** before making assumptions
4. Windows may have multiple Python processes - identify carefully
5. Look at both stdout and stderr from the uvicorn process

### CORS Configuration Issues

**Symptom**: Frontend gets 500 errors or CORS policy errors when calling API

**Root Cause**: `backend/.env` `CORS_ORIGINS` doesn't include frontend port

**Fix**: Ensure `CORS_ORIGINS` includes `http://localhost:3000` (or whatever port frontend uses)

**Note**: The project uses port 3000 for frontend, 8001 for backend

## Testing

- Backend: `python test_refactored.py` validates architecture
- API documentation available at `/docs` endpoint
- Frontend: Access `http://localhost:3000` when dev server is running

## Environment Files

- `backend/.env`: Backend configuration (database, Redis, JWT secrets)
- `frontend/.env.production`: Production build configuration
- Never commit sensitive data (passwords, secret keys) to version control
