# System Architecture

## Overview

This document defines the technical architecture for the AI-Based Intelligent Identity & Document Fraud Detection System. The architecture follows a modular, layered approach with clear separation of concerns.

## Architecture Principles

1. **Modularity**: Each AI component is independently testable and replaceable
2. **Separation of Concerns**: Clear boundaries between presentation, business logic, and data layers
3. **Security by Design**: Authentication, authorization, and encryption at every layer
4. **Fail-Safe**: Graceful degradation when AI modules encounter errors
5. **Explainability**: Every prediction must be traceable and explainable
6. **Privacy First**: Minimal data collection, secure deletion, access controls

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     CLIENT LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Browser    │  │  Mobile Web  │  │  Admin Panel │     │
│  │  (React/TS)  │  │  (Responsive)│  │   (Review)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │ HTTPS/TLS
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   API GATEWAY LAYER                         │
│  ┌────────────────────────────────────────────────────┐    │
│  │  FastAPI Application Server                        │    │
│  │  - Authentication Middleware (JWT)                 │    │
│  │  - Authorization (RBAC)                            │    │
│  │  - Rate Limiting                                   │    │
│  │  - Request Validation                              │    │
│  │  - CORS Configuration                              │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Document    │  │  Validation  │  │  Review      │     │
│  │  Service     │  │  Service     │  │  Service     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Risk        │  │  Report      │  │  Audit       │     │
│  │  Service     │  │  Service     │  │  Service     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     AI/ML LAYER                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  OCR Engine  │  │  Tampering   │  │  Face        │     │
│  │  (PaddleOCR) │  │  Detector    │  │  Verifier    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│  ┌──────────────┐  ┌──────────────┐                        │
│  │  Document    │  │  Image       │                        │
│  │  Classifier  │  │  Preprocessor│                        │
│  └──────────────┘  └──────────────┘                        │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   DATA LAYER                                │
│  ┌────────────────────────┐  ┌────────────────────────┐    │
│  │  PostgreSQL Database   │  │  File Storage          │    │
│  │  - Users               │  │  - Uploaded Documents  │    │
│  │  - Documents           │  │  - Generated Reports   │    │
│  │  - Screening Results   │  │  - Temp Processing     │    │
│  │  - Audit Logs          │  │                        │    │
│  └────────────────────────┘  └────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## Document Processing Pipeline

The core processing flow is designed as a sequential pipeline with early exit points:

```
┌─────────────────┐
│  Document       │
│  Upload         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐    Fail: Return error
│  Image Quality  ├───────► "Image quality insufficient"
│  Assessment     │
└────────┬────────┘
         │ Pass
         ▼
┌─────────────────┐
│  Document Type  │
│  Identification │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  OCR            │
│  Information    │
│  Extraction     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Document       │
│  Validation     │
│  (Rules-Based)  │
└────────┬────────┘
         │
         ├────────────────────────────┐
         │                            │
         ▼                            ▼
┌─────────────────┐          ┌─────────────────┐
│  Tampering      │          │  Face           │
│  Detection      │          │  Verification   │
│  (AI Model)     │          │  (AI Model)     │
└────────┬────────┘          └────────┬────────┘
         │                            │
         └────────────┬───────────────┘
                      │
                      ▼
           ┌─────────────────┐
           │  Multi-Signal   │
           │  Risk Engine    │
           └────────┬────────┘
                    │
                    ▼
           ┌─────────────────┐
           │  Screening      │
           │  Report         │
           │  Generation     │
           └────────┬────────┘
                    │
                    ▼
           ┌─────────────────┐
           │  Human Review   │
           │  (if flagged)   │
           └────────┬────────┘
                    │
                    ▼
           ┌─────────────────┐
           │  Audit Log      │
           │  Recording      │
           └─────────────────┘
```

### Pipeline Stage Details

#### 1. Image Quality Assessment
**Purpose**: Reject unusable images before expensive AI processing

**Checks**:
- Resolution: Minimum 600x800 pixels
- File size: 100KB - 10MB
- Format: JPEG, PNG only
- Brightness: 30-230 range (0-255 scale)
- Blur detection: Laplacian variance threshold
- Glare detection: Overexposed region analysis

**Output**: Pass/Fail with specific rejection reason

**Implementation**: OpenCV-based heuristics (no ML required)

---

#### 2. Document Type Identification
**Purpose**: Route document to appropriate OCR and validation logic

