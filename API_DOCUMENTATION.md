# API Documentation

## Overview

This document defines the RESTful API for the AI-Based Intelligent Identity & Document Fraud Detection System.

**Base URL**: `http://localhost:8000/api/v1` (development)  
**Protocol**: HTTPS (production)  
**Authentication**: JWT Bearer Token  
**Content Type**: `application/json` (except file uploads: `multipart/form-data`)

---

## Authentication

### Register User

**Endpoint**: `POST /auth/register`  
**Public**: Yes  
**Description**: Create a new user account

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe",
  "role": "OPERATOR"
}
```

**Validation**:
- `email`: Valid email format, unique
- `password`: Minimum 8 characters, must include uppercase, lowercase, number, special character
- `role`: One of `OPERATOR`, `REVIEWER`, `ADMIN` (default: `OPERATOR`)

**Response** (201 Created):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Doe",
  "role": "OPERATOR",
  "is_active": true,
  "email_verified": false,
  "created_at": "2025-01-15T10:30:00Z"
}
```

**Errors**:
- 400: Invalid input (validation error)
- 409: Email already exists

---

### Login

**Endpoint**: `POST /auth/login`  
**Public**: Yes  
**Description**: Authenticate user and receive JWT token

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Doe",
    "role": "OPERATOR"
  }
}
```

**Errors**:
- 401: Invalid email or password
- 403: Account inactive

**JWT Claims**:
```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "role": "OPERATOR",
  "exp": 1642262400
}
```

---

### Refresh Token

**Endpoint**: `POST /auth/refresh`  
**Public**: Yes  
**Description**: Obtain new access token using refresh token

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Errors**:
- 401: Invalid or expired refresh token

---

### Logout

**Endpoint**: `POST /auth/logout`  
**Auth Required**: Yes  
**Description**: Invalidate current tokens (adds to blacklist)

**Response** (204 No Content)

---

## Documents

### Upload Document

**Endpoint**: `POST /documents/upload`  
**Auth Required**: Yes  
**Roles**: OPERATOR, REVIEWER, ADMIN  
**Description**: Upload a document for screening

**Request** (multipart/form-data):
- `file`: Image file (JPEG or PNG, max 10MB)
- `document_type`: One of `PASSPORT`, `VISA`, `NATIONAL_ID`, `DRIVERS_LICENSE`, `PERMIT`
- `perform_face_verification` (optional): Boolean, default `false`
- `reference_image` (optional): Image file for face verification

**Response** (201 Created):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "document_type": "PASSPORT",
  "original_filename": "passport_scan.jpg",
  "file_size_bytes": 1245678,
  "file_hash_sha256": "a3c5d7e9f1234567890abcdef...",
  "status": "UPLOADED",
  "created_at": "2025-01-15T10:35:00Z",
  "processing_eta_seconds": 15
}
```

**Errors**:
- 400: Invalid file format, file too large, missing required fields
- 413: Payload too large
- 415: Unsupported media type

**Processing Flow**:
1. File uploaded and validated
2. Status: `UPLOADED`
3. Background processing initiated
4. Status transitions: `UPLOADED` → `PROCESSING` → `PROCESSED` or `ERROR`
5. If risk score is high: `PROCESSED` → `PENDING_REVIEW`

---

### Get Document

**Endpoint**: `GET /documents/{document_id}`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), REVIEWER, ADMIN (all documents)  
**Description**: Retrieve document details

