# Structured Assessment Engine Design

**Document Purpose**: Define the multi-signal assessment architecture  
**Replaces**: Arbitrary weighted risk scoring  
**Date**: 2025-01-16  
**Status**: Approved Architecture

---

## Why This Document Exists

The original architecture proposed a weighted risk scoring system (0-100) that was determined to be **mathematically invalid** without calibration data. This document defines the replacement: a structured assessment engine that provides honest, actionable findings.

---

## Design Principles

### 1. No False Precision

**❌ Bad**: `risk_score = 72.3` with `confidence_interval = [68.1, 76.5]`  
**Why Bad**: Implies calibrated fraud probability when we have zero ground truth

**✅ Good**: `status = "PASSED"` or `status = "FAILED"` with reasoning  
**Why Good**: Clear, actionable, honest about what we know

---

### 2. Signal Type Separation

**❌ Bad**: Mix image quality (technical) with fraud indicators (security)  
**Why Bad**: Low OCR confidence ≠ fraud evidence; confuses different signal types

**✅ Good**: Separate categories for quality, extraction, validation, forensics, identity  
**Why Good**: Each category has different meaning and requires different action

---

### 3. Missing Evidence ≠ Risk

**❌ Bad**: Document without face verification = lower risk  
**Why Bad**: Not checking something doesn't make it safe

**✅ Good**: `face_verification = {status: "NOT_PERFORMED", ...}`  
**Why Good**: Explicit about what was and wasn't checked

---

### 4. Always Require Human Decision

**❌ Bad**: `if risk_score < 30: auto_approve()`  
**Why Bad**: System has no validation on real cases; cannot be trusted for autonomous decisions

**✅ Good**: `requires_human_decision = True` for ALL documents  
**Why Good**: System assists, human decides

---

## Architecture

### Input Signals

The system receives results from multiple independent modules:

1. **Image Quality Assessment**: Resolution, blur, lighting, glare
2. **OCR Extraction**: Text extraction with per-field confidence
3. **Document Validation**: Rule-based checks (MRZ checksum, dates, logic)
4. **Forensic Analysis**: Quality-based flags (NOT forgery detection)
5. **Face Verification**: Identity match if reference provided

### Output Structure

```python
class StructuredAssessment:
    """
    Structured document assessment (NOT a risk score)
    """
    
    def __init__(self):
        self.assessment = {
            # Metadata
            "assessment_id": str(uuid.uuid4()),
            "document_id": None,
            "timestamp": datetime.utcnow().isoformat(),
            "system_version": "1.0.0",
            
            # Module-Specific Findings
            "image_quality": self._assess_image_quality(),
            "ocr_extraction": self._assess_ocr(),
            "validation": self._assess_validation(),
            "forensic_assessment": self._assess_forensics(),
            "face_verification": self._assess_face(),
            
            # Overall Recommendation
            "recommendation": self._generate_recommendation(),
            
            # Human Decision Requirement
            "requires_human_decision": True,  # ALWAYS
            "auto_approve_eligible": False,   # NEVER
            
            # System Confidence Statement
            "system_confidence": self._confidence_statement()
        }
```

---

## Module Specifications

### Module 1: Image Quality Assessment

**Purpose**: Flag technical issues that affect verification

**Status Values**:
- `ACCEPTABLE`: Image quality sufficient for verification
- `POOR`: Quality issues present, verification may be affected
- `UNACCEPTABLE`: Image quality too poor, requires re-submission

**Output Schema**:
```python
{
    "image_quality": {
        "status": "ACCEPTABLE" | "POOR" | "UNACCEPTABLE",
        "issues": [
            {
                "type": "LOW_RESOLUTION" | "BLUR" | "POOR_LIGHTING" | "GLARE",
                "severity": "HIGH" | "MEDIUM" | "LOW",
                "message": "Human-readable description",
                "measured_value": Optional[float],  # e.g., resolution 800x1000
                "threshold": Optional[float],        # e.g., minimum 1200x1600
                "impact": "May affect OCR accuracy and security feature inspection"
            }
        ],
        "metrics": {
            "resolution": {"width": 1200, "height": 1600},
            "blur_score": 42.3,  # Laplacian variance
            "mean_brightness": 128.5,
            "overexposed_percentage": 2.1
        }
    }
}
```