**Approach**: 
- **Phase 1 (MVP)**: User-provided document type (dropdown)
- **Phase 2 (Optional)**: CNN classifier (ResNet50 transfer learning)

**Output**: Document type enum + confidence score

**Document Types**:
- PASSPORT
- VISA
- NATIONAL_ID
- DRIVERS_LICENSE
- PERMIT

---

#### 3. OCR Information Extraction
**Purpose**: Extract structured fields from document image

**Technology**: PaddleOCR (multilingual support)

**Process**:
1. **Text Detection**: Locate text regions
2. **Text Recognition**: OCR each region
3. **Field Mapping**: Map detected text to structured fields using:
   - Spatial layout patterns
   - Keyword matching ("Passport No.", "Date of Birth")
   - MRZ parsing for passports (ICAO-9303)

**Output**: JSON structure with fields:
```json
{
  "document_type": "PASSPORT",
  "fields": {
    "full_name": {"value": "JOHN DOE", "confidence": 0.98},
    "passport_number": {"value": "X1234567", "confidence": 0.95},
    "date_of_birth": {"value": "1990-01-15", "confidence": 0.92},
    "expiry_date": {"value": "2030-01-15", "confidence": 0.94},
    "nationality": {"value": "USA", "confidence": 0.99},
    "mrz_line1": {"value": "...", "confidence": 0.97},
    "mrz_line2": {"value": "...", "confidence": 0.96}
  },
  "extraction_time_ms": 1250
}
```

**Error Handling**:
- Low confidence (<0.6): Flag field for human verification
- Missing required field: Set to null, flag in validation
- OCR timeout (>10s): Return partial results

---

#### 4. Document Validation
**Purpose**: Apply business rules and logical consistency checks

**Validation Types**:

**A. Format Validation**
- Date formats (YYYY-MM-DD, DD-MM-YYYY variants)
- Document number patterns (regex per document type)
- Country codes (ISO 3166-1 alpha-3)

**B. Logical Validation**
- Expiry date > issue date
- Age calculation from DOB
- MRZ checksum verification (passports)
- Cross-field consistency (MRZ vs VIZ)

**C. Business Rules**
- Document not expired
- Minimum validity remaining (e.g., 6 months for travel)
- Age restrictions (e.g., driving license minimum age)

**Output**: Validation result with issues
```json
{
  "valid": false,
  "issues": [
    {
      "field": "expiry_date",
      "severity": "ERROR",
      "message": "Document expired on 2024-01-15"
    },
    {
      "field": "mrz_checksum",
      "severity": "WARNING",
      "message": "MRZ checksum mismatch (calculated: 7, found: 8)"
    }
  ]
}
```

---

#### 5. Image Quality and Forensic Assessment
**Purpose**: Assess image quality and flag OBVIOUS issues (NOT sophisticated forgery detection)

**CRITICAL ARCHITECTURAL CHANGE**: 
After independent review, sophisticated tampering detection (ELA, noise analysis, deep learning) was determined to be:
- Scientifically unsound without appropriate training data
- Producing 40-60% false positives on legitimate documents
- Not transferable from general image manipulation to document forgery
- No suitable dataset available (IDNet contains IDs/licenses, not passports)

**Revised Approach - Quality Assessment Only**:

**Check 1: Image Resolution**
```python
if image_width < 1200 or image_height < 1600:
    flag "LOW_RESOLUTION" (severity: HIGH)
```

**Check 2: Blur Detection**
```python
laplacian_variance = cv2.Laplacian(gray_image, cv2.CV_64F).var()
if laplacian_variance < threshold:
    flag "BLURRY_IMAGE" (severity: MEDIUM)
```

**Check 3: Brightness/Lighting**
```python
mean_brightness = np.mean(gray_image)
if mean_brightness < 30 or mean_brightness > 230:
    flag "POOR_LIGHTING" (severity: MEDIUM)
```

**Check 4: Glare Detection**
```python
if detect_overexposed_regions(image, threshold=250):
    flag "GLARE_DETECTED" (severity: MEDIUM)
```

**Check 5: Obvious Visual Artifacts (Conservative)**
```python
# Only flag EXTREME anomalies
if detect_extreme_compression_artifacts():
    flag "COMPRESSION_ARTIFACTS" (severity: INFO, confidence: LOW)
```

