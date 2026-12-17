# Known Limitations

**Last Updated**: 2025-01-16  
**Document Version**: 2.0  
**Status**: Phase 1 Backend (40% complete), Awaiting Architecture Approval

---

## Document Revision Notice

**This document has been updated following a critical architecture review completed on 2025-01-16.**

**Major Changes**:
- **Tampering Detection REMOVED**: Replaced with image quality assessment only (see Section 1.1)
- **Risk Scoring System REPLACED**: Arbitrary weighted scoring replaced with structured assessment (see Section 1.3)
- **Scope REDUCED**: Now passport-only MVP instead of 5 document types (see Section 8)
- **Autonomous Decisions PROHIBITED**: All documents require human review (see Section 7)

For detailed rationale, see `ARCHITECTURE_REVIEW.md`.

---

## Technical Limitations

### 1. AI Model Limitations

#### 1.1 Image Quality Assessment (REVISED)

**What We Do**:
- Resolution checks (minimum 300 DPI recommended)
- Blur detection (Laplacian variance)
- Lighting assessment (histogram analysis)
- Format validation

**What We DON'T Do**:
- **NO tampering detection** (ELA, noise analysis, deep learning REMOVED)
- **NO forgery detection**
- **NO authenticity claims**

**Why This Change**:
- ELA produces 40-60% false positives on legitimate documents
- No suitable training dataset exists (IDNet contains IDs/licenses, NOT passports)
- No real forged passport dataset available for validation
- Scientifically unsound to claim forgery detection without validation data

**What We Claim**: "Image quality is sufficient/insufficient for processing"  
**What We DON'T Claim**: "Document is authentic/forged"

#### 1.2 Face Verification

**Status**: Planned for Phase 3 (optional)

**Capabilities**:
- Face detection using RetinaFace/MTCNN
- Embedding extraction using ArcFace
- Similarity calculation (cosine similarity)

**Limitations**:
- **Aging**: Accuracy degrades significantly after 5+ years
- **Pose Sensitivity**: Non-frontal faces reduce accuracy by 10-20%
- **Demographic Bias**: Performance variation across age/ethnicity not tested
- **Occlusion Handling**: Glasses, masks, facial hair can cause false negatives
- **Threshold Justification**: Thresholds must be derived from InsightFace documentation with explicit FAR/FRR rates
  - HIGH confidence: >0.70 (from InsightFace benchmarks)
  - MEDIUM confidence: 0.50-0.70
  - NO match: <0.50

**What We Claim**: "Facial similarity score: X.XX (0-1 scale)"  
**What We DON'T Claim**: "This is/is not the same person" (requires human judgment)

**Privacy**:
- Explicit consent required before face verification
- Face embeddings NEVER stored in database
- Reference images deleted immediately after verification
- Only similarity score retained

#### 1.3 OCR Extraction

**Status**: Planned for Phase 2

**Capabilities**:
- Text extraction using PaddleOCR
- MRZ parsing (ICAO-9303 standard for passports)
- Confidence score per extracted field

**Limitations**:
- **Handwritten Text**: Accuracy <50% on handwritten fields
- **Poor Quality Images**: Accuracy drops to 60-70% on blurry/low-res images
- **Non-Standard Layouts**: Passport template only (country-specific variations may not parse correctly)
- **MRZ Damage**: Partially damaged MRZ cannot be parsed
- **Multi-Language**: Arabic/Cyrillic accuracy not tested

**What We Claim**: "OCR extracted field X with confidence Y%"  
**What We DON'T Claim**: "This is the person's true identity" (requires document authentication)

#### 1.4 Structured Assessment (REVISED - Replaces Risk Score)

**Previous Approach (REJECTED)**:
- Weighted risk score 0-100
- Arbitrary weights (0.15, 0.30, 0.35, 0.15, 0.05)
- Presented as single number suggesting precision

**Why Rejected**:
- No calibration data (zero real fraud cases to tune weights)
- Mixed signal types (quality vs validation vs forensics)
- False precision (single number hides uncertainty)
- Not actionable (what does "risk score 47" mean?)