**Interpretation Rules**:
- `HIGH` severity issue → status = `UNACCEPTABLE` (reject submission)
- Multiple `MEDIUM` issues → status = `POOR` (flag for review)
- No issues or only `LOW` → status = `ACCEPTABLE`

---

### Module 2: OCR Extraction

**Purpose**: Report text extraction quality and confidence

**Status Values**:
- `COMPLETE`: All required fields extracted with acceptable confidence
- `PARTIAL`: Some fields missing or low confidence
- `FAILED`: OCR unable to extract required fields

**Output Schema**:
```python
{
    "ocr_extraction": {
        "status": "COMPLETE" | "PARTIAL" | "FAILED",
        "confidence": {
            "overall": 0.94,  # Average across all fields
            "per_field": {
                "passport_number": {"value": "X1234567", "confidence": 0.98},
                "surname": {"value": "DOE", "confidence": 0.96},
                "given_names": {"value": "JOHN", "confidence": 0.95},
                "nationality": {"value": "USA", "confidence": 0.99},
                "date_of_birth": {"value": "1990-01-15", "confidence": 0.89},
                "sex": {"value": "M", "confidence": 0.97},
                "expiry_date": {"value": "2030-01-15", "confidence": 0.94}
            }
        },
        "flags": [
            {
                "field": "date_of_birth",
                "issue": "LOW_CONFIDENCE",
                "confidence": 0.89,
                "threshold": 0.90,
                "action": "MANUAL_VERIFICATION_REQUIRED"
            }
        ],
        "mrz_parsed": True,
        "mrz_confidence": 0.97,
        "processing_time_ms": 2847
    }
}
```

**Interpretation Rules**:
- Any field confidence < 0.6 → flag as `LOW_CONFIDENCE`, action `MANUAL_VERIFICATION`
- Required field missing → status = `PARTIAL` or `FAILED`
- All fields present, confidence > 0.8 → status = `COMPLETE`

**Important**: Low OCR confidence does NOT imply fraud. It implies measurement uncertainty.

---

### Module 3: Document Validation

**Purpose**: Apply deterministic rules to extracted data

**Status Values**:
- `PASSED`: All critical checks passed, no errors
- `WARNINGS`: Passed critical checks, some warnings present
- `FAILED`: One or more critical checks failed

**Output Schema**:
```python
{
    "validation": {
        "status": "PASSED" | "WARNINGS" | "FAILED",
        "checks": [
            {
                "check": "MRZ_CHECKSUM",
                "result": "PASSED" | "FAILED",
                "severity": "CRITICAL" | "HIGH" | "MEDIUM" | "INFO",
                "message": Optional[str],
                "details": {
                    "calculated_checksum": "7",
                    "mrz_checksum": "7"
                }
            },
            {
                "check": "EXPIRY_DATE",
                "result": "WARNING",
                "severity": "INFO",
                "message": "Document expires in 45 days (2025-03-01)",
                "details": {
                    "expiry_date": "2025-03-01",
                    "days_until_expiry": 45
                }
            },
            {
                "check": "DATE_LOGIC",
                "result": "PASSED",
                "severity": "CRITICAL",
                "message": "Issue date before expiry date",
                "details": {
                    "issue_date": "2015-03-01",
                    "expiry_date": "2025-03-01"
                }
            },
            {
                "check": "AGE_CALCULATION",
                "result": "PASSED",
                "severity": "MEDIUM",
                "message": "Current age (35) consistent with DOB",
                "details": {
                    "date_of_birth": "1990-01-15",
                    "calculated_age": 35
                }
            }
        ],
        "critical_failures": 0,
        "high_severity_warnings": 0,
        "total_warnings": 1
    }
}
```

