# AI-Based Intelligent Identity & Document Fraud Detection System

**Smart India Hackathon 2026 - Problem Statement ID: SIH26188**

An AI-powered document screening platform that automatically analyzes identity and travel documents, detects signs of tampering or forgery, validates information against rules and databases, and generates risk scores to assist personnel in making faster and more accurate decisions.

---

## 🎯 Project Overview

This system addresses the challenge faced by immigration and border control personnel who process thousands of identity documents daily. Manual inspection is time-consuming, error-prone, and difficult to scale. Our solution provides AI-assisted screening while maintaining human oversight for critical decisions.

### Key Features

✅ **Automated Document Processing**: Complete pipeline from upload to risk assessment  
✅ **Multi-Modal AI Analysis**: OCR, tampering detection, face verification  
✅ **Explainable Risk Scoring**: Transparent decision-making with visual evidence  
✅ **Human Review Workflow**: AI assists, humans decide  
✅ **Secure Audit Trail**: Cryptographic integrity verification  
✅ **Privacy-First Design**: Minimal data retention, encryption, access controls  

---

## 📋 Supported Document Types

1. **Passports** (ICAO-9303 compliant with MRZ parsing)
2. **Visas** (various formats)
3. **National Identity Cards**
4. **Driving Licences**
5. **Permits** (travel, work, residence)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                            │
│          React + TypeScript + Tailwind CSS                  │
└─────────────────────────────────────────────────────────────┘
                            │ HTTPS/TLS
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   API GATEWAY LAYER                         │
│       FastAPI + JWT Auth + RBAC + Rate Limiting            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                      │
│    Document Processing Pipeline + Risk Scoring Engine       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     AI/ML LAYER                             │
│   PaddleOCR + Tampering Detection + InsightFace (ArcFace)  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   DATA LAYER                                │
│         PostgreSQL + Encrypted File Storage                 │
└─────────────────────────────────────────────────────────────┘
```

**Processing Pipeline**:
```
Document Upload → Quality Check → Type ID → OCR Extraction 
  → Validation → Tampering Detection → Face Verification 
  → Risk Scoring → Report Generation → Human Review → Audit Log
```

---

## 🛠️ Technology Stack

### Frontend
- **Framework**: React 18+ with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Context API + Hooks
- **Charts**: Recharts
- **HTTP Client**: Axios
- **File Upload**: React Dropzone

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **API Documentation**: Automatic OpenAPI (Swagger)
- **Validation**: Pydantic models
- **ORM**: SQLAlchemy 2.0
- **Migration**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt

### AI/ML
- **Deep Learning**: PyTorch 2.0+
- **Computer Vision**: OpenCV 4.8+
- **OCR**: PaddleOCR
- **Face Recognition**: InsightFace (ArcFace)
- **Image Processing**: Pillow, scikit-image

### Database
- **RDBMS**: PostgreSQL 15+
- **Connection Pooling**: SQLAlchemy pooling

### Infrastructure
- **Storage**: Local filesystem (MVP), S3-compatible (production)
- **Logging**: Structured JSON logs
- **Environment**: .env files (python-dotenv)
- **Process Management**: Uvicorn (ASGI server)

---

## 📚 Documentation

### Core Documentation
- **[PROJECT_SPEC.md](PROJECT_SPEC.md)** - Complete problem statement, requirements, and success criteria
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Detailed system architecture and design decisions
- **[DATABASE_SCHEMA.md](DATABASE_SCHEMA.md)** - Database schema with indexes and constraints
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - Complete REST API specification
- **[AI_MODEL_DOCUMENTATION.md](AI_MODEL_DOCUMENTATION.md)** - AI model selection, datasets, and limitations
- **[SECURITY.md](SECURITY.md)** - Security architecture, threat model, and controls
- **[IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)** - Current implementation progress

### Additional Documentation (To Be Created)
- **KNOWN_LIMITATIONS.md** - System limitations and known issues
- **DEPLOYMENT_GUIDE.md** - Deployment instructions for production
- **USER_MANUAL.md** - End-user documentation

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- Git

### Installation

#### 1. Clone Repository
```bash
git clone <repository-url>
cd "AI-Based Fake Identity & Document Screening System"
```

#### 2. Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### 3. Database Setup
```bash
# Create PostgreSQL database
createdb fraud_detection

# Run migrations
alembic upgrade head

# Seed initial data (admin user, config)
python scripts/seed_data.py
```

#### 4. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your configuration
```