**Output**:
```json
{
  "quality_assessment": {
    "status": "ACCEPTABLE" | "POOR" | "UNACCEPTABLE",
    "issues": [
      {
        "type": "LOW_RESOLUTION",
        "severity": "HIGH",
        "message": "Image resolution (800x1000) below minimum (1200x1600)",
        "impact": "May affect OCR accuracy and security feature inspection"
      }
    ],
    "forensic_note": "Quality assessment only - cannot detect sophisticated forgery",
    "disclaimer": "This module assesses image quality. It does NOT detect document forgery. Professional document alterations require expert forensic examination."
  }
}
```

**What This Module DOES**:
- ✅ Detects poor quality submissions that affect verification
- ✅ Flags technical issues (resolution, blur, lighting)
- ✅ Provides actionable feedback (re-scan, better lighting)

**What This Module DOES NOT Do**:
- ❌ Cannot detect sophisticated document forgeries
- ❌ Cannot detect professional text alterations
- ❌ Cannot detect photo replacement by skilled forger
- ❌ Cannot replace forensic document examiner
- ❌ Results are NOT "forgery detection" - they are "quality flags"

**Rationale for Change**:
1. ELA produces false positives on legitimate crops/edits
2. Noise analysis doesn't work on scanned documents
3. No training dataset for passport forgeries exists
4. Honest quality assessment is useful; unreliable forgery detection is harmful
5. Setting realistic expectations prevents misuse