**Validation Checks Implemented**:

1. **MRZ Checksum** (CRITICAL):
   - Calculate checksums for passport number, DOB, expiry
   - Compare with MRZ check digits
   - PASS/FAIL (deterministic)

2. **Date Logic** (CRITICAL):
   - Expiry date must be after issue date
   - Issue date must not be in future
   - Age calculation from DOB must be valid
   - PASS/FAIL (deterministic)

3. **Document Status** (HIGH):
   - Check if expired
   - Check if sufficient validity remaining
   - WARNING if <6 months validity

4. **Field Format** (MEDIUM):
   - Passport number format (country-specific patterns)
   - Date formats (YYYY-MM-DD validation)
   - Country code (ISO 3166-1 alpha-3)

**Interpretation Rules**:
- Any `CRITICAL` check fails → status = `FAILED`
- All `CRITICAL` pass, some warnings → status = `WARNINGS`
- All pass → status = `PASSED`

---

### Module 4: Forensic Assessment

**Purpose**: Flag quality issues ONLY (NOT forgery detection)

**Status Values**:
- `NO_ISSUES_DETECTED`: No quality problems found
- `QUALITY_ISSUES_NOTED`: Some quality flags present
- `MULTIPLE_ISSUES`: Several quality concerns

**Output Schema**:
```python
{
    "forensic_assessment": {
        "performed": True,
        "status": "NO_ISSUES_DETECTED" | "QUALITY_ISSUES_NOTED" | "MULTIPLE_ISSUES",
        "disclaimer": "Quality assessment only - cannot detect sophisticated forgery. Professional document examination required for forgery determination.",
        "findings": [
            {
                "type": "COMPRESSION_ARTIFACTS",
                "confidence": "LOW",
                "description": "Minor JPEG compression artifacts detected in photo region",
                "interpretation": "Common in re-compressed images. Not indicative of forgery.",
                "action": "VISUAL_INSPECTION_RECOMMENDED"
            },
            {
                "type": "LIGHTING_INCONSISTENCY",
                "confidence": "LOW",
                "description": "Uneven lighting across document",
                "interpretation": "May indicate poor scan conditions OR photo replacement",
                "action": "EXPERT_REVIEW_IF_OTHER_FLAGS_PRESENT"
            }
        ],
        "limitations": [
            "Cannot detect sophisticated document alterations",
            "Cannot detect professional text editing",
            "Cannot detect photo replacement by skilled forger",
            "Quality flags do not prove forgery",
            "Expert forensic examination required for definitive assessment"
        ]
    }
}
```

**What This Module Does**:
- ✅ Flag obvious quality inconsistencies
- ✅ Note potential areas for human expert inspection
- ✅ Provide context for findings

**What This Module Does NOT Do**:
- ❌ Claim to detect forgeries
- ❌ Provide "tampering scores"
- ❌ Classify as "forged" or "genuine"
- ❌ Replace forensic document examiner

**Interpretation**: Treat findings as "areas requiring expert review" not "proof of forgery"

---

### Module 5: Face Verification

**Purpose**: Compare document photo with reference image if provided

**Status Values**:
- `MATCH`: Faces match with stated confidence
- `NO_MATCH`: Faces do not match
- `UNCERTAIN`: Cannot determine (quality issues, edge cases)
- `NOT_PERFORMED`: No reference image provided

