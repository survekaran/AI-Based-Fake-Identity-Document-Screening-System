# Database Schema Design

## Overview

This document defines the PostgreSQL database schema for the AI-Based Intelligent Identity & Document Fraud Detection System.

## Design Principles

1. **Normalization**: 3NF where practical, denormalization for performance where justified
2. **Audit Trail**: Timestamps and user tracking on all mutable tables
3. **Soft Deletes**: Use `deleted_at` timestamps instead of hard deletes for important records
4. **UUIDs**: Use UUIDs for primary keys to prevent enumeration attacks
5. **Indexes**: Strategic indexing for common query patterns
6. **Constraints**: Enforce data integrity at database level

---

## Entity-Relationship Diagram

```
┌──────────────┐         ┌──────────────┐         ┌──────────────────┐
│    users     │         │  documents   │         │ screening_results│
│──────────────│         │──────────────│         │──────────────────│
│ id (PK)      │◄───────┤│ id (PK)      │├───────►│ id (PK)          │
│ email        │         │ user_id (FK) │         │ document_id (FK) │
│ role         │         │ type         │         │ risk_score       │
│ ...          │         │ status       │         │ ocr_data (JSON)  │
└──────────────┘         │ ...          │         │ ...              │
                         └──────┬───────┘         └──────────────────┘
                                │
                                │
                         ┌──────▼───────┐
                         │human_reviews │
                         │──────────────│
                         │ id (PK)      │
                         │ document_id  │
                         │ reviewer_id  │
                         │ decision     │
                         │ ...          │
                         └──────────────┘

┌──────────────┐
│  audit_logs  │
│──────────────│
│ id (PK)      │
│ user_id (FK) │
│ event_type   │
│ resource_id  │
│ ...          │
└──────────────┘
```

---

## Table Definitions

### 1. users

Stores user accounts and authentication information.

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('OPERATOR', 'REVIEWER', 'ADMIN')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT valid_email CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