**All quality flags require human expert review.**
    {
      "bbox": [120, 450, 300, 520],
      "reason": "High ELA variance",
      "severity": 0.82
    }
  ],
  "processing_time_ms": 3200
}
```

**Critical Caveat**: 
- Current models trained on general image forgeries, not document-specific
- High false positive rate expected
- Results must be presented as "suspicious indicators" not definitive proof

---

#### 6. Face Verification
**Purpose**: Compare document photo with reference image

**Technology**: Pre-trained ArcFace or FaceNet model

**Process**:
1. **Face Detection**: Detect face in document (MTCNN or RetinaFace)
2. **Face Detection**: Detect face in reference image
3. **Embedding Extraction**: Generate 512-D face embeddings
4. **Similarity Calculation**: Cosine similarity between embeddings
5. **Threshold Decision**: Compare against calibrated threshold

**Thresholds** (to be calibrated):
- Similarity > 0.70: High confidence match
- Similarity 0.50-0.70: Medium confidence (flag for review)
- Similarity < 0.50: No match

**Edge Cases**:
- No face detected: Flag as "unable to verify"
- Multiple faces detected: Flag for manual review
- Poor image quality: Flag with quality warning
- Different pose/angle: Lower confidence threshold

**Output**:
```json
{
  "match": true,
  "similarity_score": 0.78,
  "confidence": "HIGH",
  "document_face_quality": 0.92,
  "reference_face_quality": 0.88,
  "warnings": []
}
```

**Privacy Note**: 
- Face embeddings are not stored
- Reference images deleted after processing
- Explicit consent required from user

---

#### 7. Structured Document Assessment (NOT Risk Scoring)
**Purpose**: Generate structured findings by category for human review

**CRITICAL ARCHITECTURAL CHANGE**:
After independent review, the arbitrary weighted risk score was determined to be:
- Mathematically invalid without calibration data (we have zero real fraud cases)
- False precision (confidence intervals meaningless without ground truth)
- Mixing unrelated signal types (quality issues vs. fraud indicators)
- Implying calibrated fraud probability when none exists

**Revised Approach - Structured Assessment**:

```python
class DocumentAssessment:
    """
    Multi-signal document assessment
    Does NOT output a single risk score
    Outputs structured findings by category
    """
    
    def assess_document(self, document_data: dict) -> dict:
        return {
            "assessment_id": uuid.uuid4(),
            "document_id": document_data["id"],
            "timestamp": datetime.utcnow(),
            
            # 1. IMAGE QUALITY ASSESSMENT
            "image_quality": {
                "status": "ACCEPTABLE" | "POOR" | "UNACCEPTABLE",
                "issues": [
                    {"type": "LOW_RESOLUTION", "severity": "HIGH"},
                    {"type": "BLUR", "severity": "MEDIUM"}
                ],
                "impact": "May affect OCR accuracy and security feature inspection"
            },
            
            # 2. OCR RESULTS
            "ocr_extraction": {
                "status": "COMPLETE" | "PARTIAL" | "FAILED",
                "confidence": {
                    "overall": 0.94,
                    "per_field": {
                        "passport_number": 0.98,
                        "name": 0.95,
                        "dob": 0.89  # Low confidence - flagged
                    }
                },
                "flags": [
                    {
                        "field": "dob",
                        "issue": "LOW_CONFIDENCE",
                        "confidence": 0.89,
                        "action": "MANUAL_VERIFICATION_REQUIRED"
                    }
                ]
            },
            
            # 3. DOCUMENT VALIDATION
            "validation": {
                "status": "PASSED" | "FAILED" | "WARNINGS",
                "checks": [
                    {
                        "check": "MRZ_CHECKSUM",
                        "result": "PASSED",
                        "severity": "CRITICAL"
                    },
                    {
                        "check": "EXPIRY_DATE",
                        "result": "WARNING",
                        "message": "Document expires in 45 days",
                        "severity": "INFO"
                    }
                ],
                "critical_failures": 0,
                "warnings": 1
            },
            
            # 4. FORENSIC ASSESSMENT (Quality Only)
            "forensic_assessment": {
                "performed": True,
                "disclaimer": "Quality assessment only - cannot detect sophisticated forgery",
                "findings": [
                    {
                        "type": "IMAGE_QUALITY_FLAG",
                        "description": "Uneven lighting in photo region",
                        "confidence": "LOW",
                        "interpretation": "May indicate poor capture conditions",
                        "action": "VISUAL_INSPECTION_RECOMMENDED"
                    }
                ],
                "status": "QUALITY_ISSUES_NOTED"
            },
            
            # 5. FACE VERIFICATION (IF PERFORMED)
            "face_verification": {
                "performed": True,
                "result": "MATCH" | "NO_MATCH" | "UNCERTAIN" | "NOT_PERFORMED",
                "similarity": 0.78,
                "confidence": "HIGH" | "MEDIUM" | "LOW",
                "interpretation": "High confidence match - faces likely same person"
            },
            
            # 6. OVERALL RECOMMENDATION (NOT A SCORE)
            "recommendation": {
                "action": "APPROVE" | "REVIEW" | "REJECT" | "REQUEST_INFO",
                "reasoning": [
                    "Document validation passed all critical checks",
                    "MRZ checksum verified",
                    "OCR confidence acceptable (avg 0.94)",
                    "One age consistency warning requires review"
                ],
                "review_priority": "STANDARD" | "PRIORITY",
                "suggested_checks": [
                    "Visual inspection of photo region",
                    "Verify age appearance matches document age"
                ]
            },
            
            # 7. HUMAN DECISION REQUIREMENT
            "requires_human_decision": True,  # ALWAYS TRUE in MVP
            "auto_approve_eligible": False,   # NEVER auto-approve
            
            # 8. HONEST CONFIDENCE STATEMENT
            "system_confidence": {
                "assessment_type": "PRELIMINARY",
                "limitations": [
                    "Quality assessment only - cannot detect sophisticated forgery",
                    "No comparison with known forgery patterns available",
                    "OCR confidence does not guarantee document authenticity",
                    "System has not been validated on real fraud cases"
                ],
                "recommendation": "All findings require expert human verification"
            }
        }