**Output Schema**:
```python
{
    "face_verification": {
        "performed": True | False,
        "status": "MATCH" | "NO_MATCH" | "UNCERTAIN" | "NOT_PERFORMED",
        
        # If performed:
        "similarity_score": 0.78,  # Cosine similarity from ArcFace
        "confidence": "HIGH" | "MEDIUM" | "LOW",
        "interpretation": "High confidence match - faces likely same person",
        
        # Threshold context
        "threshold_used": {
            "value": 0.70,
            "confidence_level": "HIGH",
            "expected_FAR": "0.1% (1 in 1000 false accepts)",
            "expected_FRR": "5% (1 in 20 false rejects)",
            "source": "InsightFace LFW validation"
        },
        
        # Quality factors
        "quality_assessment": {
            "document_face_quality": 0.92,  # Detection confidence
            "reference_face_quality": 0.88,
            "document_face_issues": [],
            "reference_face_issues": ["slight_pose_variation"]
        },
        
        # Limitations
        "limitations": [
            "Accuracy decreases with age difference (5+ years)",
            "Performance not validated on passport photos specifically",
            "Glasses, facial hair, or significant pose variation reduce confidence",
            "Threshold calibrated on research datasets, not identity documents"
        ],
        
        # Recommendation
        "action": "ACCEPT_WITH_CAUTION" | "MANUAL_REVIEW" | "REJECT_AND_INVESTIGATE",
        
        # Processing
        "processing_time_ms": 1856
    }
}
```

**Confidence Determination**:
```python
if similarity >= 0.70:
    confidence = "HIGH"
    action = "ACCEPT_WITH_CAUTION"  # Still requires human review
elif similarity >= 0.55:
    confidence = "MEDIUM"
    action = "MANUAL_REVIEW"
else:
    confidence = "LOW"
    action = "REJECT_AND_INVESTIGATE" if no_match_confident else "MANUAL_REVIEW"
```

**Important**: Even "HIGH" confidence matches require human review. System provides assessment, human makes identity decision.

---

## Overall Recommendation Generation

**Purpose**: Synthesize module findings into action-oriented recommendation

**NOT a risk score**: This is a structured recommendation with reasoning