**Response** (200 OK):
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "document_type": "PASSPORT",
  "document_number": "X1234567",
  "issuing_country": "USA",
  "original_filename": "passport_scan.jpg",
  "file_path": "/uploads/2025/01/15/abc123.jpg",
  "file_size_bytes": 1245678,
  "file_hash_sha256": "a3c5d7e9f1234567890abcdef...",
  "mime_type": "image/jpeg",
  "image_width": 1200,
  "image_height": 1600,
  "image_quality_score": 0.87,
  "status": "PROCESSED",
  "processing_started_at": "2025-01-15T10:35:05Z",
  "processing_completed_at": "2025-01-15T10:35:18Z",
  "processing_duration_ms": 13245,
  "created_at": "2025-01-15T10:35:00Z",
  "updated_at": "2025-01-15T10:35:18Z"
}
```

**Errors**:
- 404: Document not found
- 403: Forbidden (not your document)

---

### List Documents

**Endpoint**: `GET /documents`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), REVIEWER, ADMIN (all documents)  
**Description**: List documents with filtering and pagination

**Query Parameters**:
- `page` (default: 1)
- `page_size` (default: 20, max: 100)
- `status`: Filter by status
- `document_type`: Filter by type
- `start_date`, `end_date`: Filter by creation date
- `sort_by`: `created_at`, `updated_at`, `risk_score` (default: `created_at`)
- `sort_order`: `asc`, `desc` (default: `desc`)

**Response** (200 OK):
```json
{
  "total": 156,
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "items": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "document_type": "PASSPORT",
      "status": "PROCESSED",
      "risk_score": 42,
      "risk_category": "MEDIUM",
      "created_at": "2025-01-15T10:35:00Z"
    },
    // ... more items
  ]
}
```

---

### Get Document Image

**Endpoint**: `GET /documents/{document_id}/image`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), REVIEWER, ADMIN  
**Description**: Download original document image

**Query Parameters**:
- `annotated` (optional): Boolean, return image with suspicious regions highlighted

**Response** (200 OK):
- Content-Type: `image/jpeg` or `image/png`
- Binary image data

**Errors**:
- 404: Document or image not found
- 403: Forbidden

---

### Delete Document

**Endpoint**: `DELETE /documents/{document_id}`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), ADMIN (all documents)  
**Description**: Soft delete document and associated data

**Response** (204 No Content)

**Errors**:
- 404: Document not found
- 403: Forbidden

---

## Screening Results

### Get Screening Result

**Endpoint**: `GET /documents/{document_id}/screening`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), REVIEWER, ADMIN  
**Description**: Get AI screening analysis results

**Response** (200 OK):
```json
{
  "id": "234e5678-f89c-23d4-b567-526714285000",
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "risk_score": 42,
  "risk_category": "MEDIUM",
  "recommendation": "MANUAL_REVIEW",
  
  "ocr_extracted_fields": {
    "full_name": {"value": "JOHN DOE", "confidence": 0.98},
    "passport_number": {"value": "X1234567", "confidence": 0.95},
    "date_of_birth": {"value": "1990-01-15", "confidence": 0.92},
    "expiry_date": {"value": "2030-01-15", "confidence": 0.94},
    "nationality": {"value": "USA", "confidence": 0.99}
  },
  "ocr_confidence_avg": 0.956,
  "ocr_processing_time_ms": 2847,
  
  "validation_passed": false,
  "validation_issues": [
    {
      "field": "expiry_date",
      "severity": "WARNING",
      "message": "Document expires within 6 months",
      "code": "EXPIRY_SOON"
    }
  ],
  
  "tampering_score": 0.38,
  "tampering_confidence": 0.65,
  "tampering_techniques": ["ELA", "noise_analysis", "jpeg_artifacts"],
  "tampering_suspicious_regions": [
    {
      "bbox": [120, 450, 300, 520],
      "reason": "Moderate ELA variance in photo region",
      "severity": 0.42
    }
  ],
  "tampering_processing_time_ms": 3245,
  
  "face_verification_enabled": true,
  "face_match": true,
  "face_similarity_score": 0.78,
  "face_confidence": "HIGH",
  "face_warnings": [],
  "face_processing_time_ms": 1856,
  
  "risk_factors": [
    {
      "factor": "tampering_detection",
      "score": 0.38,
      "weight": 0.35,
      "contribution": 13.3
    },
    {
      "factor": "validation_errors",
      "score": 0.25,
      "weight": 0.30,
      "contribution": 7.5
    },
    {
      "factor": "face_verification",
      "score": 0.22,
      "weight": 0.15,
      "contribution": 3.3
    },
    {
      "factor": "ocr_confidence",
      "score": 0.044,
      "weight": 0.15,
      "contribution": 0.7
    },
    {
      "factor": "image_quality",
      "score": 0.13,
      "weight": 0.05,
      "contribution": 0.65
    }
  ],
  
  "created_at": "2025-01-15T10:35:18Z"
}
```

**Errors**:
- 404: Screening result not found
- 403: Forbidden
- 425: Too Early (document still processing)

---

### Get Screening Report

**Endpoint**: `GET /documents/{document_id}/report`  
**Auth Required**: Yes  
**Roles**: OPERATOR (own documents), REVIEWER, ADMIN  
**Description**: Get formatted screening report

**Query Parameters**:
- `format`: `json`, `pdf`, `html` (default: `json`)

**Response** (200 OK):

**JSON Format**:
```json
{
  "report_id": "345f6789-g90d-34e5-c678-637825396111",
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "generated_at": "2025-01-15T10:35:20Z",
  
  "executive_summary": {
    "risk_score": 42,
    "risk_category": "MEDIUM",
    "recommendation": "MANUAL_REVIEW",
    "key_findings": [
      "Document expires within 6 months",
      "Moderate tampering indicators in photo region",
      "Face verification successful with high confidence"
    ]
  },
  
  "document_information": {
    "type": "PASSPORT",
    "number": "X1234567",
    "full_name": "JOHN DOE",
    "date_of_birth": "1990-01-15",
    "nationality": "USA",
    "expiry_date": "2030-01-15"
  },
  
  "validation_results": {
    "overall": "PASSED_WITH_WARNINGS",
    "checks": [
      {"check": "Format validation", "status": "PASSED"},
      {"check": "Expiry status", "status": "WARNING", "details": "Expires within 6 months"},
      {"check": "MRZ checksum", "status": "PASSED"}
    ]
  },
  
  "ai_analysis": {
    "tampering_detection": {
      "score": 0.38,
      "verdict": "LOW_SUSPICION",
      "details": "Moderate ELA variance detected in photo region"
    },
    "face_verification": {
      "match": true,
      "similarity": 0.78,
      "confidence": "HIGH"
    }
  },
  
  "audit_information": {
    "submission_timestamp": "2025-01-15T10:35:00Z",
    "processing_duration_ms": 13245,
    "system_version": "v1.0.0",
    "document_hash": "a3c5d7e9f1234567890abcdef..."
  }
}
```

**PDF Format**:
- Content-Type: `application/pdf`
- Binary PDF data

**Errors**:
- 404: Document not found
- 403: Forbidden
- 425: Too Early

---

## Human Review

### Get Review Queue

**Endpoint**: `GET /queue/review`  
**Auth Required**: Yes  
**Roles**: REVIEWER, ADMIN  
**Description**: Get documents pending human review

**Query Parameters**:
- `page` (default: 1)
- `page_size` (default: 20)
- `priority`: `high`, `medium`, `low` (based on risk score)
- `assigned_to_me`: Boolean, show only assigned to current user

**Response** (200 OK):
```json
{
  "total": 23,
  "page": 1,
  "page_size": 20,
  "items": [
    {
      "document_id": "123e4567-e89b-12d3-a456-426614174000",
      "document_type": "PASSPORT",
      "risk_score": 72,
      "risk_category": "HIGH",
      "submitted_at": "2025-01-15T10:35:00Z",
      "wait_time_minutes": 5,
      "assigned_to": null
    },
    // ... more items
  ]
}
```

---

### Assign Document for Review

**Endpoint**: `POST /queue/assign`  
**Auth Required**: Yes  
**Roles**: REVIEWER, ADMIN  
**Description**: Assign document to reviewer (self or other)

**Request Body**:
```json
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "reviewer_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response** (200 OK):
```json
{
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "assigned_to": "550e8400-e29b-41d4-a716-446655440000",
  "assigned_at": "2025-01-15T10:40:00Z"
}
```