#### 5. Frontend Setup
```bash
cd frontend
npm install
```

### Running the Application

#### Development Mode

**Backend**:
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend**:
```bash
cd frontend
npm run dev
```

**Access**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/docs

---

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest -v
pytest --cov=app tests/  # With coverage
```

### Frontend Tests
```bash
cd frontend
npm test
```

### End-to-End Tests
```bash
cd tests/e2e
playwright test
```

---

## 🔒 Security

This system handles highly sensitive identity information. Security is a core design principle.

**Key Security Features**:
- JWT-based authentication with role-based access control
- Password hashing with bcrypt
- File upload validation and sandboxing
- SQL injection prevention via ORM
- XSS protection via React and input sanitization
- Encrypted data at rest and in transit (HTTPS/TLS)
- Cryptographic audit trail with hash chain
- Rate limiting and CORS protection

**See [SECURITY.md](SECURITY.md) for complete security documentation.**

**To report security vulnerabilities**: security@example.com

---

## 🤖 AI Components

### 1. OCR Information Extraction
- **Technology**: PaddleOCR (multilingual support)
- **Features**: Text detection, recognition, MRZ parsing
- **Accuracy Target**: >90% field extraction accuracy
- **Status**: ✅ Design Complete, ❌ Not Implemented

### 2. Document Validation
- **Approach**: Rule-based validation
- **Checks**: Format, logical consistency, MRZ checksum, expiry
- **Status**: ✅ Design Complete, ❌ Not Implemented

### 3. Tampering Detection
- **Approach**: Hybrid ensemble (ELA + Noise Analysis + Deep Learning)
- **Techniques**: Error Level Analysis, noise inconsistency, JPEG artifacts
- **Deep Learning**: Optional Phase 2 (fine-tuned on IDNet dataset)
- **Accuracy Target**: AUC >0.75 (on synthetic data)
- **Status**: ✅ Design Complete, ❌ Not Implemented
- **⚠️ Limitation**: Trained on synthetic forgeries; real-world generalization unknown

### 4. Face Verification
- **Technology**: InsightFace (ArcFace with ResNet-100)
- **Features**: Face detection (RetinaFace), embedding extraction, similarity scoring
- **Accuracy**: 99.8% on LFW benchmark
- **Thresholds**: High confidence >0.70, Medium 0.50-0.70
- **Status**: ✅ Design Complete, ❌ Not Implemented
- **Privacy**: Face embeddings NOT stored; reference images deleted after verification

### 5. Multi-Signal Risk Engine
- **Approach**: Weighted scoring from all AI modules
- **Output**: Risk score (0-100), risk category (LOW/MEDIUM/HIGH), recommendation
- **Explainability**: Contributing factors with visual evidence
- **Status**: ✅ Design Complete, ❌ Not Implemented

**See [AI_MODEL_DOCUMENTATION.md](AI_MODEL_DOCUMENTATION.md) for detailed AI architecture.**

---

## 📊 Current Status

**Project Phase**: Phase 0 - Foundation & Design (10% complete)

**Completed**:
- ✅ Comprehensive documentation (7 documents)
- ✅ Architecture design
- ✅ Database schema design
- ✅ API specification
- ✅ AI model research and selection
- ✅ Security threat model and controls

**In Progress**:
- 🚧 Project directory structure setup
- 🚧 Development environment configuration

**Next Steps**:
1. Set up project directory structure
2. Initialize Git repository
3. Configure Python virtual environment and dependencies
4. Set up PostgreSQL database
5. Implement authentication system
6. Build file upload and storage
7. Begin OCR integration

**See [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) for detailed progress tracking.**

---

## 🗺️ Development Roadmap

### Phase 1: Foundation (Weeks 1-2)
- Project structure and environment setup
- Database schema implementation
- Authentication system (JWT, RBAC)
- File upload and storage
- Basic API endpoints
- Frontend scaffolding

### Phase 2: OCR & Validation (Weeks 3-4)
- PaddleOCR integration
- MRZ parsing for passports
- Field extraction for 5 document types
- Document validation logic
- Image quality checks
- Unit testing

### Phase 3: AI Models (Weeks 5-6)
- Face verification (InsightFace integration)
- Tampering detection (traditional techniques)
- Risk scoring engine
- Model evaluation and calibration

### Phase 4: Integration & UI (Weeks 7-8)
- Frontend-backend integration
- Screening report generation (JSON, PDF)
- Human review interface
- Audit trail implementation
- UI polish

### Phase 5: Testing & Demo (Weeks 9-10)
- End-to-end testing
- Security audit
- Performance optimization
- Demo preparation
- Documentation finalization

---

## ⚠️ Known Limitations

### Technical Limitations

1. **Tampering Detection**:
   - Models trained on synthetic forgeries (IDNet, SIDTD datasets)
   - Real-world forgery generalization is uncertain
   - High false positive rate expected
   - Results are "suspicious indicators" not definitive proof

2. **Face Verification**:
   - Accuracy decreases with aging (5+ years)
   - Sensitive to pose, lighting, occlusions
   - Potential demographic bias (requires fairness testing)

3. **OCR Accuracy**:
   - Struggles with handwritten text
   - Poor quality images reduce accuracy
   - Non-standard document layouts may fail

4. **System Scope**:
   - Prototype for demonstration purposes
   - Not validated on real fraudulent documents
   - Requires human review for critical decisions
   - Not intended for fully automated decision-making

### MVP Trade-offs

- No multi-factor authentication (recommended for production)
- In-memory JWT blacklist (use Redis in production)
- Local file storage (use S3 with encryption in production)
- Limited deep learning models (Phase 2 optional)
- CPU-only processing (GPU recommended for production scale)

**AI predictions are advisory only. All high-risk decisions require human review.**

---

## 🧑‍💻 Contributing

### Development Workflow

1. **Create feature branch**: `git checkout -b feature/your-feature-name`
2. **Make changes**: Follow code style guidelines
3. **Write tests**: Ensure tests pass
4. **Commit**: Use clear, descriptive commit messages
5. **Push**: `git push origin feature/your-feature-name`
6. **Pull request**: Submit for review

### Code Style

**Python**:
- Follow PEP 8
- Use type hints
- Use `black` formatter
- Use `mypy` for type checking
- Run `pylint` for linting

**TypeScript/React**:
- Follow Airbnb style guide
- Use functional components with hooks
- Use TypeScript strict mode
- Run `eslint` for linting

### Pre-commit Checklist

- [ ] All tests pass
- [ ] No hardcoded secrets or credentials
- [ ] Code is formatted and linted
- [ ] Documentation updated
- [ ] Security considerations addressed
- [ ] IMPLEMENTATION_STATUS.md updated

---

## 📄 License

**[To be determined]**

This project is developed for Smart India Hackathon 2026.

---

## 👥 Team

**[Team Name]**
- **Team Lead**: [Name] - [Role]
- **Backend Developer**: [Name]
- **Frontend Developer**: [Name]
- **AI/ML Engineer**: [Name]
- **Security Specialist**: [Name]
- **Documentation**: [Name]

---

## 📧 Contact

- **Email**: team@example.com
- **GitHub**: [repository-url]
- **Demo**: [demo-url] (when available)
- **Documentation**: [docs-url] (when available)

---

## 🙏 Acknowledgments

- **Smart India Hackathon** for the problem statement
- **PaddlePaddle** for PaddleOCR
- **InsightFace** for ArcFace face verification
- **FastAPI** framework
- **React** framework
- Research datasets: IDNet, SIDTD, LFW, AgeDB-30

---

## 📖 References

### Research Papers
- [IDNet: Identity Document Analysis Dataset](https://arxiv.org/pdf/2408.01690v2)
- [SIDTD: Synthetic ID and Travel Documents](https://arxiv.org/html/2401.01858v1)
- [DF-Net: Image Forgery Detection](https://arxiv.org/pdf/2503.22398.pdf)
- [ArcFace: Additive Angular Margin Loss](https://www.insightface.ai/)

### Standards
- **ICAO Doc 9303**: Machine Readable Travel Documents
- **ISO/IEC 19794-5**: Biometric Face Image Data
- **NIST SP 800-63-3**: Digital Identity Guidelines

### Open Source Tools
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
- [InsightFace](https://github.com/deepinsight/insightface)
- [FastAPI](https://fastapi.tiangolo.com/)
- [React](https://react.dev/)

---

**Project Status**: Initial Architecture Phase  
**Last Updated**: 2025-01-XX  
**Version**: 0.1.0-alpha

---

## 🎯 Remember

> "This is not just a coding exercise. This is a demonstration of engineering excellence, critical thinking, and responsible AI development. Build the right system, not merely a finished-looking system."

**Think. Question. Research. Test. Document. Deliver.**