```python
def generate_recommendation(self, module_results: dict) -> dict:
    """
    Generate recommendation based on module findings
    Does NOT use arbitrary weights
    Uses rule-based logic with explicit priorities
    """
    
    recommendation = {
        "action": None,  # To be determined
        "reasoning": [],  # List of findings
        "review_priority": "STANDARD",  # or "PRIORITY"
        "suggested_checks": [],  # What human should verify
        "decision_factors": {
            "positive": [],  # Things that passed
            "negative": [],  # Things that failed/flagged
            "uncertain": []  # Things that need review
        }
    }
    
    # Priority 1: Critical validation failures
    if module_results["validation"]["critical_failures"] > 0:
        recommendation["action"] = "REJECT"
        recommendation["review_priority"] = "PRIORITY"
        recommendation["reasoning"].append(
            f"Critical validation failure: {get_critical_failure_summary()}"
        )
        recommendation["decision_factors"]["negative"].append(
            "Failed critical validation checks (MRZ checksum, date logic)"
        )
    
    # Priority 2: Image quality unacceptable
    elif module_results["image_quality"]["status"] == "UNACCEPTABLE":
        recommendation["action"] = "REQUEST_INFO"
        recommendation["reasoning"].append(
            "Image quality insufficient for verification - re-submission required"
        )
        recommendation["suggested_checks"].append(
            "Request higher quality scan: " + get_quality_issues()
        )
    
    # Priority 3: OCR failed or partial
    elif module_results["ocr_extraction"]["status"] in ["FAILED", "PARTIAL"]:
        recommendation["action"] = "REVIEW"
        recommendation["review_priority"] = "PRIORITY"
        recommendation["reasoning"].append(
            "OCR extraction incomplete - manual field verification required"
        )
        recommendation["suggested_checks"].append(
            "Manually verify fields: " + get_missing_fields()
        )
        recommendation["decision_factors"]["uncertain"].append(
            "OCR unable to extract all required fields reliably"
        )
    
    # Priority 4: Face verification no match
    elif (module_results["face_verification"]["performed"] and 
          module_results["face_verification"]["status"] == "NO_MATCH"):
        recommendation["action"] = "REVIEW"
        recommendation["review_priority"] = "PRIORITY"
        recommendation["reasoning"].append(
            "Face verification indicates different person"
        )
        recommendation["suggested_checks"].append(
            "Visual comparison of document photo with reference"
        )
        recommendation["decision_factors"]["negative"].append(
            f"Face similarity ({module_results['face_verification']['similarity_score']:.2f}) below threshold"
        )
    
    # Priority 5: Validation warnings or quality issues
    elif (module_results["validation"]["status"] == "WARNINGS" or
          module_results["forensic_assessment"]["status"] != "NO_ISSUES_DETECTED"):
        recommendation["action"] = "REVIEW"
        recommendation["review_priority"] = "STANDARD"
        recommendation["reasoning"].append(
            "Document has warnings or quality flags requiring review"
        )
        
        if module_results["validation"]["total_warnings"] > 0:
            recommendation["suggested_checks"].append(
                "Review validation warnings: " + get_warning_summary()
            )
            recommendation["decision_factors"]["uncertain"].append(
                f"{module_results['validation']['total_warnings']} validation warning(s)"
            )
        
        if module_results["forensic_assessment"]["findings"]:
            recommendation["suggested_checks"].append(
                "Visual inspection of flagged areas: " + get_forensic_areas()
            )
            recommendation["decision_factors"]["uncertain"].append(
                "Quality issues noted in forensic assessment"
            )
    
    # Priority 6: All checks passed
    else:
        recommendation["action"] = "APPROVE"
        recommendation["review_priority"] = "STANDARD"
        recommendation["reasoning"] = [
            "All automated checks passed",
            "MRZ checksum verified",
            "Document validation successful",
            f"OCR confidence: {module_results['ocr_extraction']['confidence']['overall']:.2f}",
            "No critical issues detected"
        ]
        recommendation["decision_factors"]["positive"] = [
            "Critical validation checks passed",
            "Image quality acceptable",
            "OCR extraction complete with good confidence"
        ]
        
        if module_results["face_verification"]["performed"]:
            if module_results["face_verification"]["status"] == "MATCH":
                recommendation["decision_factors"]["positive"].append(
                    f"Face verification match (confidence: {module_results['face_verification']['confidence']})"
                )
            else:
                recommendation["decision_factors"]["uncertain"].append(
                    "Face verification uncertain or not performed"
                )
    
    # ALWAYS require human decision
    recommendation["requires_human_decision"] = True
    recommendation["auto_approve_eligible"] = False
    
    return recommendation
```

**Key Principles**:
1. ✅ Rule-based logic (no arbitrary weights)
2. ✅ Clear priorities (critical failures first)
3. ✅ Explicit reasoning for each recommendation
4. ✅ Actionable suggestions for human reviewer
5. ✅ Always requires human decision

---

## Human Decision Integration

The assessment provides recommendation, but human makes the final decision:

```python
class HumanDecision:
    """
    Record human decision based on system assessment
    """
    
    def record_decision(
        self,
        assessment: StructuredAssessment,
        reviewer: User,
        decision: str,  # APPROVE | REJECT | REQUEST_INFO | ESCALATE
        notes: str,
        override_system: bool = False
    ) -> dict:
        
        return {
            "decision_id": uuid.uuid4(),
            "assessment_id": assessment.assessment_id,
            "document_id": assessment.document_id,
            "reviewer_id": reviewer.id,
            "reviewer_role": reviewer.role,
            
            # Decision
            "decision": decision,
            "notes": notes,
            
            # System vs Human
            "system_recommendation": assessment.recommendation["action"],
            "human_decision": decision,
            "override": override_system,  # Did human disagree with system?
            "override_reason": notes if override_system else None,
            
            # Timing
            "assessment_timestamp": assessment.timestamp,
            "decision_timestamp": datetime.utcnow().isoformat(),
            "review_duration_seconds": calculate_duration(),
            
            # Audit
            "decision_hash": calculate_hash()
        }
```