CREATE INDEX idx_users_email ON users(email) WHERE deleted_at IS NULL;
CREATE INDEX idx_users_role ON users(role) WHERE deleted_at IS NULL;
```

**Columns**:
- `id`: Primary key (UUID)
- `email`: Unique email address
- `password_hash`: bcrypt hashed password
- `full_name`: User's full name
- `role`: OPERATOR | REVIEWER | ADMIN
- `is_active`: Account status (for suspension)
- `email_verified`: Email verification status
- `last_login_at`: Last login timestamp
- `created_at`, `updated_at`, `deleted_at`: Audit timestamps

---

### 2. documents

Stores metadata about uploaded documents.

```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Document information
    document_type VARCHAR(50) CHECK (document_type IN (
        'PASSPORT', 'VISA', 'NATIONAL_ID', 'DRIVERS_LICENSE', 'PERMIT'
    )),
    document_number VARCHAR(100),
    issuing_country VARCHAR(3), -- ISO 3166-1 alpha-3
    
    -- File information
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    file_hash_sha256 VARCHAR(64) NOT NULL, -- For integrity verification
    mime_type VARCHAR(50) NOT NULL,
    
    -- Image quality metrics
    image_width INTEGER,
    image_height INTEGER,
    image_quality_score DECIMAL(3, 2), -- 0.00 to 1.00
    
    -- Processing status
    status VARCHAR(50) NOT NULL DEFAULT 'UPLOADED' CHECK (status IN (
        'UPLOADED',           -- Initial upload
        'PROCESSING',         -- AI processing in progress
        'PROCESSED',          -- AI processing complete
        'PENDING_REVIEW',     -- Flagged for human review
        'REVIEWED',           -- Human review complete
        'ERROR',              -- Processing error
        'ARCHIVED'            -- Moved to archive
    )),
    
    processing_started_at TIMESTAMP WITH TIME ZONE,
    processing_completed_at TIMESTAMP WITH TIME ZONE,
    processing_duration_ms INTEGER,
    
    -- Error tracking
    error_message TEXT,
    error_code VARCHAR(50),
    
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_documents_user_id ON documents(user_id) WHERE deleted_at IS NULL;
CREATE INDEX idx_documents_status ON documents(status) WHERE deleted_at IS NULL;
CREATE INDEX idx_documents_type ON documents(document_type) WHERE deleted_at IS NULL;
CREATE INDEX idx_documents_created_at ON documents(created_at DESC) WHERE deleted_at IS NULL;
CREATE INDEX idx_documents_hash ON documents(file_hash_sha256);
```

**Columns**:
- `id`: Primary key (UUID)
- `user_id`: Foreign key to users table
- `document_type`: Type of document
- `document_number`: Extracted document number (may be null initially)
- `issuing_country`: Country code
- `original_filename`: Original uploaded filename
- `file_path`: Storage path (relative or absolute)
- `file_size_bytes`: File size for validation
- `file_hash_sha256`: SHA-256 hash for tamper detection
- `mime_type`: File MIME type
- `image_width`, `image_height`: Image dimensions
- `image_quality_score`: Quality assessment score (0-1)
- `status`: Document processing status
- `processing_*`: Processing timeline tracking
- `error_*`: Error information if processing fails

---

### 3. screening_results

Stores AI-generated screening analysis results.

```sql
CREATE TABLE screening_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL UNIQUE REFERENCES documents(id) ON DELETE CASCADE,
    
    -- Overall risk assessment
    risk_score INTEGER NOT NULL CHECK (risk_score BETWEEN 0 AND 100),
    risk_category VARCHAR(20) NOT NULL CHECK (risk_category IN ('LOW', 'MEDIUM', 'HIGH')),
    recommendation VARCHAR(50) NOT NULL CHECK (recommendation IN (
        'APPROVE', 'MANUAL_REVIEW', 'REJECT'
    )),
    
    -- OCR results (JSON)
    ocr_extracted_fields JSONB NOT NULL,
    ocr_confidence_avg DECIMAL(3, 2),
    ocr_processing_time_ms INTEGER,
    
    -- Validation results
    validation_passed BOOLEAN NOT NULL,
    validation_issues JSONB, -- Array of validation issues
    
    -- Tampering detection
    tampering_score DECIMAL(3, 2), -- 0.00 to 1.00
    tampering_confidence DECIMAL(3, 2),
    tampering_techniques JSONB, -- Array of techniques applied
    tampering_suspicious_regions JSONB, -- Array of bounding boxes
    tampering_processing_time_ms INTEGER,
    
    -- Face verification
    face_verification_enabled BOOLEAN DEFAULT FALSE,
    face_match BOOLEAN,
    face_similarity_score DECIMAL(3, 2),
    face_confidence VARCHAR(20) CHECK (face_confidence IN ('HIGH', 'MEDIUM', 'LOW', NULL)),
    face_warnings JSONB, -- Array of warnings
    face_processing_time_ms INTEGER,
    
    -- Risk engine details
    risk_factors JSONB NOT NULL, -- Array of contributing factors with weights
    
    -- Model versions (for reproducibility)
    ocr_model_version VARCHAR(50),
    tampering_model_version VARCHAR(50),
    face_model_version VARCHAR(50),
    risk_engine_version VARCHAR(50),
    
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_screening_results_document_id ON screening_results(document_id);
CREATE INDEX idx_screening_results_risk_category ON screening_results(risk_category);
CREATE INDEX idx_screening_results_recommendation ON screening_results(recommendation);

-- GIN index for JSONB queries
CREATE INDEX idx_screening_ocr_fields ON screening_results USING GIN (ocr_extracted_fields);
CREATE INDEX idx_screening_validation_issues ON screening_results USING GIN (validation_issues);
```

**Columns**:
- `id`: Primary key (UUID)
- `document_id`: Foreign key to documents table (one-to-one)
- `risk_score`: Overall risk score (0-100)
- `risk_category`: LOW | MEDIUM | HIGH
- `recommendation`: Suggested action
- `ocr_extracted_fields`: JSON with extracted fields
- `ocr_confidence_avg`: Average confidence across all fields
- `validation_passed`: Overall validation result
- `validation_issues`: JSON array of issues
- `tampering_score`, `tampering_confidence`: Tampering detection results
- `tampering_techniques`: Array of techniques used (ELA, noise analysis, etc.)
- `tampering_suspicious_regions`: Array of bounding boxes
- `face_*`: Face verification results
- `risk_factors`: JSON array of contributing factors
- `*_model_version`: Model versions for reproducibility

**JSONB Structure Examples**:

```json
// ocr_extracted_fields
{
  "full_name": {"value": "JOHN DOE", "confidence": 0.98},
  "passport_number": {"value": "X1234567", "confidence": 0.95},
  "date_of_birth": {"value": "1990-01-15", "confidence": 0.92}
}