**Errors**:
- 404: Document not found
- 400: Document not in review queue

---

### Submit Human Review

**Endpoint**: `POST /documents/{document_id}/review`  
**Auth Required**: Yes  
**Roles**: REVIEWER, ADMIN  
**Description**: Submit manual review decision

**Request Body**:
```json
{
  "decision": "APPROVE",
  "notes": "Document verified. Expiry date warning acknowledged.",
  "overridden": true,
  "override_reason": "AI flagged for expiry soon, but document is valid for intended use.",
  "escalate": false
}
```

**Fields**:
- `decision`: One of `APPROVE`, `REJECT`, `REQUEST_INFO`, `ESCALATE`
- `notes`: Free-form reviewer notes (optional)
- `overridden`: Boolean, whether AI recommendation was overridden
- `override_reason`: Required if `overridden` is true
- `escalate`: Boolean, escalate to senior reviewer

**Response** (201 Created):
```json
{
  "id": "456g7890-h01e-45f6-d789-748936407222",
  "document_id": "123e4567-e89b-12d3-a456-426614174000",
  "reviewer_id": "550e8400-e29b-41d4-a716-446655440000",
  "decision": "APPROVE",
  "ai_recommendation": "MANUAL_REVIEW",
  "overridden": true,
  "override_reason": "AI flagged for expiry soon, but document is valid for intended use.",
  "notes": "Document verified. Expiry date warning acknowledged.",
  "review_duration_seconds": 185,
  "created_at": "2025-01-15T10:43:05Z"
}
```

