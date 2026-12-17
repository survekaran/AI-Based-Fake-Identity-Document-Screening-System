# AI-Based Intelligent Identity & Document Fraud Detection System

## Project Overview

**Smart India Hackathon 2026 - Problem Statement ID: SIH26188**

An AI-powered document screening platform that automatically analyzes identity and travel documents, detects signs of tampering or forgery, validates information against rules and databases, and generates risk scores to assist personnel in making faster and more accurate decisions.

## Problem Statement

Immigration and border control personnel process thousands of identity documents daily. Manual inspection is:
- Time-consuming
- Prone to human error and fatigue
- Difficult to scale
- Inconsistent across personnel

The system must assist (not replace) human reviewers by:
1. Automating routine document quality and authenticity checks
2. Flagging suspicious documents for detailed human review
3. Providing explainable evidence for each risk assessment
4. Maintaining secure audit trails

## Supported Document Types

### MVP Document Type
1. **Passports** (ICAO-9303 compliant)

### Post-MVP Document Types (Future Work)
2. **Visas** (various formats) - Future Phase
3. **National Identity Cards** - Future Phase
4. **Driving Licences** - Future Phase
5. **Permits** (travel, work, residence) - Future Phase

**Rationale for MVP Scope Reduction**: 
After critical architecture review, the team determined that implementing quality support for 5 document types in 10 weeks is unrealistic. Passports were selected as the MVP focus because:
- Standardized international format (ICAO-9303)
- Machine-readable zone (MRZ) enables reliable extraction
- Most relevant to immigration/border control use case
- Allows team to deliver a working, well-tested system rather than 5 half-implemented document types

Each additional document type requires 2-3 weeks of work (country-specific templates, validation rules, testing). Quality over quantity approach ensures MVP actually works.

### Document Features to Extract
- Personal information (name, date of birth, nationality, gender)
- Document number and issuing authority
- Issue and expiry dates
- Machine Readable Zone (MRZ) for passports
- Security features (holograms, watermarks, UV elements)
- Biometric photograph

## Core Functional Requirements

### 1. Document Upload & Preprocessing
- Accept image uploads (JPEG, PNG) up to 10MB
- Support mobile camera capture and scanner input
- Validate image quality (resolution, brightness, blur, glare)
- Provide immediate feedback on image suitability

### 2. Document Type Identification
- Automatically classify document type
- Identify country of issuance
- Detect document version/format where applicable

### 3. OCR Information Extraction
- Extract structured fields from document images
- Parse MRZ for passports using ICAO-9303 standard
- Handle multi-language text (Latin, Arabic, Cyrillic scripts)
- Provide confidence scores per extracted field
- Cross-validate MRZ data with visual inspection zone (VIZ)

### 4. Document Validation
- Validate date formats and logical consistency
- Check expiry status
- Verify checksum digits in MRZ
- Cross-check extracted fields for internal consistency
- Flag missing or incomplete information

### 5. Image Quality and Forensic Assessment
**Critical Architecture Change**: After independent technical review, sophisticated tampering detection was determined to be scientifically unsound for MVP without appropriate training data.

**Revised Scope - Image Quality Assessment**:
- Detect image quality issues that affect verification:
  - Resolution insufficient for analysis
  - Blur/out-of-focus detection
  - Poor lighting (overexposure, underexposure)
  - Glare on document surface
- Flag OBVIOUS image inconsistencies (not proof of forgery):
  - Format/compression anomalies
  - Extreme visual artifacts
- Provide quality assessment scores

**What This Module DOES NOT Do**:
- ❌ Cannot detect sophisticated document forgeries
- ❌ Cannot detect professional text alterations
- ❌ Cannot detect photo replacement by skilled forger
- ❌ Cannot replace forensic document examiner
- ❌ Results are "quality flags" NOT "forgery detection"

**Rationale**: 
- Error Level Analysis (ELA) produces 40-60% false positives on legitimate documents
- Noise analysis doesn't work on scanned documents (uniform scanner noise)
- No suitable training dataset available (IDNet contains IDs/licenses, not passports)
- Deep learning models trained on general image manipulation don't transfer to documents
- Honest quality assessment is more useful than unreliable forgery detection

**All quality flags require expert human review.**

### 6. Face Verification
- Extract face from document photograph
- Compare with live/reference photograph (if provided)
- Calculate similarity score
- Flag low-quality or non-matching faces
- Handle edge cases: glasses, aging, facial hair

### 7. Multi-Signal Assessment (NOT Risk Scoring)
**Critical Architecture Change**: Arbitrary weighted risk scores were determined to be mathematically invalid without calibration data.

**Revised Approach - Structured Assessment**:
- Generate structured findings by category:
  - Image Quality Status (ACCEPTABLE / POOR / UNACCEPTABLE)
  - OCR Extraction Status (COMPLETE / PARTIAL / FAILED)
  - Document Validation Status (PASSED / FAILED / WARNINGS)
  - Forensic Flags (quality issues only)
  - Face Verification Status (MATCH / NO_MATCH / NOT_PERFORMED)
