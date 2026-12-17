# Getting Started - Quick Reference

This document provides a quick-start guide for developers joining the project.

---

## 📖 Read This First

**Before writing any code, read these documents in order:**

1. **[PROJECT_SPEC.md](PROJECT_SPEC.md)** (15 min)
   - Understand the problem we're solving
   - Know the core requirements
   - Understand success criteria

2. **[ARCHITECTURE.md](ARCHITECTURE.md)** (30 min)
   - Understand system design
   - Know the processing pipeline
   - Understand component interactions

3. **[README.md](README.md)** (10 min)
   - Project overview
   - Current status
   - Quick links to other docs

4. **[IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)** (10 min)
   - What's done, what's not
   - Current blockers
   - Next steps

**Total reading time**: ~1 hour (best investment you'll make)

---

## 🎯 Core Principles

Before you start coding, internalize these principles:

### 1. Think Before Coding
- Understand the problem
- Examine existing code
- Consider at least two approaches
- Choose the best balance of reliability, maintainability, performance

### 2. Never Fake AI Results
- ❌ No hardcoded predictions
- ❌ No mock AI results for demos
- ✅ Clearly distinguish working vs placeholder features
- ✅ Document limitations honestly

### 3. Test Everything
- Write tests for new features
- Run tests before marking complete
- Verify integration, not just units
- Document what's tested and what's not

### 4. Security First
- Never commit secrets
- Validate all inputs
- Use parameterized queries
- Follow security guidelines in [SECURITY.md](SECURITY.md)

### 5. Document As You Go
- Update [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) after each major task
- Add comments for complex logic
- Update API docs when changing endpoints
- Document limitations and design decisions

---

## 🛠️ Development Environment Setup

### Step 1: Prerequisites

**Install these tools**:
- Python 3.10+ ([python.org](https://www.python.org/downloads/))
- Node.js 18+ ([nodejs.org](https://nodejs.org/))
- PostgreSQL 15+ ([postgresql.org](https://www.postgresql.org/download/))
- Git ([git-scm.com](https://git-scm.com/downloads))
- VS Code or your preferred IDE

**Verify installations**:
```bash
python --version  # Should show 3.10+
node --version    # Should show 18+
npm --version
psql --version    # PostgreSQL client
git --version
```

### Step 2: Clone Repository (Once Set Up)

```bash
git clone <repository-url>
cd "AI-Based Fake Identity & Document Screening System"
```

### Step 3: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list
```

**Expected key packages**:
- fastapi
- uvicorn
- sqlalchemy
- alembic
- pydantic
- python-jose (JWT)
- bcrypt
- paddleocr
- insightface
- opencv-python
- pillow

### Step 4: Database Setup

```bash
# Start PostgreSQL service
# On Windows: Services → PostgreSQL → Start
# On macOS: brew services start postgresql
# On Linux: sudo systemctl start postgresql

# Create database
createdb fraud_detection

# Or via psql:
psql -U postgres
CREATE DATABASE fraud_detection;
\q

# Initialize migrations
cd backend
alembic init alembic

# Run migrations (once schema is implemented)
alembic upgrade head

# Seed initial data (once seed script is implemented)
python scripts/seed_data.py
```

**Expected tables** (once migrations run):
- users
- documents
- screening_results
- human_reviews
- audit_logs

### Step 5: Environment Configuration

```bash
# Copy example .env file
cd backend
cp .env.example .env

# Edit .env with your configuration
# Use a text editor or:
notepad .env  # Windows
nano .env     # macOS/Linux
```

**Required environment variables**:
```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost/fraud_detection

# JWT (generate secure keys!)
JWT_SECRET_KEY=your-secret-key-here-use-openssl-rand-hex-32
JWT_REFRESH_SECRET_KEY=another-secret-key-here

# File Storage
UPLOAD_DIR=./uploads
FILE_ENCRYPTION_KEY=file-encryption-key-here

# Admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=ChangeThisPassword123!

# Environment
ENVIRONMENT=development
DEBUG=True
```

**Generate secure keys**:
```bash
# On macOS/Linux:
openssl rand -hex 32

# On Windows (PowerShell):
# (Install OpenSSL or use Python)
python -c "import secrets; print(secrets.token_hex(32))"
```

### Step 6: Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Verify installation
npm list --depth=0
```

**Expected key packages**:
- react
- react-dom
- react-router-dom
- typescript
- tailwindcss
- axios
- recharts
- react-dropzone
- react-hook-form

### Step 7: Verify Setup

**Start backend**:
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Test API**:
```bash
# In a new terminal:
curl http://localhost:8000/health
# Expected: {"status": "healthy"}
```

**Start frontend**:
```bash
# In a new terminal:
cd frontend
npm run dev
```

**Expected output**:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

**Access application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## 📂 Project Structure (Once Set Up)

```
AI-Based Fake Identity & Document Screening System/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── documents.py
│   │   │   ├── reviews.py
│   │   │   └── admin.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   └── ...
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   └── ...
│   │   ├── services/
│   │   │   ├── ocr_service.py
│   │   │   ├── validation_service.py
│   │   │   ├── tampering_service.py
│   │   │   ├── face_service.py
│   │   │   └── risk_engine.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   └── utils/
│   ├── alembic/
│   │   └── versions/
│   ├── tests/
│   ├── uploads/
│   ├── main.py
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
├── docs/
│   └── [all .md files]
├── tests/
│   └── e2e/
├── .gitignore
└── README.md
```

---

## 🚀 Daily Development Workflow

### Starting Your Day

1. **Pull latest changes**:
   ```bash
   git pull origin main
   ```

2. **Check IMPLEMENTATION_STATUS.md**:
   - See what's done
   - See what you're working on
   - Check for blockers

3. **Start services**:
   ```bash
   # Terminal 1: Backend
   cd backend
   source venv/bin/activate  # or venv\Scripts\activate
   uvicorn main:app --reload
   
   # Terminal 2: Frontend
   cd frontend
   npm run dev
   
   # Terminal 3: Database (if needed)
   # PostgreSQL should be running as a service
   ```

### During Development

1. **Create feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Write code**:
   - Follow architecture in [ARCHITECTURE.md](ARCHITECTURE.md)
   - Refer to [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) for database
   - Refer to [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for API
   - Refer to [SECURITY.md](SECURITY.md) for security

3. **Write tests**:
   ```bash
   # Backend tests
   cd backend
   pytest tests/test_your_feature.py -v
   
   # Frontend tests
   cd frontend
   npm test
   ```

4. **Commit frequently**:
   ```bash
   git add .
   git commit -m "feat: implement OCR extraction for passports"
   ```

### Ending Your Day

1. **Update IMPLEMENTATION_STATUS.md**:
   - Mark completed tasks
   - Note blockers
   - Update progress

2. **Push changes**:
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create pull request** (if feature is complete):
   - Include description of changes
   - Reference relevant documentation
   - Request review

---

## 📝 Common Tasks

### Adding a New API Endpoint

1. **Define Pydantic schema** (`backend/app/schemas/`):
   ```python
   from pydantic import BaseModel
   
   class DocumentUploadRequest(BaseModel):
       document_type: str
       perform_face_verification: bool = False
   ```

2. **Create endpoint** (`backend/app/api/`):
   ```python
   from fastapi import APIRouter, Depends
   from app.core.security import get_current_user
   
   router = APIRouter()
   
   @router.post("/documents/upload")
   async def upload_document(
       request: DocumentUploadRequest,
       current_user: User = Depends(get_current_user)
   ):
       # Implementation
       pass
   ```

3. **Add to main app** (`backend/main.py`):
   ```python
   from app.api import documents
   
   app.include_router(documents.router, prefix="/api/v1", tags=["documents"])
   ```

4. **Write test** (`backend/tests/test_documents.py`):
   ```python
   def test_upload_document():
       response = client.post("/api/v1/documents/upload", ...)
       assert response.status_code == 201
   ```

5. **Update API_DOCUMENTATION.md**

### Adding a Database Table

1. **Create model** (`backend/app/models/`):
   ```python
   from sqlalchemy import Column, String, UUID
   from app.core.database import Base
   
   class NewTable(Base):
       __tablename__ = "new_table"
       
       id = Column(UUID, primary_key=True)
       name = Column(String(255), nullable=False)
   ```

2. **Create migration**:
   ```bash
   cd backend
   alembic revision --autogenerate -m "Add new_table"
   ```

3. **Review and edit migration** (`backend/alembic/versions/xxx_add_new_table.py`)

4. **Apply migration**:
   ```bash
   alembic upgrade head
   ```

5. **Update DATABASE_SCHEMA.md**

### Integrating an AI Model

1. **Research model** (see [AI_MODEL_DOCUMENTATION.md](AI_MODEL_DOCUMENTATION.md))

2. **Install dependencies**:
   ```bash
   pip install model-package
   pip freeze > requirements.txt
   ```

3. **Create service** (`backend/app/services/model_service.py`):
   ```python
   class ModelService:
       def __init__(self):
           # Load model
           pass
       
       def predict(self, input_data):
           # Inference
           pass
   ```

4. **Write tests with known inputs/outputs**

5. **Document limitations and accuracy**

6. **Update AI_MODEL_DOCUMENTATION.md**

---

## 🐛 Troubleshooting

### Backend won't start

**Error**: `ModuleNotFoundError: No module named 'fastapi'`  
**Solution**: Activate virtual environment and install dependencies
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**Error**: `sqlalchemy.exc.OperationalError: could not connect to database`  
**Solution**: Ensure PostgreSQL is running and DATABASE_URL is correct
```bash
# Check if PostgreSQL is running
# Windows: Services → PostgreSQL
# macOS: brew services list
# Linux: sudo systemctl status postgresql

# Test connection
psql -U postgres -d fraud_detection
```

**Error**: `ModuleNotFoundError: No module named 'app'`  
**Solution**: Run from correct directory
```bash
cd backend
uvicorn app.main:app --reload
# Or if main.py is in backend/:
uvicorn main:app --reload
```

### Frontend won't start

**Error**: `npm ERR! missing script: dev`  
**Solution**: Check package.json has "dev" script
```json
{
  "scripts": {
    "dev": "vite"
  }
}
```

**Error**: `Module not found` errors  
**Solution**: Install dependencies
```bash
cd frontend
rm -rf node_modules
npm install
```

### Database issues

**Error**: `relation "users" does not exist`  
**Solution**: Run migrations
```bash
cd backend
alembic upgrade head
```

**Error**: `password authentication failed`  
**Solution**: Check DATABASE_URL in .env
```env
DATABASE_URL=postgresql://username:password@localhost/fraud_detection
```

### PaddleOCR issues

**Error**: `OSError: cannot open resource`  
**Solution**: PaddleOCR downloads models on first run. Ensure internet connection and disk space.

**Error**: Slow OCR processing  
**Solution**: Normal on first run (model download). Subsequent runs are faster.

---

## 📚 Reference Documents

### For Backend Developers
1. [ARCHITECTURE.md](ARCHITECTURE.md) - System design
2. [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) - Database structure
3. [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API contracts
4. [SECURITY.md](SECURITY.md) - Security guidelines
5. [AI_MODEL_DOCUMENTATION.md](AI_MODEL_DOCUMENTATION.md) - AI integration

### For Frontend Developers
1. [ARCHITECTURE.md](ARCHITECTURE.md) - System design
2. [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - API endpoints
3. [SECURITY.md](SECURITY.md) - Security considerations

### For AI/ML Engineers
1. [AI_MODEL_DOCUMENTATION.md](AI_MODEL_DOCUMENTATION.md) - Model specs
2. [ARCHITECTURE.md](ARCHITECTURE.md) - Integration points
3. [PROJECT_SPEC.md](PROJECT_SPEC.md) - Requirements

### For Everyone
1. [README.md](README.md) - Project overview
2. [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) - Progress tracking
3. [PROJECT_SPEC.md](PROJECT_SPEC.md) - Requirements

---

## 💬 Getting Help

### Internal Resources
- **Documentation**: Read the relevant .md file first
- **Code Comments**: Check existing code for patterns
- **Git History**: See how similar features were implemented

### External Resources
- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
- **PaddleOCR**: https://github.com/PaddlePaddle/PaddleOCR
- **InsightFace**: https://github.com/deepinsight/insightface

### Team Communication
- **Daily standup**: Share progress, blockers
- **Code review**: Request review for all PRs
- **Documentation**: Update docs before asking

---

## ✅ Pre-Commit Checklist

Before every commit, verify:

- [ ] Code runs without errors
- [ ] Tests pass (`pytest` for backend, `npm test` for frontend)
- [ ] No hardcoded secrets (check with `git diff`)
- [ ] Code is formatted (`black backend/` for Python)
- [ ] Imports are organized
- [ ] Comments added for complex logic
- [ ] No `console.log()` or `print()` statements left for debugging
- [ ] [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) updated

---

## 🎯 Success Indicators

You're doing it right if:
- ✅ You read documentation before coding
- ✅ You write tests for new features
- ✅ You document design decisions
- ✅ You ask questions when unclear
- ✅ Your code is reviewed by teammates
- ✅ You update status documents

You need to adjust if:
- ❌ You're writing code without understanding requirements
- ❌ Features "work" but have no tests
- ❌ You're committing secrets or credentials
- ❌ Documentation is outdated
- ❌ You're blocked but haven't asked for help

---

## 🚦 Final Reminders

1. **Read documentation first** - It saves time
2. **Think before coding** - Understand the problem
3. **Test everything** - Bugs caught early are easy to fix
4. **Never fake AI** - Integrity over appearance
5. **Document as you go** - Future you will be grateful
6. **Ask for help** - Team succeeds together

**Welcome to the team. Let's build something great.**

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-XX  
**Next Review**: After Phase 1 completion