**Errors**:
- 404: Document not found
- 400: Invalid decision or missing required fields
- 403: Forbidden (not assigned to you)

---

## Admin

### List Users

**Endpoint**: `GET /admin/users`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: List all users

**Query Parameters**:
- `page` (default: 1)
- `page_size` (default: 20)
- `role`: Filter by role
- `is_active`: Filter by active status

**Response** (200 OK):
```json
{
  "total": 45,
  "page": 1,
  "page_size": 20,
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@example.com",
      "full_name": "John Doe",
      "role": "OPERATOR",
      "is_active": true,
      "created_at": "2025-01-10T08:20:00Z",
      "last_login_at": "2025-01-15T09:15:00Z"
    },
    // ... more users
  ]
}
```

---

### Update User Role

**Endpoint**: `PATCH /admin/users/{user_id}/role`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: Change user role

**Request Body**:
```json
{
  "role": "REVIEWER"
}
```

**Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "role": "REVIEWER",
  "updated_at": "2025-01-15T10:45:00Z"
}
```

---

### Deactivate User

**Endpoint**: `POST /admin/users/{user_id}/deactivate`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: Deactivate user account

**Response** (200 OK):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "is_active": false,
  "deactivated_at": "2025-01-15T10:46:00Z"
}
```

---

### Get System Config

**Endpoint**: `GET /admin/config`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: Get system configuration

**Response** (200 OK):
```json
{
  "risk_engine_weights": {
    "ocr_confidence": 0.15,
    "validation_errors": 0.30,
    "tampering": 0.35,
    "face_verification": 0.15,
    "image_quality": 0.05
  },
  "face_verification_thresholds": {
    "high_confidence": 0.70,
    "medium_confidence": 0.50
  },
  "retention_policy": {
    "documents_days": 90,
    "audit_logs_days": 365,
    "reference_images_hours": 1
  }
}
```

---

### Update System Config

**Endpoint**: `PATCH /admin/config`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: Update system configuration

**Request Body**:
```json
{
  "risk_engine_weights": {
    "ocr_confidence": 0.15,
    "validation_errors": 0.30,
    "tampering": 0.35,
    "face_verification": 0.15,
    "image_quality": 0.05
  }
}
```