```

**What This Provides**:
- ✅ Clear status for each check (PASSED/FAILED/UNCERTAIN/NOT_PERFORMED)
- ✅ Explicit confidence levels (HIGH/MEDIUM/LOW) with meaning
- ✅ Action-oriented recommendations for reviewers
- ✅ Honest limitations stated upfront
- ✅ Structured findings - not a single meaningless number

**What This Does NOT Provide**:
- ❌ No "risk score" (0-100) - false precision
- ❌ No "confidence intervals" - no ground truth to calibrate
- ❌ No "Low/Medium/High Risk" categories - no fraud baseline
- ❌ No weighted aggregation of arbitrary signals

**Rationale for Change**:
1. We have zero real forgery cases to validate weights against
2. Arbitrary weights (0.15, 0.30...) imply precision we don't have
3. Current design mixed quality issues with fraud indicators
4. Structured findings are more actionable for human reviewers
5. Honest: "This check passed, that failed" vs. fake precision

**All assessments require human review and decision-making.**
```json
{
  "risk_score": 72,
  "risk_category": "HIGH",
  "confidence_interval": [68, 76],
  "contributing_factors": [
    {
      "factor": "tampering_detection",
      "score": 0.73,
      "weight": 0.35,
      "contribution": 25.5
    },
    {
      "factor": "validation_errors",
      "score": 0.67,
      "weight": 0.30,
      "contribution": 20.1
    }
  ],
  "recommendation": "MANUAL_REVIEW"
}
```

---

#### 8. Screening Report Generation
**Purpose**: Create human-readable and machine-parseable report

**Report Components**:

1. **Executive Summary**
   - Risk score and category
   - Recommended action
   - Key findings (top 3 issues)

2. **Document Information**
   - Extracted fields with confidence scores
   - Document type and country

3. **Validation Results**
   - All validation checks (passed/failed)
   - Detailed error messages

4. **AI Analysis**
   - Tampering detection results with visual overlays
   - Face verification results
   - Confidence scores for each module

5. **Visual Evidence**
   - Original document image
   - Annotated image (highlighted suspicious regions)
   - Face comparison (if applicable)

6. **Audit Information**
   - Submission timestamp
   - Processing duration
   - System version
   - Cryptographic hash of original document

**Export Formats**:
- **JSON**: Machine-readable for API integration
- **PDF**: Human-readable with embedded images
- **HTML**: Web preview

---

#### 9. Human Review Interface
**Purpose**: Enable human decision-making on ALL documents

**CRITICAL PRINCIPLE**: System NEVER autonomously approves or rejects. All decisions require human judgment.

**Features**:
- Display ALL document assessments (not just "flagged" high-risk)
- Show structured findings from each module
- Present evidence and reasoning for all flags
- Enable reviewers to make final decision: APPROVE / REJECT / REQUEST_INFO / ESCALATE
- Capture reviewer notes and decision rationale
- Record reviewer agreement/disagreement with system recommendation
- Support side-by-side comparison with reference documents
- Zoom and pan for detailed visual inspection

**Explicitly Prohibited in MVP**:
- ❌ System NEVER autonomously approves a document
- ❌ System NEVER autonomously rejects a person  
- ❌ System NEVER makes immigration decisions
- ❌ No "auto-approve for low risk"
- ❌ No "bypass human review"

**Workflow**:
1. Queue management (priority: validation failures → quality issues → standard)
2. Document assessment display with all module findings
3. Human reviewer makes decision based on assessment + expertise
4. Decision and rationale recorded
5. Audit trail updated

**Rationale**: This is a decision-support tool. Humans make decisions, system provides information.

---

#### 10. Secure Audit Trail
**Purpose**: Maintain tamper-evident log of all operations

**Logged Events**:
- Document upload (timestamp, user, file hash)
- AI processing results
- Human review decisions
- System errors and warnings
- Access to sensitive records

**Integrity Verification**:
- Each log entry includes SHA-256 hash
- Hash chain linking entries
- Periodic integrity checks

**Retention Policy**:
- Active records: 90 days
- Archived records: Configurable (30-365 days)
- Secure deletion after retention period

---

## Technology Stack Details

### Frontend
- **Framework**: React 18+ with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Context API + Hooks
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Routing**: React Router
- **Form Handling**: React Hook Form
- **File Upload**: React Dropzone

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **API Documentation**: Automatic OpenAPI (Swagger)
- **Validation**: Pydantic models
- **ORM**: SQLAlchemy 2.0
- **Migration**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Background Jobs**: Celery (optional for MVP, async for now)

### AI/ML
- **Deep Learning**: PyTorch 2.0+
- **Computer Vision**: OpenCV 4.8+
- **OCR**: PaddleOCR
- **Face Recognition**: InsightFace (ArcFace implementation)
- **Image Processing**: Pillow, scikit-image
- **Model Serving**: FastAPI endpoints (no separate serving layer for MVP)

### Database
- **RDBMS**: PostgreSQL 15+
- **Connection Pooling**: SQLAlchemy pooling
- **Migrations**: Alembic

### Infrastructure
- **Storage**: Local filesystem (MVP), S3-compatible for production
- **Logging**: Python logging module → structured JSON logs
- **Environment**: .env files (python-dotenv)
- **Process Management**: Uvicorn (ASGI server)

### Development Tools
- **Testing**: pytest, pytest-asyncio
- **Code Quality**: black, isort, mypy, pylint
- **API Testing**: pytest with httpx
- **Frontend Testing**: Jest, React Testing Library (optional)

---

## Security Architecture

### Authentication Flow

```
Client                  API Server              Database
  │                         │                       │
  │  POST /auth/login       │                       │
  ├────────────────────────►│                       │
  │  {email, password}      │  Query user           │
  │                         ├──────────────────────►│
  │                         │  User record          │
  │                         │◄──────────────────────┤
  │                         │  Verify password      │
  │                         │  (bcrypt)             │
  │  JWT token              │                       │
  │◄────────────────────────┤                       │
  │                         │                       │
  │  GET /documents         │                       │
  │  Authorization: Bearer  │                       │
  │  <JWT>                  │                       │
  ├────────────────────────►│  Validate JWT         │
  │                         │  Extract user ID      │
  │                         │  Check permissions    │
  │  Document list          │                       │
  │◄────────────────────────┤                       │