// validation_issues
[
  {
    "field": "expiry_date",
    "severity": "ERROR",
    "message": "Document expired on 2024-01-15",
    "code": "DOCUMENT_EXPIRED"
  }
]

// tampering_suspicious_regions
[
  {
    "bbox": [120, 450, 300, 520],
    "reason": "High ELA variance",
    "severity": 0.82
  }
]

// risk_factors
[
  {
    "factor": "tampering_detection",
    "score": 0.73,
    "weight": 0.35,
    "contribution": 25.5
  }
]
```

---

### 4. human_reviews

Stores human reviewer decisions and notes.

```sql
CREATE TABLE human_reviews (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    reviewer_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Review decision
    decision VARCHAR(50) NOT NULL CHECK (decision IN (
        'APPROVE', 'REJECT', 'REQUEST_INFO', 'ESCALATE'
    )),
    
    -- Override AI recommendation?
    ai_recommendation VARCHAR(50),
    overridden BOOLEAN NOT NULL DEFAULT FALSE,
    override_reason TEXT,
    
    -- Reviewer notes
    notes TEXT,
    
    -- Time tracking
    review_duration_seconds INTEGER,
    
    -- Escalation
    escalated_to_id UUID REFERENCES users(id),
    escalation_reason TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_human_reviews_document_id ON human_reviews(document_id);
CREATE INDEX idx_human_reviews_reviewer_id ON human_reviews(reviewer_id);
CREATE INDEX idx_human_reviews_decision ON human_reviews(decision);
CREATE INDEX idx_human_reviews_created_at ON human_reviews(created_at DESC);
```

**Columns**:
- `id`: Primary key (UUID)
- `document_id`: Foreign key to documents
- `reviewer_id`: Foreign key to users (reviewer)
- `decision`: Final decision by reviewer
- `ai_recommendation`: Original AI recommendation
- `overridden`: Whether AI was overridden
- `override_reason`: Explanation if overridden
- `notes`: Free-form reviewer notes
- `review_duration_seconds`: Time spent reviewing
- `escalated_to_id`: If escalated to senior reviewer
- `escalation_reason`: Reason for escalation

**Business Rule**: A document can have multiple human reviews (e.g., initial review + escalation)

---

### 5. audit_logs

Comprehensive audit trail for all system events.

```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Who
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    user_email VARCHAR(255), -- Denormalized for deleted users
    user_role VARCHAR(50),
    
    -- What
    event_type VARCHAR(100) NOT NULL,
    event_category VARCHAR(50) NOT NULL CHECK (event_category IN (
        'AUTH',           -- Login, logout, password change
        'DOCUMENT',       -- Upload, processing, retrieval
        'REVIEW',         -- Human review actions
        'ADMIN',          -- User management, config changes
        'SECURITY',       -- Failed auth, suspicious activity
        'SYSTEM'          -- System errors, model updates
    )),
    
    -- Which resource
    resource_type VARCHAR(50), -- 'document', 'user', 'review', etc.
    resource_id UUID,
    
    -- Details (flexible JSON)
    event_data JSONB,
    
    -- Where
    ip_address INET,
    user_agent TEXT,
    
    -- When
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    
    -- Integrity
    previous_log_hash VARCHAR(64), -- Hash of previous audit log entry
    log_hash VARCHAR(64) NOT NULL -- SHA-256 hash of this entry
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_event_type ON audit_logs(event_type);
CREATE INDEX idx_audit_logs_event_category ON audit_logs(event_category);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp DESC);
CREATE INDEX idx_audit_logs_resource ON audit_logs(resource_type, resource_id);