**Override Tracking**: System tracks when humans disagree with recommendations. This data can be used to improve the assessment logic over time.

---

## Evaluation Strategy

### What We CAN Measure

1. **Image Quality Module**: 100% accuracy (deterministic thresholds)
2. **OCR Module**: Character/field accuracy on test set
3. **Validation Module**: 100% accuracy (deterministic rules)
4. **Face Verification**: Performance on LFW benchmark

### What We CANNOT Measure

1. **Forgery Detection**: No ground truth forged passports
2. **Overall System Effectiveness**: No real fraud cases to test
3. **False Positive/Negative Rates**: No labeled fraud dataset

### Honest Success Criteria

**MVP Success**:
- ✅ All modules implemented and integrated
- ✅ Structured assessments generated correctly
- ✅ Recommendations are actionable
- ✅ Human reviewers find assessments useful
- ✅ No autonomous approvals/rejections

**NOT Success Criteria**:
- ❌ "90% fraud detection rate" (cannot measure)
- ❌ "Low false positive rate" (no ground truth)
- ❌ "Comparable to human experts" (no comparison data)

---

## Comparison: Old vs New

### Old Design (Removed)

```python
{
    "risk_score": 72,
    "risk_category": "HIGH",
    "confidence_interval": [68, 76],
    "recommendation": "REJECT",
    "contributing_factors": [
        {"factor": "tampering", "weight": 0.35, "contribution": 25.5},
        {"factor": "validation", "weight": 0.30, "contribution": 20.1}
    ]
}
```

**Problems**:
- Single number implies false precision
- Arbitrary weights (0.35, 0.30...) with no justification
- Confidence interval meaningless without ground truth
- Not actionable - what should reviewer check?

### New Design (Implemented)

```python
{
    "image_quality": {"status": "POOR", "issues": [...]},
    "ocr_extraction": {"status": "COMPLETE", "confidence": {...}},
    "validation": {"status": "WARNINGS", "checks": [...]},
    "forensic_assessment": {"status": "QUALITY_ISSUES_NOTED", "findings": [...]},
    "face_verification": {"status": "MATCH", "confidence": "HIGH"},
    "recommendation": {
        "action": "REVIEW",
        "reasoning": ["Validation warnings present", "Quality issues noted"],
        "suggested_checks": ["Visual inspection of photo region", "Verify expiry warning"]
    }
}
```

**Benefits**:
- Clear status per module
- Explicit reasoning
- Actionable suggestions
- Honest about what we know and don't know
- No false precision

---

## Implementation Notes

### Module Independence

Each assessment module must be:
- ✅ Independently testable
- ✅ Replaceable without affecting others
- ✅ Well-defined input/output schema
- ✅ Self-contained (no hidden dependencies)

### Error Handling

If a module fails:
```python
{
    "ocr_extraction": {
        "status": "ERROR",
        "error_message": "OCR service unavailable",
        "timestamp": "2025-01-16T10:30:00Z",
        "fallback_action": "MANUAL_REVIEW_REQUIRED"
    }
}
```

Graceful degradation: System can still provide assessment from other modules.

### Performance Targets

- Image Quality: <100ms
- OCR: <3s (CPU), <1s (GPU)
- Validation: <100ms (deterministic rules)
- Forensics: <500ms (image analysis)
- Face Verification: <2s (if performed)
- **Total**: <6s (excluding OCR download time)

---

## Conclusion

This structured assessment engine:
- ✅ Provides honest, actionable findings
- ✅ Avoids false precision
- ✅ Separates different signal types
- ✅ Always requires human decision
- ✅ Is scientifically sound
- ✅ Is implementable within timeline

It replaces an arbitrary risk score with something actually useful to human reviewers.

---

**Document Version**: 1.0  
**Status**: Approved Architecture  
**Implementation**: Phase 3 (Weeks 5-6)  
**Last Updated**: 2025-01-16
