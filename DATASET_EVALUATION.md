# Dataset Evaluation for Document Fraud Detection

**Evaluation Date**: 2025-01-16  
**Purpose**: Assess availability, suitability, and licensing of datasets for training document forgery detection models  
**Conclusion**: **No suitable dataset available for passport forgery detection**

---

## Executive Summary

A thorough investigation was conducted to identify publicly available datasets for training document forgery detection models. The findings are **conclusive and disappointing**:

- **IDNet**: Available, but contains driver's licenses and IDs - NOT passports
- **SIDTD**: Limited availability, insufficient passport coverage
- **Real Forged Passports**: No public dataset exists
- **Conclusion**: Deep learning forgery detection is **NOT FEASIBLE** for passport MVP

---

## IDNet Dataset

### Verification

**Source**: [https://gts.ai/dataset-download/idnet-identity-analysis-image-dataset/](https://gts.ai/dataset-download/idnet-identity-analysis-image-dataset/)  
**Research Paper**: [https://arxiv.org/pdf/2408.01690v2](https://arxiv.org/pdf/2408.01690v2)  
**Status**: ✅ VERIFIED - Publicly available

### Dataset Specifications

**Size**: 
- 597,900 images (one source)
- 837,060 images (another source - likely includes additional variations)
- ~400-490 GB storage

**Document Types**:
- ✅ US driver's licenses (10 states)
- ✅ European identity cards (10 countries)
- ❌ **NO passports**

**Manipulation Types**:
- Text field editing (name, DOB, ID number)
- Photo replacement
- Face morphing
- Hologram removal/alteration

### Licensing

**Stated License**: Research use  
**Commercial Use**: Requires separate license agreement  
**Redistribution**: Not specified - likely prohibited

**Critical Note**: "Research use" typically means:
- ✅ Academic research projects
- ✅ Non-commercial prototypes
- ❌ Commercial products
- ❌ Government deployments without specific agreement

**Action Required**: Contact dataset authors for commercial use terms before any deployment.

### Suitability for Our Project

**Passport Forgery Detection**: ❌ **NOT SUITABLE**

**Reasons**:
1. Dataset contains driver's licenses and IDs, NOT passports
2. Passport forgery patterns differ from ID/license forgeries
3. MRZ (Machine Readable Zone) tampering not covered
4. Security features differ (passports have sophisticated features)
5. Model trained on IDs won't transfer to passports

**Could Use For**: Training a driver's license or ID forgery detector (future work, not MVP)

**Cannot Use For**: Passport forgery detection (our MVP focus)

---

## SIDTD Dataset

### Verification

**Source**: Research paper [https://arxiv.org/html/2401.01858v1](https://arxiv.org/html/2401.01858v1)  
**Status**: ⚠️ PARTIALLY VERIFIED - Paper exists, actual dataset access unclear

### Dataset Specifications

**Size**: Not clearly specified in abstract (smaller than IDNet)

**Document Types**: 
- Synthetic identity documents
- Travel documents mentioned
- ✅ Possibly includes passports (unclear from available info)

**Manipulation Types**: Various forgery techniques (details not fully public)

### Licensing

**Unknown** - Paper does not provide download link or licensing terms

**Action Required**: Would need to contact authors to request dataset access

### Suitability for Our Project

**Passport Forgery Detection**: ❌ **NOT PRACTICAL**

**Reasons**:
1. Dataset availability unclear (may require author approval)
2. Size and content not well-documented
3. Cannot verify passport coverage without access
4. Timeline risk - obtaining dataset may take weeks
5. Even if available, likely synthetic data only

**Decision**: Do not pursue for MVP given uncertainty and timeline constraints.

---

## Real Forged Passport Dataset

### Investigation Results

**Public Datasets**: ❌ **NONE EXIST**

**Reasons**:
1. **Legal**: Possessing forged identity documents is illegal in most jurisdictions
2. **Security**: Law enforcement does not publicly release forgery samples (aids criminals)
3. **Privacy**: Real documents contain PII that cannot be publicly shared
4. **Operational Security**: Revealing detection capabilities aids forgers

### Alternative Sources Considered

**Law Enforcement Partnerships**:
- Requires official partnership with immigration/border control agencies
- Multi-month approval process
- Restricted use terms (no public release)
- Not feasible for 10-week student project

**Synthetic Forgery Generation**:
- Could create our own synthetic forgeries
- Problem: No ground truth that forgeries resemble real ones
- Cannot validate that synthetic patterns match real-world forgery techniques
- Risk: Train on synthetic, fail on real

**Academic Collaborations**:
- Some universities have restricted datasets
- Requires IRB approval, NDAs, restricted use
- Timeline incompatible with SIH schedule

### Conclusion

**Real forged passport data**: ❌ **INACCESSIBLE**

**Impact**: Cannot train supervised model for passport forgery detection

**Recommendation**: Do not attempt forgery detection without appropriate training data

---

## Passport-Specific Datasets (Non-Forgery)

### MIDV-500 / MIDV-2019

**Content**: Real identity documents captured in various conditions  
**Forgery Data**: ❌ NO - only authentic documents  
**Use Case**: OCR training, not forgery detection  
**Passports**: Limited coverage

### ICAO 9303 Specimens

**Content**: Official specimen passport examples  
**Source**: ICAO public key directory  
**Forgery Data**: ❌ NO - only valid specimens  
**Use Case**: Testing OCR and MRZ parsing, not forgery detection

---

## Alternative Approaches Evaluated

### 1. Unsupervised Anomaly Detection

**Idea**: Train on legitimate documents, flag anomalies

**Problems**:
- Requires large dataset of real legitimate passports (privacy issues)
- High false positive rate (legitimate variations flagged as anomalies)
- Cannot distinguish "unusual but legitimate" from "forged"
- No validation possible without ground truth forgeries

**Verdict**: ❌ Not suitable for MVP

---

### 2. Transfer Learning from General Image Manipulation

**Idea**: Use models trained on general image manipulation (photos), apply to documents

**Problems**:
- Photo manipulation ≠ document forgery
- Different manipulation techniques (ELA works on photos, not scanned docs)
- Different attack vectors (paste in Photoshop vs. professional document alteration)
- No evidence of transfer effectiveness
- High false positive rate expected

**Verdict**: ❌ Not suitable for MVP

---

### 3. Traditional Image Forensics (ELA, Noise Analysis)

**Idea**: Use classical techniques without machine learning

**Problems**:
- ELA: 40-60% false positive rate on legitimate documents
- Noise analysis: Doesn't work on scanned documents (uniform scanner noise)
- No learning component - cannot improve with data
- Well-known to forgers, easily evaded

**Verdict**: ❌ Not suitable for fraud detection, OK for quality assessment

---

## Recommended Approach (MVP)

### Image Quality Assessment ONLY

**What We CAN Do Without Training Data**:

1. **Resolution Check**: Flag images below minimum resolution
2. **Blur Detection**: Detect out-of-focus images (Laplacian variance)
3. **Lighting Assessment**: Flag overexposed/underexposed images
4. **Glare Detection**: Detect glare on document surface
5. **Format Validation**: Check expected image format and compression

**What This Achieves**:
- ✅ Rejects poor quality submissions that hinder verification
- ✅ Provides actionable feedback (re-scan, better lighting)
- ✅ No training data required
- ✅ Deterministic, testable

**What This Does NOT Achieve**:
- ❌ Cannot detect forgeries
- ❌ Cannot detect document alterations
- ❌ Cannot replace forensic examiner

**Honest Assessment**: This is quality control, not fraud detection.

---

## Dataset Requirements for Future Work

If sophisticated forgery detection is attempted in the future, the following would be required:

### Minimum Dataset Requirements

1. **Size**: 10,000+ forged passports (balanced with legitimate)
2. **Diversity**:
   - Multiple forgery techniques (text alteration, photo replacement, MRZ tampering)
   - Various countries (different security features)
   - Different forgery quality levels (amateur to professional)
3. **Labels**:
   - Binary (forged/legitimate)
   - Forgery type classification
   - Tampered region annotations
4. **Quality**: High-resolution scans, controlled conditions
5. **Licensing**: Explicit permission for model training and evaluation
6. **Ground Truth**: Verified by forensic document examiners

### Estimated Effort to Create

- **Time**: 6-12 months
- **Cost**: $50,000-$200,000 (data collection, labeling, legal agreements)
- **Expertise**: Forensic document examiners, legal counsel, data scientists
- **Partnerships**: Law enforcement, immigration agencies

**Conclusion**: Not feasible for SIH project.

---

## Lessons Learned

### What We Assumed (Incorrectly)

1. ❌ "Public datasets of document forgeries exist"
2. ❌ "IDNet contains all document types including passports"
3. ❌ "Models trained on IDs transfer to passports"
4. ❌ "Synthetic data is sufficient for validation"
5. ❌ "ELA and noise analysis work on scanned documents"

### What We Verified (Correctly)

1. ✅ IDNet exists and is accessible
2. ✅ IDNet contains IDs and licenses (NOT passports)
3. ✅ No public dataset of real forged passports
4. ✅ Training data is critical for supervised learning
5. ✅ Image quality assessment is feasible without training data

### Impact on Architecture

**Before Dataset Evaluation**:
- Planned: Deep learning forgery detection
- Planned: ELA + noise analysis + ML ensemble
- Expected: 75%+ AUC on forgery detection

**After Dataset Evaluation**:
- Revised: Image quality assessment only
- Revised: No forgery detection claims
- Realistic: Quality flags, not fraud detection

---

## Recommendations

### For MVP (10 weeks)

1. ✅ **Implement**: Image quality assessment
   - Resolution, blur, lighting, glare checks
   - Actionable feedback for users
   - Deterministic, testable

2. ❌ **Do NOT Implement**: Forgery detection
   - No suitable training data
   - Would produce unusable false positive rates
   - Scientifically unsound without validation

3. ✅ **Document Honestly**: 
   - System performs quality checks only
   - Cannot detect sophisticated forgeries
   - Requires expert human review

### For Future Work (Post-SIH)

1. **Pursue Dataset Partnerships**: Contact immigration agencies, law enforcement
2. **Evaluate Transfer Learning**: Test general manipulation models on documents
3. **Consider Anomaly Detection**: If large legitimate passport dataset available
4. **Incremental Approach**: Start with OBVIOUS forgery detection (missing security features)

### For Other Document Types

1. **Driver's Licenses**: IDNet is suitable - could implement for licenses
2. **National IDs**: IDNet is suitable - could implement for IDs
3. **Passports**: NO suitable dataset - quality assessment only

---

## Summary Table

| Dataset | Available | Contains Passports | Contains Forgeries | Licensing | Suitable for MVP |
|---------|-----------|-------------------|-------------------|-----------|------------------|
| **IDNet** | ✅ Yes | ❌ No | ✅ Yes | Research use | ❌ No (wrong doc type) |
| **SIDTD** | ⚠️ Unclear | ⚠️ Maybe | ⚠️ Maybe | Unknown | ❌ No (unavailable) |
| **Real Forged Passports** | ❌ No | N/A | N/A | N/A | ❌ No (doesn't exist) |
| **MIDV-500** | ✅ Yes | ⚠️ Limited | ❌ No | Research | ❌ No (no forgeries) |
| **ICAO Specimens** | ✅ Yes | ✅ Yes | ❌ No | Public | ✅ Yes (for OCR testing) |

---

## Conclusion

**Finding**: No suitable dataset exists for training a supervised passport forgery detection model.

**Implication**: Deep learning forgery detection is NOT FEASIBLE for MVP.

**Decision**: Remove forgery detection from architecture. Implement image quality assessment only.

**Honesty**: Document clearly that system cannot detect sophisticated forgeries.

---

**Evaluation Completed**: 2025-01-16  
**Evaluator**: Senior Software Architect  
**Status**: COMPLETE  
**Decision**: APPROVED for revised MVP scope (quality assessment only)  
**Document Version**: 1.0