- Provide clear status for each check: PASSED / FAILED / UNCERTAIN / NOT_APPLICABLE
- Generate actionable recommendations with reasoning
- Never output a single "risk score" that implies calibrated fraud probability

**What This Module DOES NOT Do**:
- ❌ Does not calculate a 0-100 "risk score" (implies false precision)
- ❌ Does not interpret missing evidence as fraud
- ❌ Does not provide "confidence intervals" (no ground truth to calibrate against)
- ❌ Does not classify as "Low/Medium/High Risk" (no fraud baseline)

**Rationale**:
- We have zero real forgery cases to calibrate weights against
- Arbitrary weights (0.15, 0.30, 0.35...) imply precision we don't have
- Current design mixed unrelated signal types (quality vs. fraud indicators)
- Structured findings are more actionable for human reviewers
- Honest assessment: "This check passed, that check failed, here's why"

### 8. Explainable Screening Reports
- Generate structured reports containing:
  - Extracted information
  - Validation results
  - Detected anomalies with visual evidence
  - Risk score breakdown
  - Recommended action (approve, review, reject)
- Export reports as PDF and JSON

### 9. Human Review Interface
**Critical Principle: ALL documents require human decision. System provides assessment, humans make decisions.**

- Display all document assessments (not just "flagged" ones)
- Show structured findings from each module
- Present evidence and reasoning for all flags
- Allow reviewers to make final decision: APPROVE / REJECT / REQUEST_INFO
- Capture reviewer notes and decision rationale
- Support side-by-side comparison with reference documents
- Record if reviewer agreed or disagreed with system recommendation

**Explicitly Prohibited**:
- ❌ System NEVER autonomously approves a document
- ❌ System NEVER autonomously rejects a person
- ❌ System NEVER makes immigration decisions
- ❌ No "auto-approve for low risk" - ALL require human review in MVP

**Rationale**: This is a decision-support tool, not an autonomous decision-maker.

### 10. Secure Audit Trail
- Log all document submissions with timestamps
- Record AI predictions and reviewer decisions
- Cryptographic integrity verification (SHA-256)
- Role-based access control for audit logs
- Compliance with data retention policies

## Non-Functional Requirements

### Security
- Authentication: JWT-based with role-based access control
- Authorization: Separate roles for operators, reviewers, admins
- Data encryption: At rest (database) and in transit (HTTPS/TLS)
- Secure file storage with access logging
- Input validation and sanitization
- Protection against adversarial attacks on AI models

### Performance
- Document processing time: <30 seconds per document (target <15s)
- Support concurrent processing of multiple documents
- API response time: <200ms for non-AI endpoints
- Database query optimization for audit logs

### Scalability
- Modular architecture allowing independent scaling of AI services
- Stateless API design
- Background job processing for heavy AI tasks
- Caching for frequently accessed data

### Privacy
- Minimal data retention (30-90 days configurable)
- Anonymization of audit logs for research purposes
- Consent-based face verification
- No biometric storage beyond operational necessity
- GDPR/privacy framework compliance considerations

### Reliability
- Graceful degradation if individual AI modules fail
- Fallback to human review if confidence is low
- Input validation at every processing stage
- Comprehensive error logging

### Usability
- Intuitive web interface for operators
- Mobile-responsive design
- Real-time processing feedback
- Clear visual presentation of risk factors

## Out of Scope (for this prototype)

- Real-time video stream analysis
- Integration with external government databases (simulated only)
- Blockchain-based audit trails (optional future enhancement)
- Mobile native applications (web-based only)
- Support for documents other than specified 5 types
- Automatic decision-making without human review
- Production deployment infrastructure

## Success Criteria (Revised - Measurable)