-- GIN index for JSON queries
CREATE INDEX idx_audit_logs_event_data ON audit_logs USING GIN (event_data);
```

**Columns**:
- `id`: Primary key (UUID)
- `user_id`: User who triggered event (nullable if system event)
- `user_email`, `user_role`: Denormalized for auditability
- `event_type`: Specific event (e.g., "user_login", "document_uploaded")
- `event_category`: High-level category
- `resource_type`, `resource_id`: Affected resource
- `event_data`: JSON with event-specific details
- `ip_address`: Client IP
- `user_agent`: Client user agent
- `timestamp`: Event timestamp
- `previous_log_hash`: Hash chain for tamper detection
- `log_hash`: SHA-256 hash of this log entry

**Event Type Examples**:
- AUTH: `user_login`, `user_logout`, `password_changed`, `login_failed`
- DOCUMENT: `document_uploaded`, `document_processed`, `document_viewed`, `document_deleted`
- REVIEW: `review_submitted`, `review_overridden`, `review_escalated`
- ADMIN: `user_created`, `user_role_changed`, `config_updated`
- SECURITY: `unauthorized_access`, `invalid_token`, `suspicious_activity`
- SYSTEM: `model_updated`, `system_error`, `maintenance_started`

**Hash Chain Implementation**:
```python
# Calculate log hash
log_hash = sha256(
    f"{user_id}|{event_type}|{resource_id}|{timestamp}|{previous_log_hash}"
).hexdigest()
```

---

### 6. reference_images (Optional)

Stores reference images for face verification (if not deleted immediately).

```sql
CREATE TABLE reference_images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    
    file_path VARCHAR(500) NOT NULL,
    file_hash_sha256 VARCHAR(64) NOT NULL,
    
    -- Privacy compliance
    consent_given BOOLEAN NOT NULL DEFAULT FALSE,
    retention_until TIMESTAMP WITH TIME ZONE NOT NULL, -- Auto-delete date
    
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_reference_images_document_id ON reference_images(document_id);
CREATE INDEX idx_reference_images_retention ON reference_images(retention_until) 
    WHERE deleted_at IS NULL;
