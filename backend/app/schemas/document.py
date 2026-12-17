"""
Document schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """Document types"""
    PASSPORT = "PASSPORT"


class DocumentStatus(str, Enum):
    """Document processing status"""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class ModuleStatus(str, Enum):
    """Assessment module status"""
    PASSED = "PASSED"
    FAILED = "FAILED"
    UNCERTAIN = "UNCERTAIN"
    NOT_PERFORMED = "NOT_PERFORMED"


class AssessmentModule(BaseModel):
    """Base assessment module result"""
    status: ModuleStatus
    details: Dict[str, Any] = Field(default_factory=dict)


class ImageQualityAssessment(AssessmentModule):
    """Image quality assessment result"""
    pass


class OCRExtractionAssessment(AssessmentModule):
    """OCR extraction assessment result"""
    pass


class DocumentValidationAssessment(AssessmentModule):
    """Document validation assessment result"""
    pass


class ForensicAssessment(AssessmentModule):
    """Forensic assessment result"""
    pass


class FaceVerificationAssessment(AssessmentModule):
    """Face verification assessment result"""
    pass


class StructuredAssessment(BaseModel):
    """Complete structured assessment"""
    image_quality: ImageQualityAssessment
    ocr_extraction: OCRExtractionAssessment
    document_validation: DocumentValidationAssessment
    forensic_assessment: Optional[ForensicAssessment] = None
    face_verification: Optional[FaceVerificationAssessment] = None
    
    overall_recommendation: str
    requires_human_decision: bool = True
    confidence_level: str


class DocumentCreate(BaseModel):
    """Document creation schema"""
    document_type: DocumentType = DocumentType.PASSPORT


class DocumentResponse(BaseModel):
    """Document response schema"""
    id: str
    document_type: DocumentType
    status: DocumentStatus
    file_path: str
    file_hash: str
    file_size: str
    extracted_data: Optional[Dict[str, Any]] = None
    assessment: Optional[StructuredAssessment] = None
    uploaded_at: datetime
    processed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True


class PassportData(BaseModel):
    """Extracted passport data"""
    document_type: str
    passport_number: str
    surname: str
    given_names: str
    nationality: str
    date_of_birth: str
    sex: str
    expiry_date: str
    issue_date: Optional[str] = None
    place_of_birth: Optional[str] = None
    issuing_authority: Optional[str] = None
    mrz_line1: str
    mrz_line2: str
    mrz_confidence: float