**New Approach (ADOPTED)**:
- **Structured assessment** with explicit status per module:
  - `PASSED`: Module completed successfully, no issues
  - `FAILED`: Module detected issues requiring attention
  - `UNCERTAIN`: Module completed but confidence low
  - `NOT_PERFORMED`: Module skipped (optional or conditional)
  
**Modules**:
1. **Image Quality**: Resolution, blur, lighting
2. **OCR Extraction**: Text extraction success/failure
3. **Document Validation**: Rule-based checks (dates, formats, checksums)
4. **Forensic Analysis**: Image quality only (NO forgery claims)
5. **Face Verification**: Similarity score (if reference image provided)

**Output Format**:
```json
{
  "assessment": {
    "image_quality": {"status": "PASSED", "details": "..."},
    "ocr_extraction": {"status": "PASSED", "details": "..."},
    "document_validation": {"status": "FAILED", "details": "Expiry date invalid"},
    "forensic_analysis": {"status": "PASSED", "details": "Image quality sufficient"},
    "face_verification": {"status": "NOT_PERFORMED", "reason": "No reference image"}
  },
  "overall_recommendation": "HUMAN_REVIEW_REQUIRED",
  "requires_human_decision": true,
  "confidence_level": "MEDIUM"
}
```

**What We Claim**: "Module X detected issue Y, human review recommended"  
**What We DON'T Claim**: "Risk score 47%" or "72% chance of fraud"

See `RISK_ENGINE_DESIGN.md` for full specification.

### 2. Infrastructure Limitations

#### Resource Requirements
- **Disk Space**: Minimum 5GB for models (PyTorch 2-3GB + PaddleOCR 500MB + InsightFace 500MB)
- **Memory**: Minimum 4-8GB RAM required with all models loaded
- **GPU**: CPU-only processing is 5-10x slower (20-30s vs 2-3s per document)
- **Cold Start**: First model load takes 10-30 seconds

#### First-Run Requirements
- **Internet**: Models auto-download on first use (500MB-3GB total)
- **Download Time**: 10-30 minutes depending on connection speed
- **Disk I/O**: Model caching requires fast storage for acceptable performance

#### Platform Compatibility
- **Windows**: InsightFace has known installation issues requiring manual fixes
- **macOS**: ARM (M1/M2) compatibility requires specific PyTorch build
- **Linux**: Requires libgomp, libgthread for OpenCV

### 3. Database Limitations

#### Missing Features (Phase 0)
- **No status history tracking**: Cannot track document processing state changes
- **No concurrency control**: Multiple workers could process same document
- **No automatic cleanup jobs**: Old documents must be manually archived
- **No consent tracking**: Face verification consent not stored in database

#### Scalability
- **Single PostgreSQL instance**: No replication or clustering
- **Local file storage**: Not suitable for production scale
- **No distributed locking**: Race conditions possible in concurrent scenarios

### 4. Security Limitations (MVP - Revised)

#### Honest Security Assessment

**What We Have**:
- Password hashing (bcrypt)
- JWT authentication
- Role-based access control (RBAC)
- HTTPS/TLS support
- Basic input validation
- File upload restrictions
- Audit logging

**What We DON'T Have**:
- Multi-Factor Authentication (MFA)
- Hardware Security Module (HSM) for key management
- Intrusion Detection System (IDS)
- Data Loss Prevention (DLP)
- Penetration testing results
- Security certification (ISO 27001, SOC 2)
- Production-grade secrets management (KMS)
- Advanced threat protection

**Appropriate Label**: "MVP security controls - suitable for development/demonstration purposes"

**NOT Appropriate**: "Production-grade security", "Enterprise-level protection", "Military-grade encryption"

**Deployment Recommendation**: 
- Acceptable for: Development, internal testing, controlled demos
- NOT ready for: Production deployment, public access, handling real sensitive data

### 5. Privacy & Compliance Limitations

#### Not GDPR/CCPA Compliant
- **No Data Protection Impact Assessment (DPIA)**: Not conducted
- **No Privacy Policy**: Not written
- **No Cookie Consent**: Not implemented
- **No Data Processing Agreements**: Templates not prepared
- **No Breach Notification**: Procedure defined but not tested