```

**Privacy Note**: 
- Reference images should be deleted immediately after face verification
- If retention is required, explicit consent must be obtained
- Automatic deletion after `retention_until` date

---

### 7. system_config (Optional)

Stores system configuration parameters.

```sql
CREATE TABLE system_config (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    config_key VARCHAR(100) NOT NULL UNIQUE,
    config_value JSONB NOT NULL,
    description TEXT,
    
    updated_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_system_config_key ON system_config(config_key);
```

**Example Configuration**:
```sql
INSERT INTO system_config (config_key, config_value, description) VALUES
('risk_engine_weights', 
 '{"ocr_confidence": 0.15, "validation_errors": 0.30, "tampering": 0.35, "face_verification": 0.15, "image_quality": 0.05}',
 'Risk scoring weights for multi-signal risk engine'),
 
('face_verification_thresholds',
 '{"high_confidence": 0.70, "medium_confidence": 0.50}',
 'Face similarity thresholds'),
 
('retention_policy',
 '{"documents_days": 90, "audit_logs_days": 365, "reference_images_hours": 1}',
 'Data retention periods');
```

---

## Migrations Strategy

### Using Alembic

**Initial Migration**:
```bash
alembic init alembic
alembic revision --autogenerate -m "Create initial schema"
alembic upgrade head
```

**Migration Files Structure**:
```
alembic/
├── versions/
│   ├── 001_create_users_table.py
│   ├── 002_create_documents_table.py
│   ├── 003_create_screening_results_table.py
│   ├── 004_create_human_reviews_table.py
│   ├── 005_create_audit_logs_table.py
│   └── ...
├── env.py
└── alembic.ini
```

---

## Data Integrity Rules

### Foreign Key Constraints
- `ON DELETE CASCADE`: For dependent data (screening_results, human_reviews)
- `ON DELETE SET NULL`: For audit logs (preserve logs even if user deleted)

### Check Constraints
- Enum validation for status, role, decision fields
- Range checks for scores (0-1 or 0-100)
- Email format validation

### Unique Constraints
- Email addresses (unique per user)
- Document SHA-256 hashes (detect duplicate uploads)
- One screening_result per document

---

## Query Patterns & Optimization

### Common Queries

**1. Get user's recent documents**:
```sql
SELECT d.*, sr.risk_score, sr.risk_category
FROM documents d
LEFT JOIN screening_results sr ON d.id = sr.document_id
WHERE d.user_id = $1 AND d.deleted_at IS NULL
ORDER BY d.created_at DESC
LIMIT 20;
```

**2. Review queue (pending documents)**:
```sql
SELECT d.*, sr.risk_score, sr.risk_category
FROM documents d
INNER JOIN screening_results sr ON d.id = sr.document_id
WHERE d.status = 'PENDING_REVIEW'
  AND d.deleted_at IS NULL
ORDER BY sr.risk_score DESC, d.created_at ASC;
```

**3. Audit trail for a document**:
```sql
SELECT *
FROM audit_logs
WHERE resource_type = 'document' AND resource_id = $1
ORDER BY timestamp ASC;
```

**4. User activity summary**:
```sql
SELECT 
    COUNT(*) as total_documents,
    SUM(CASE WHEN status = 'REVIEWED' THEN 1 ELSE 0 END) as reviewed,
    AVG(sr.risk_score) as avg_risk_score
FROM documents d
LEFT JOIN screening_results sr ON d.id = sr.document_id
WHERE d.user_id = $1 AND d.deleted_at IS NULL;
```

### Indexing Strategy

**High-Priority Indexes**:
- Foreign keys (user_id, document_id, reviewer_id)
- Status fields (documents.status, screening_results.risk_category)
- Timestamps (created_at for sorting)
- Hash fields (file_hash_sha256 for duplicate detection)

**GIN Indexes** (for JSONB):
- `ocr_extracted_fields`: Query extracted data
- `validation_issues`: Search for specific validation errors
- `event_data`: Filter audit logs by event details

---

## Backup & Recovery

### Backup Strategy

**Daily Backups**:
```bash
pg_dump -U postgres -d fraud_detection > backup_$(date +%Y%m%d).sql
```

**Incremental Backups**:
- Use PostgreSQL Write-Ahead Logging (WAL) archiving
- Point-in-time recovery (PITR)

**Backup Retention**:
- Daily backups: 30 days
- Weekly backups: 12 weeks
- Monthly backups: 12 months

### Recovery Testing

- Monthly recovery drills
- Verify backup integrity
- Document recovery procedures

---

## Security Considerations

### Sensitive Data

**Encrypted Columns** (application-level encryption):
- `users.email` (optional, PII)
- Extracted personal information in `ocr_extracted_fields`

**Row-Level Security** (PostgreSQL RLS):
```sql
-- Users can only see their own documents
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

CREATE POLICY user_documents_policy ON documents
FOR SELECT
USING (user_id = current_setting('app.user_id')::UUID 
       OR current_setting('app.user_role') IN ('REVIEWER', 'ADMIN'));
```

### Access Control

**Database Roles**:
- `fraud_detection_app`: Application role (read/write to all tables)
- `fraud_detection_readonly`: Read-only role (for reporting)
- `fraud_detection_admin`: Full access (for migrations, maintenance)

---

## Data Retention & Cleanup

### Automatic Cleanup Jobs

**1. Delete old documents** (after retention period):
```sql
DELETE FROM documents
WHERE created_at < NOW() - INTERVAL '90 days'
  AND status IN ('ARCHIVED', 'REVIEWED');
```

**2. Delete reference images** (after face verification):
```sql
DELETE FROM reference_images
WHERE retention_until < NOW()
  AND deleted_at IS NULL;
```

**3. Archive old audit logs**:
```sql
-- Move to separate archive table
INSERT INTO audit_logs_archive
SELECT * FROM audit_logs
WHERE timestamp < NOW() - INTERVAL '1 year';

DELETE FROM audit_logs
WHERE timestamp < NOW() - INTERVAL '1 year';
```

**Scheduled via cron or background job runner**

---

## Sample Data for Testing

```sql
-- Insert test users
INSERT INTO users (email, password_hash, full_name, role) VALUES
('operator@test.com', '$2b$12$...', 'Test Operator', 'OPERATOR'),
('reviewer@test.com', '$2b$12$...', 'Test Reviewer', 'REVIEWER'),
('admin@test.com', '$2b$12$...', 'Test Admin', 'ADMIN');

-- Insert test document
INSERT INTO documents (user_id, document_type, original_filename, file_path, file_size_bytes, file_hash_sha256, mime_type, status)
SELECT 
    id, 
    'PASSPORT', 
    'passport_sample.jpg', 
    'uploads/passport_sample.jpg', 
    245678, 
    'abc123...', 
    'image/jpeg',
    'PROCESSED'
FROM users WHERE email = 'operator@test.com';
```

---

## Performance Benchmarks (Target)

| Operation | Target Time | Notes |
|-----------|-------------|-------|
| User login query | <50ms | Indexed email lookup |
| Document list query | <100ms | With pagination |
| Screening result insert | <200ms | Includes JSONB |
| Audit log insert | <50ms | High-frequency operation |
| Review queue query | <200ms | Complex join with filtering |

---

**Document Version**: 1.1  
**Last Updated**: 2025-01-16  
**Status**: Schema Designed, Extensions Needed  
**Next Review**: After Phase 1 implementation

**Known Gaps**:
- Status history tracking table needed
- Concurrency control mechanism needed
- Face verification consent field needed