**Response** (200 OK):
```json
{
  "config_key": "risk_engine_weights",
  "config_value": { ... },
  "updated_at": "2025-01-15T10:50:00Z",
  "updated_by": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

## Audit Logs

### Query Audit Logs

**Endpoint**: `GET /audit/logs`  
**Auth Required**: Yes  
**Roles**: REVIEWER (limited), ADMIN (full access)  
**Description**: Query audit logs

**Query Parameters**:
- `page` (default: 1)
- `page_size` (default: 50)
- `event_category`: Filter by category
- `event_type`: Filter by specific event
- `user_id`: Filter by user
- `resource_type`, `resource_id`: Filter by resource
- `start_date`, `end_date`: Filter by timestamp
- `sort_order`: `asc`, `desc` (default: `desc`)

**Response** (200 OK):
```json
{
  "total": 1234,
  "page": 1,
  "page_size": 50,
  "items": [
    {
      "id": "567h8901-i12f-56g7-e890-859047518333",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "user_email": "user@example.com",
      "user_role": "OPERATOR",
      "event_type": "document_uploaded",
      "event_category": "DOCUMENT",
      "resource_type": "document",
      "resource_id": "123e4567-e89b-12d3-a456-426614174000",
      "event_data": {
        "document_type": "PASSPORT",
        "file_size": 1245678
      },
      "ip_address": "192.168.1.100",
      "user_agent": "Mozilla/5.0...",
      "timestamp": "2025-01-15T10:35:00Z"
    },
    // ... more logs
  ]
}
```

**Errors**:
- 403: Forbidden (insufficient permissions)

---

### Verify Audit Log Integrity

**Endpoint**: `POST /audit/verify`  
**Auth Required**: Yes  
**Roles**: ADMIN  
**Description**: Verify hash chain integrity of audit logs

**Request Body**:
```json
{
  "start_id": "567h8901-i12f-56g7-e890-859047518333",
  "end_id": "678i9012-j23g-67h8-f901-960158629444"
}
```

**Response** (200 OK):
```json
{
  "valid": true,
  "logs_verified": 150,
  "broken_chain_at": null
}
```

**If integrity violation detected**:
```json
{
  "valid": false,
  "logs_verified": 75,
  "broken_chain_at": "678i9012-j23g-67h8-f901-960158629444",
  "details": "Hash mismatch: expected abc123..., found def456..."
}
```

---

## Error Responses

### Standard Error Format

All error responses follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": {
      "field": "email",
      "issue": "Email already exists"
    },
    "request_id": "req_abc123"
  }
}
```

### Common Error Codes

| HTTP Status | Error Code | Description |
|-------------|-----------|-------------|
| 400 | `VALIDATION_ERROR` | Request validation failed |
| 400 | `INVALID_FILE` | Invalid file format or size |
| 401 | `UNAUTHORIZED` | Missing or invalid authentication |
| 403 | `FORBIDDEN` | Insufficient permissions |
| 404 | `NOT_FOUND` | Resource not found |
| 409 | `CONFLICT` | Resource conflict (e.g., duplicate email) |
| 413 | `PAYLOAD_TOO_LARGE` | File exceeds size limit |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Unsupported file type |
| 422 | `UNPROCESSABLE_ENTITY` | Request understood but cannot be processed |
| 425 | `TOO_EARLY` | Resource not yet ready (still processing) |
| 429 | `RATE_LIMIT_EXCEEDED` | Too many requests |
| 500 | `INTERNAL_SERVER_ERROR` | Server error |
| 503 | `SERVICE_UNAVAILABLE` | Service temporarily unavailable |

---

## Rate Limiting

**Limits** (per user):
- Authentication endpoints: 5 requests per minute
- Document upload: 10 uploads per minute
- General API: 100 requests per minute

**Headers**:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642262400
```

**When exceeded** (429):
```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Too many requests",
    "retry_after": 60
  }
}
```

---

## Pagination

All list endpoints support pagination.

**Query Parameters**:
- `page`: Page number (1-indexed)
- `page_size`: Items per page (max 100)

**Response Format**:
```json
{
  "total": 156,
  "page": 1,
  "page_size": 20,
  "total_pages": 8,
  "items": [ ... ]
}
```

---

## Webhooks (Future Enhancement)

**Status**: Not implemented in MVP

**Planned Events**:
- `document.processed`: Document processing completed
- `document.flagged`: Document flagged for review
- `review.completed`: Human review submitted

---

## API Versioning

**Strategy**: URL-based versioning

**Current Version**: `v1`

**Base URL**: `/api/v1`

**Deprecation Policy**:
- Deprecated endpoints marked 6 months in advance
- Minimum 12 months support after deprecation notice
- Major version increments for breaking changes

---

## Development & Testing

### OpenAPI (Swagger) Documentation

**URL**: `http://localhost:8000/docs` (interactive documentation)

**Redoc**: `http://localhost:8000/redoc` (alternative documentation)

### Postman Collection

**Export**: Available at `/api/v1/postman.json`

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-XX  
**API Version**: v1  
**Status**: Design Phase