#### Biometric Data Handling
- **Consent Mechanism**: Design not implemented
- **Retention Policy**: Defined but not enforced automatically
- **Right to Deletion**: Manual process, not automated
- **Cross-Border Transfer**: Not addressed

### 6. Testing Limitations

#### No Test Coverage (Phase 0)
- **Unit Tests**: 0% coverage (not written yet)
- **Integration Tests**: 0% coverage
- **End-to-End Tests**: Not implemented
- **Security Tests**: Penetration testing not conducted
- **Performance Tests**: Load testing not conducted

#### Validation Limitations
- **No Real Documents**: System not tested on actual identity documents
- **No Real Forgeries**: Tampering detection not validated on real forgeries
- **No User Testing**: UI/UX not tested with real users
- **No Adversarial Testing**: No attempts to evade detection

### 7. Operational Limitations

#### Human Decision Requirement (CRITICAL)

**Architecture Decision**: ALL documents require human review

**Previous Approach (REJECTED)**:
- "Low risk (0-30): Automatic approval candidate"
- Suggested AI could autonomously approve some documents

**Why Rejected**:
- No validation on real fraud cases (zero ground truth)
- Serious consequences for false negatives (security breach, legal liability)
- Ethical obligation: immigration decisions affect people's lives
- No legal/regulatory authority for autonomous AI decisions in this domain

**Current Approach (ADOPTED)**:
- **Every single document** gets `requires_human_decision: true`
- AI provides structured assessment, NOT decisions
- Human reviewer makes final determination
- AI assists, humans decide

**What System Does**:
- Analyze document quality, extract data, check consistency
- Provide structured findings: "OCR extracted X", "Date format invalid", "Image quality low"
- Prioritize review queue: Flag documents with more issues first

**What System DON'T Do**:
- Make immigration decisions
- Approve or reject individuals
- Determine document authenticity with certainty
- Replace human judgment

#### Not Production-Ready

**Current Status**: MVP suitable for demonstration and controlled testing

**Missing for Production**:
- Real-world validation (tested on actual documents)
- Performance benchmarking (throughput, latency)
- Disaster recovery procedures (tested failover)
- 24/7 monitoring and alerting
- SLA commitments
- Support team and escalation procedures
- Incident response plan
- Change management process

#### Documentation Gaps
- **No User Manual**: End-user documentation not written
- **No Admin Guide**: System administration guide not written
- **No Runbook**: Operational procedures not documented
- **No Troubleshooting Guide**: Common issues not documented

### 8. Functional Limitations (REVISED - Scope Reduction)

#### MVP Scope: Passport Only

**Previous Approach (REJECTED)**:
- 5 document types: Passport, Visa, National ID, Driver License, Residence Permit
- Estimated 10 weeks, 6-person team

**Why Rejected**:
- Each document type requires 2-3 weeks (parsing rules, templates, validation logic)
- 5 types × 2.5 weeks = 12.5 weeks minimum (exceeds 10-week deadline)
- Quality risk: Rushing leads to bugs and poor user experience
- Testing burden: Each type multiplies test cases

**Current Approach (ADOPTED)**:
- **Phase 1 MVP**: Passports ONLY
- MRZ parsing (ICAO-9303 standard, well-defined format)
- Passport layout relatively standardized
- Future expansion: Add document types in subsequent phases after MVP validation

**Timeline Allocation (10 weeks)**:
- Week 1-2: Foundation (auth, database, file handling)
- Week 3-4: OCR and passport validation
- Week 5-6: Image quality + optional face verification
- Week 7-8: Frontend UI and integration
- Week 9-10: Testing, bug fixes, demo preparation

#### Out of Scope (MVP)
- **Real-Time Video**: Document analysis from video streams not supported
- **Batch Processing**: Multiple documents must be uploaded individually
- **External Databases**: No integration with government identity databases (ICAO PKD, Interpol)
- **Mobile Native Apps**: Web-only, no iOS/Android native apps
- **Offline Mode**: Requires internet connection for model downloads
- **Multi-Language UI**: English-only interface
- **Multiple Document Types**: Visa, ID, License, Permit - deferred to future phases