```

### Authorization Model (RBAC)

**Roles**:

1. **OPERATOR**
   - Upload documents
   - View own submissions
   - Basic report access

2. **REVIEWER**
   - All OPERATOR permissions
   - Access review queue
   - Override AI decisions
   - View all documents

3. **ADMIN**
   - All REVIEWER permissions
   - User management
   - System configuration
   - Full audit log access
   - Export data

**Permission Matrix**:

| Resource             | OPERATOR | REVIEWER | ADMIN |
|---------------------|----------|----------|-------|
| Upload Document     | ✓        | ✓        | ✓     |
| View Own Documents  | ✓        | ✓        | ✓     |
| View All Documents  | ✗        | ✓        | ✓     |
| Review Queue        | ✗        | ✓        | ✓     |
| Override AI         | ✗        | ✓        | ✓     |
| Audit Logs          | ✗        | Limited  | ✓     |
| User Management     | ✗        | ✗        | ✓     |
| System Config       | ✗        | ✗        | ✓     |

### Data Encryption

**In Transit**:
- HTTPS/TLS 1.3 for all API communication
- Secure WebSocket (WSS) for real-time updates (if implemented)

**At Rest**:
- Database encryption: PostgreSQL transparent data encryption
- File storage encryption: AES-256
- Sensitive fields: Additional application-level encryption (e.g., fernet)

**Key Management**:
- Environment variables for MVP
- Key rotation policy defined
- Secrets manager recommended for production (AWS Secrets Manager, HashiCorp Vault)

### Input Validation & Sanitization

**File Upload**:
- Whitelist MIME types (image/jpeg, image/png)
- Maximum file size: 10 MB
- Virus scanning (optional, recommended for production)
- Filename sanitization (remove special characters)

**API Inputs**:
- Pydantic validation on all request bodies
- SQL injection prevention (parameterized queries via ORM)
- XSS prevention (React escapes by default, validate on backend)
- CSRF protection (SameSite cookies, CSRF tokens)

---

## Database Schema

See `DATABASE_SCHEMA.md` for detailed schema design.

**Core Tables**:
- `users` - User accounts and roles
- `documents` - Uploaded document metadata
- `screening_results` - AI analysis results
- `human_reviews` - Manual review decisions
- `audit_logs` - System audit trail

---

## API Design

See `API_DOCUMENTATION.md` for complete API specification.

**Key Endpoints**:

```
POST   /auth/register              Create user account
POST   /auth/login                 Authenticate user
POST   /auth/refresh               Refresh JWT token

POST   /documents/upload           Upload document for screening
GET    /documents/{id}             Get document details
GET    /documents/{id}/report      Get screening report
POST   /documents/{id}/review      Submit human review

GET    /queue/review               Get documents pending review
POST   /queue/assign               Assign document to reviewer

GET    /audit/logs                 Query audit logs (admin only)
```

---

## Deployment Architecture (Future)

For the MVP, we deploy as a monolithic application. Future production deployment:

```
                    ┌─────────────┐
                    │   Load      │
                    │   Balancer  │
                    └──────┬──────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐       ┌────▼────┐      ┌────▼────┐
    │  API    │       │  API    │      │  API    │
    │ Server 1│       │ Server 2│      │ Server 3│
    └────┬────┘       └────┬────┘      └────┬────┘
         │                 │                 │
         └─────────────────┼─────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐       ┌────▼────┐      ┌────▼────┐
    │  AI     │       │  AI     │      │  AI     │
    │ Worker 1│       │ Worker 2│      │ Worker 3│
    │ (GPU)   │       │ (GPU)   │      │ (GPU)   │
    └─────────┘       └─────────┘      └─────────┘