### Technical Success (What We Can Actually Measure)
1. **MRZ Extraction**: >95% character accuracy on test passport set (measurable via specimen passports)
2. **Field Extraction**: >90% accuracy for passport number, name, DOB, expiry (measurable on test set)
3. **Image Quality Detection**: Flag images <600x800 resolution, blur score <threshold (100% accuracy - it's a calculation)
4. **Document Validation**: 100% accuracy on MRZ checksum validation, date logic (deterministic rules)
5. **Face Verification**: Performance matches InsightFace benchmarks on LFW (>95% on standard test set)
6. **Processing Time**: <30 seconds per document on CPU, <15 seconds on GPU (measurable)
7. **System Uptime**: >99% during demo period (measurable)

### What We CANNOT Measure (Due to Lack of Ground Truth)
- ❌ Forgery detection accuracy (no real forged passports to test against)
- ❌ False positive rate on sophisticated forgeries (no access to real fraud cases)
- ❌ System effectiveness in preventing fraud (no deployment data)

### Honest Success Statement
**MVP Success = Working passport verification pipeline with quality image assessment, accurate OCR, rule-based validation, and optional face verification. All findings presented clearly to human reviewers who make final decisions.**

We explicitly do NOT claim:
- Ability to detect sophisticated forgeries
- Calibrated fraud risk assessment
- Production-ready autonomous screening
- Validation on real-world fraud cases

### Functional Success
1. Complete document processing pipeline functional
2. All 10 core modules integrated and testable
3. Explainable risk reports generated for each document
4. Secure audit trail operational
5. Human review interface functional

### Demo Success
1. Live demonstration of 5+ document types
2. Clear visualization of AI decision-making process
3. Successful detection of at least 2 types of tampering
4. Working face verification with test images
5. Complete screening report generation

## Ethical Considerations

### Bias Mitigation
- Evaluate model performance across diverse demographics
- Monitor for discriminatory patterns in risk scoring
- Regular fairness audits

### Transparency
- Explain AI limitations clearly to end users
- Distinguish between high-confidence and uncertain predictions
- Document known failure modes

### Human Oversight
- AI assists but does not replace human decision-making
- Humans must have authority to override AI recommendations
- Clear escalation procedures for disputed cases

### Data Protection
- Minimize collection of sensitive biometric data
- Secure destruction of uploaded documents after processing
- Access controls preventing unauthorized viewing

## Technology Constraints

### Must Use
- **Frontend**: React, TypeScript, Tailwind CSS
- **Backend**: Python, FastAPI
- **Database**: PostgreSQL
- **AI/ML**: PyTorch, OpenCV, PaddleOCR

### Preferred (Justified Alternatives Allowed)
- Pre-trained models from established research (ArcFace, ResNet)
- Standard authentication libraries (JWT, bcrypt)
- Established image forensics techniques

### Explicitly Prohibited
- Closed-source commercial APIs for core AI functionality
- Hardcoded predictions or fake AI results
- Storing unnecessary biometric data
- Deployment without security review

## Development Phases

### Phase 1: Foundation (Week 1-2)
- Project structure setup
- Database schema design
- Authentication system
- File upload and storage
- Basic frontend scaffolding

### Phase 2: OCR & Validation (Week 3-4)
- PaddleOCR integration
- MRZ parsing implementation
- Field extraction for 5 document types
- Document validation logic
- Unit testing

### Phase 3: AI Models (Week 5-6)
- Face verification model integration
- Tampering detection research and implementation
- Risk scoring engine
- Model evaluation and calibration

### Phase 4: Integration & UI (Week 7-8)
- Frontend-backend integration
- Screening report generation
- Human review interface
- Audit trail implementation

### Phase 5: Testing & Demo (Week 9-10)
- End-to-end testing
- Security audit
- Performance optimization
- Demo preparation
- Documentation finalization

## Known Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Limited training data for forgery detection | High | Use synthetic datasets (IDNet, SIDTD), transfer learning, clearly document limitations |
| Face verification false matches | High | Set conservative thresholds, require human review for medium-confidence matches |
| OCR errors on poor quality images | Medium | Implement image quality checks upfront, provide confidence scores |
| Processing time exceeds target | Medium | Optimize models, use GPU acceleration, implement async processing |
| Privacy compliance complexity | High | Consult privacy frameworks early, implement data minimization, document retention policies |

## References

### Research Papers
- [IDNet Dataset for Identity Document Analysis](https://arxiv.org/pdf/2408.01690v2) - Synthetic document dataset
- [SIDTD: Synthetic ID and Travel Documents](https://arxiv.org/html/2401.01858v1) - Forgery detection dataset
- [DF-Net: Image Forgery Detection](https://arxiv.org/pdf/2503.22398.pdf) - State-of-the-art forgery detection
- [ArcFace: Face Recognition](https://www.insightface.ai/blog/the-evolution-of-face-recognition-with-neural-networks-from-deepface-to-arcface-and-beyond) - Face verification models

### Standards
- ICAO Doc 9303: Machine Readable Travel Documents
- ISO/IEC 19794: Biometric data interchange formats

### Open Source Tools
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) - Multilingual OCR
- [DeepFace](https://github.com/serengil/deepface) - Face verification framework
- [OpenCV](https://opencv.org/) - Computer vision library

## Document Version

- Version: 2.0 (Major Revision)
- Last Updated: 2025-01-16
- Status: Post-Critical Architecture Review - Approved Scope
- Previous Version: 1.0 (Pre-review - unrealistic scope)
- Next Review: After Phase 2 Implementation

## Major Changes from Version 1.0

**Scope Reduction**:
- Document types: 5 → 1 (Passport only for MVP)
- Rationale: Quality over quantity, realistic 10-week timeline

**Tampering Detection Removal**:
- Removed: ELA, noise analysis, deep learning forgery detection
- Added: Image quality assessment only
- Rationale: No suitable dataset, high false positive rate, scientifically unsound

**Risk Engine Redesign**:
- Removed: Arbitrary weighted risk score (0-100)
- Added: Structured assessment with clear status per module
- Rationale: No calibration data, false precision, not actionable

**Human Oversight Strengthened**:
- Clarified: ALL documents require human decision
- Removed: Any suggestion of autonomous approval/rejection
- Rationale: System assists humans, never replaces them

**Success Criteria Honesty**:
- Removed: Unmeasurable accuracy claims
- Added: Only claims we can verify with test data
- Rationale: Scientific integrity, manage expectations