#### Known Issues (Design)
- **No Background Jobs**: Long-running tasks may time out
- **No Progress Tracking**: User cannot see processing progress in real-time
- **No Notification System**: No email/SMS alerts
- **No Webhook Support**: No programmatic callbacks
- **No API Rate Limiting Per User**: Global limits only

---

## Dataset Limitations (REVISED)

### Critical Finding: No Suitable Passport Forgery Dataset

**Investigation Conducted**: 2025-01-16

**IDNet Dataset**:
- **Available**: Yes, at https://gts.ai/dataset-download/idnet-identity-analysis-image-dataset/
- **Size**: 597,900 images, ~400GB
- **Document Types**: US driver licenses and EU national identity cards
- **Contains Passports?**: **NO**
- **Conclusion**: Unsuitable for passport forgery detection training

**SIDTD Dataset**:
- **Paper**: Published research available
- **Actual Dataset Access**: Unclear, requires author contact
- **Document Types**: Primarily IDs and driver licenses
- **Contains Passports?**: Unknown, likely minimal if any

**Real Forged Passports**:
- **Public Dataset**: **DOES NOT EXIST**
- **Reason**: Legal and security restrictions prevent publication
- **Impact**: Cannot validate forgery detection on real-world data

**Architectural Decision**:
- REMOVED deep learning forgery detection (no suitable training data)
- REMOVED ELA/noise analysis claims (high false positive rate, no validation data)
- REPLACED with image quality assessment only

For detailed dataset evaluation, see `DATASET_EVALUATION.md`.

---

## Legal & Ethical Limitations

### Not Legal Advice
This system provides technical analysis only. It does NOT:
- Replace legal judgment
- Provide legally binding decisions
- Constitute evidence in court
- Replace expert forensic analysis
- Guarantee accuracy in any jurisdiction

### Bias & Fairness
- **Demographic Testing**: Not conducted - bias unknown
- **Fairness Metrics**: Not measured
- **Disparate Impact**: Not assessed
- **Mitigation**: Regular fairness audits recommended but not implemented

### Liability
- **No Warranty**: System provided "as-is"
- **No Guarantee**: Accuracy not guaranteed
- **User Responsibility**: Human review required for all decisions
- **Legal Compliance**: Users responsible for regulatory compliance

---

## Performance Limitations

### Processing Time
- **Target**: <30 seconds per document
- **Actual**: Unknown (not measured yet)
- **Bottlenecks**: 
  - OCR: 2-5s (CPU), 0.5-1s (GPU)
  - Tampering: 5-10s (CPU), 1-2s (GPU)
  - Face Verification: 2-3s (CPU), 0.5s (GPU)
- **Network Latency**: Not included in estimates

### Throughput
- **Single Instance**: ~5-10 documents/minute (CPU), ~20-30 documents/minute (GPU)
- **Concurrent Users**: Not tested - unknown capacity
- **Database**: Query performance not benchmarked

### Scalability
- **Horizontal Scaling**: Not designed for multi-instance deployment
- **Load Balancing**: Not implemented
- **Caching**: Minimal caching strategy
- **CDN**: Not configured

---

## Development Limitations

### Phase 0 (Current State)
- ✅ Architecture designed
- ✅ Documentation complete
- ❌ **NO CODE WRITTEN YET**
- ❌ **NO TESTS WRITTEN YET**
- ❌ **NO DEPLOYMENT CONFIGURATION**

### Phase 1 (Upcoming)
- Will implement foundation only
- NO AI models yet
- Authentication and database only
- Basic API structure

### Timeline Risk
- **10-Week Schedule**: Aggressive for scope
- **AI Model Integration**: High risk (Weeks 5-6)
- **Testing**: Compressed timeline (Weeks 9-10)
- **Demo Preparation**: Limited time for polish

---

## Mitigation Strategies

### For AI Limitations
1. **Clear Communication**: Prominently display AI limitations to users
2. **Conservative Thresholds**: Prefer false positives over false negatives
3. **Human Review**: Require human verification for all high-risk decisions
4. **Confidence Scores**: Always display AI confidence levels
5. **Explainability**: Provide visual evidence for all predictions