```

---

## Performance Considerations

### Optimization Targets

| Component           | Target Time  | Notes                          |
|---------------------|--------------|--------------------------------|
| Image Quality Check | <500ms       | CPU-only, heuristics           |
| OCR Extraction      | <3s          | PaddleOCR on CPU               |
| Tampering Detection | <5s          | Most expensive AI operation    |
| Face Verification   | <2s          | Pretrained model inference     |
| Total Processing    | <15s (goal)  | Excludes queue wait time       |

### Caching Strategy

- **Model Loading**: Load AI models once at startup, keep in memory
- **Static Assets**: CDN for frontend assets
- **API Responses**: Cache read-only endpoints (e.g., reference data)

### GPU Utilization

- **MVP**: CPU-only (acceptable for demo scale)
- **Production**: GPU required for real-time processing
  - NVIDIA GPU with CUDA support
  - Batch inference to maximize throughput

---

## Monitoring & Observability

### Metrics to Track

**Performance Metrics**:
- Request latency (p50, p95, p99)
- Processing time per AI module
- Database query times
- Error rates

**Business Metrics**:
- Documents processed per hour
- Risk score distribution
- Human review rate
- False positive/negative rates (if ground truth available)

**System Metrics**:
- CPU/Memory/GPU utilization
- Disk space usage
- API rate limits

### Logging Strategy

**Log Levels**:
- DEBUG: Detailed diagnostic information
- INFO: General operational messages
- WARNING: Unexpected but handled situations
- ERROR: Errors requiring attention
- CRITICAL: System-level failures

**Structured Logging** (JSON format):
```json
{
  "timestamp": "2025-01-15T10:30:45.123Z",
  "level": "INFO",
  "service": "document_processor",
  "user_id": "user_12345",
  "document_id": "doc_67890",
  "event": "ocr_completed",
  "duration_ms": 2847,
  "fields_extracted": 12
}
```

---

## Disaster Recovery

**Backup Strategy**:
- Database: Daily automated backups
- File storage: Versioned backups
- Configuration: Version controlled

**Recovery Procedures**:
- Database restore: <1 hour RTO
- Application redeployment: <30 minutes
- Data loss tolerance: Maximum 24 hours

---

## Scalability Roadmap

**Phase 1 (MVP)**: Single-server deployment
- 10-50 documents/hour
- 10 concurrent users

**Phase 2 (Pilot)**: Horizontal scaling
- Load-balanced API servers
- Dedicated AI workers
- 100-500 documents/hour
- 50 concurrent users

**Phase 3 (Production)**: Full scalability
- Auto-scaling groups
- Distributed AI inference
- CDN integration
- 1000+ documents/hour
- 500+ concurrent users

---

## Open Questions & Design Decisions Needed

1. **Synthetic vs Real Training Data**: 
   - Use synthetic datasets (IDNet) or attempt real data collection?
   - **Recommendation**: Synthetic for MVP, clearly document limitations

2. **Deep Learning Tampering Model**:
   - Implement deep learning forgery detection or use traditional forensics only?
   - **Recommendation**: Traditional forensics for MVP, DL if time permits

3. **Face Verification Consent**:
   - Require explicit consent checkbox or implicit consent via upload?
   - **Recommendation**: Explicit checkbox for transparency

4. **Background Job Processing**:
   - Use Celery/Redis for async processing or FastAPI background tasks?
   - **Recommendation**: FastAPI async for MVP, Celery for production

5. **Report Storage Duration**:
   - How long to retain screening reports?
   - **Recommendation**: 90 days default, configurable per deployment

---

## Next Steps

1. Create detailed database schema (see DATABASE_SCHEMA.md)
2. Define API contracts (see API_DOCUMENTATION.md)
3. Document AI model requirements (see AI_MODEL_DOCUMENTATION.md)
4. Set up development environment
5. Begin Phase 1 implementation

---

**Document Version**: 2.0 (Major Revision - Post Critical Review)  
**Last Updated**: 2025-01-16  
**Status**: Revised Architecture - Approved for Phase 2  
**Previous Version**: 1.0 (Contained unrealistic tampering detection, arbitrary risk scoring)  
**Next Review**: After Phase 2 implementation

**Major Architectural Changes**:
1. Tampering detection replaced with image quality assessment
2. Risk scoring engine replaced with structured assessment
3. Scope reduced to passport-only for MVP
4. All autonomous decision-making removed
5. Honest limitations documented throughout