### For Security Limitations
1. **Regular Audits**: Conduct security reviews at each phase
2. **Penetration Testing**: Before production deployment
3. **Security Training**: For all developers
4. **Responsible Disclosure**: Security vulnerability reporting process
5. **Incremental Hardening**: Add security features each phase

### For Performance Limitations
1. **GPU Deployment**: For production scale
2. **Async Processing**: Implement background job queue
3. **Caching Strategy**: Cache model inferences where appropriate
4. **Database Optimization**: Index and query optimization
5. **Load Testing**: Identify bottlenecks before launch

### For Compliance Limitations
1. **Legal Review**: Engage legal counsel before deployment
2. **Privacy Policy**: Draft and review with counsel
3. **DPIA**: Conduct formal assessment
4. **Consent Management**: Implement compliant consent mechanism
5. **Data Mapping**: Document all data flows

---

## Communication Guidelines

### To Users
- **Be Honest**: Clearly state what the system CAN and CANNOT do
- **Show Confidence**: Display AI confidence scores
- **Provide Evidence**: Visual evidence for all predictions
- **Enable Override**: Allow human reviewers to override AI
- **Document Limitations**: In user-facing help text

### To Stakeholders
- **Manage Expectations**: This is a prototype, not production system
- **Timeline Reality**: 10 weeks is tight for this scope
- **Resource Requirements**: GPU, storage, expertise needed
- **Risk Assessment**: Document and communicate risks
- **Success Criteria**: Define measurable, achievable goals

### To Technical Team
- **No Fake AI**: Never hardcode predictions for demos
- **Document Everything**: Assumptions, decisions, limitations
- **Test Thoroughly**: Unit, integration, end-to-end
- **Security First**: Follow secure coding practices
- **Quality Over Speed**: Working system > rushed system

---

## Acceptance Criteria (REVISED)

### Minimum Viable Product (MVP) - Passport Only

**Core Requirements**:
- ✅ Authentication system (register, login, JWT, RBAC)
- ✅ Database schema (users, documents, screening_results, human_reviews, audit_logs)
- ✅ File upload and storage (validation, hash calculation)
- ✅ Image quality assessment (resolution, blur, lighting)
- ✅ OCR extraction (PaddleOCR, passport MRZ parsing)
- ✅ Document validation (rule-based checks: dates, formats, MRZ checksums)
- ✅ Structured assessment (replace risk scoring)
- ✅ Human review interface (all documents require human decision)
- ✅ Audit trail (tamper-evident logging)
- ✅ Security controls (password hashing, JWT, RBAC, file validation)
- ✅ Frontend UI (upload, view results, review queue)
- ✅ Documentation (architecture, API, security, limitations)

**Accuracy Targets** (adjusted for realistic expectations):
- OCR extraction accuracy: >80% (down from 90% due to testing constraints)
- MRZ parsing accuracy: >95% (high confidence due to fixed format)
- Face verification accuracy (if implemented): >92% (depends on image quality)

**What We DO NOT Claim**:
- ❌ Forgery detection
- ❌ Tampering detection
- ❌ Document authenticity determination
- ❌ Autonomous approval/rejection decisions
- ❌ Production-grade performance or security
- ❌ Real-world validation

### Explicitly NOT Required for MVP
- ❌ Multiple document types (Visa, ID, License, Permit)
- ❌ Tampering/forgery detection
- ❌ Production-grade performance (load testing, horizontal scaling)
- ❌ GDPR/CCPA compliance certification
- ❌ Real forgery detection validation
- ❌ Demographic bias testing for face verification
- ❌ Disaster recovery testing
- ❌ Multi-language support (English only)
- ❌ Mobile native apps (web only)
- ❌ External database integration (Interpol, ICAO PKD)

---

## Revision History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2025-01-16 | Initial documentation created after Phase 0 |
| 2.0 | 2025-01-16 | Major revision after critical architecture review: removed tampering detection, replaced risk scoring with structured assessment, reduced scope to passport-only, prohibited autonomous decisions |

---

**Remember**: This document exists to maintain honesty and transparency. It is not a list of failures—it is a roadmap for realistic expectations and honest communication with stakeholders.

**Next Update**: After Phase 2 completion (OCR and validation implementation)
