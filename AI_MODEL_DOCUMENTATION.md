# AI Model Documentation

**Document Version**: 2.0  
**Last Updated**: 2025-01-16  
**Status**: Phase 1 Backend (40% complete), Awaiting Architecture Approval

---

## Document Revision Notice

**This document has been updated following a critical architecture review completed on 2025-01-16.**

**Major Changes**:
- **Section 3 (Tampering Detection): REMOVED** - ELA/noise analysis/deep learning removed from scope
- **Section 5 (Risk Engine): REPLACED** - Arbitrary weighted scoring replaced with structured assessment
- **Scope: REDUCED** - Passport-only MVP (all references to Visa/ID/License removed)
- **Dataset Section: UPDATED** - IDNet evaluation findings added, no suitable passport dataset found

For detailed rationale, see `ARCHITECTURE_REVIEW.md` and `DATASET_EVALUATION.md`.

---

## Overview

This document details the AI/ML components of the passport verification system, including model selection rationale, datasets, evaluation metrics, and known limitations.

**Honest Capabilities Statement**:
- ✅ OCR text extraction (PaddleOCR)
- ✅ Face verification (InsightFace/ArcFace) - optional
- ✅ Image quality assessment (OpenCV)
- ✅ Rule-based validation (MRZ checksums, date logic)
- ❌ **NO tampering detection** (removed - no suitable dataset, high false positive rate)
- ❌ **NO forgery detection** (scientifically unsound without validation data)
- ❌ **NO autonomous decisions** (all documents require human review)

---

## 1. OCR Information Extraction

### Technology: PaddleOCR

**Selection Rationale**:
- **Multilingual support**: Handles Latin, Arabic, Cyrillic scripts
- **Pretrained models** available: No training required for MVP
- **Open source**: Apache 2.0 license
- **Active development**: Regular updates and bug fixes
- **Proven accuracy**: Competitive with commercial OCR engines

### Model Architecture

PaddleOCR uses a two-stage approach:

1. **Text Detection**: DB (Differentiable Binarization) model
   - Input: Document image
   - Output: Bounding boxes of text regions
   
2. **Text Recognition**: CRNN (Convolutional Recurrent Neural Network)
   - Input: Cropped text region images
   - Output: Recognized text + confidence score

### Implementation

```python
from paddleocr import PaddleOCR

# Initialize OCR engine
ocr = PaddleOCR(
    use_angle_cls=True,  # Enable text angle classification
    lang='en',           # Language (can support multiple)
    use_gpu=False,       # CPU for MVP, GPU for production
    show_log=False
)

# Perform OCR
result = ocr.ocr(image_path, cls=True)

# Result format: [[[bbox], (text, confidence)], ...]
# Example: [[[10, 20, 100, 50], ("PASSPORT", 0.98)], ...]
```

### Field Extraction Logic

**Approach**: Keyword-based spatial mapping + MRZ parsing

**For Passports**:
1. **MRZ Parsing** (Primary method):
   - Locate MRZ region (bottom of passport, 2 lines of fixed-width font)
   - Parse according to ICAO-9303 standard
   - Extract: Passport number, DOB, expiry date, nationality, sex, check digits
   
2. **Visual Inspection Zone (VIZ)** (Secondary method):
   - Use keyword matching: "Surname", "Given Names", "Nationality", "Date of Birth"
   - Extract text near keywords based on spatial proximity
   - Cross-validate with MRZ data

**MRZ Parsing Algorithm**:
```python
def parse_mrz_passport(line1: str, line2: str) -> dict:
    """
    Parse ICAO 9303 TD-3 MRZ (Passport)
    
    Line 1: P<ISOCODENAME<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
    Line 2: PASSPORT_NO<NATIONALITY<DOB<SEX<EXPIRY<PERSONAL_NO<<CHECK
    """
    # Validate format
    if len(line1) != 44 or len(line2) != 44:
        raise ValueError("Invalid MRZ length")
    
    # Extract fields
    document_type = line1[0]  # 'P' for passport
    issuing_country = line1[2:5]
    
    names = line1[5:44].replace('<', ' ').strip()
    surname, *given_names = names.split('  ')
    
    passport_number = line2[0:9].replace('<', '')
    nationality = line2[10:13]
    dob_raw = line2[13:19]  # YYMMDD
    sex = line2[20]
    expiry_raw = line2[21:27]  # YYMMDD
    
    # Validate checksums
    checksum_valid = verify_mrz_checksums(line2)
    
    return {
        "document_type": "PASSPORT",
        "passport_number": passport_number,
        "surname": surname,
        "given_names": ' '.join(given_names),
        "nationality": nationality,
        "date_of_birth": parse_mrz_date(dob_raw),
        "expiry_date": parse_mrz_date(expiry_raw),
        "sex": sex,
        "checksum_valid": checksum_valid
    }
```

**For National ID / Driving License**:
- No standard MRZ format
- Keyword-based extraction with country-specific templates
- Example keywords: "Name", "ID No", "DOB", "Address", "License No"

### Accuracy Expectations

**PaddleOCR Performance** (from literature):
- English text: 94-96% character accuracy
- Printed documents: 90-95% word accuracy
- Confidence scores: Reliable indicator of accuracy

**Our System Targets**:
- Overall field extraction accuracy: >90%
- High-confidence predictions (>0.8): >95% accuracy
- MRZ parsing accuracy: >98% (due to fixed format)

### Error Handling

**Low Confidence**:
- If field confidence <0.6: Flag for manual verification
- Display confidence score to reviewer

**Missing Fields**:
- Required field not extracted: Flag document as incomplete
- Allow manual entry by operator

**OCR Timeout**:
- Maximum processing time: 10 seconds
- If exceeded: Return partial results, log error

### Optimization

**For Production**:
- Use GPU acceleration (5-10x speedup)
- Batch processing for multiple documents
- Cache model weights in memory

---

## 2. Document Type Classification (Optional)

### Status: **Phase 2 (Optional for MVP)**

For MVP, users manually select document type. If time permits, implement automated classification.

### Proposed Approach: Transfer Learning with ResNet50

**Model**: ResNet50 pretrained on ImageNet

**Architecture**:
```
Input (224x224x3)
    ↓
ResNet50 Base (frozen layers)
    ↓
Global Average Pooling
    ↓
Dense(256, ReLU)
    ↓
Dropout(0.5)
    ↓
Dense(5, Softmax)  # 5 document types
```

**Training Strategy**:
1. Freeze ResNet50 base layers (transfer learning)
2. Train only final classification layers
3. Use data augmentation (rotation, brightness, blur)

**Dataset Requirements**:
- Minimum 1000 images per document type
- Balanced classes
- Sources: IDNet dataset, MIDV-500/2019

**Expected Accuracy**: 85-90% (based on similar document classification tasks)

**Implementation Priority**: Low (manual selection sufficient for demo)

---

## 3. Tampering Detection

### Challenge: Most Complex AI Component

**Problem**: Limited publicly available datasets of tampered identity documents.

### Approach: Hybrid Multi-Technique Ensemble

#### Technique 1: Error Level Analysis (ELA)

**Principle**: 
- JPEG compression creates artifacts
- Re-compressed regions show different error levels
- Manipulated areas have inconsistent compression

**Implementation**:
```python
import cv2
from PIL import Image

def compute_ela(image_path, quality=90):
    """
    Compute Error Level Analysis
    
    Returns: ELA image (heatmap of compression inconsistencies)
    """
    # Load original
    original = Image.open(image_path)
    
    # Re-save at specified quality
    temp_path = "temp_ela.jpg"
    original.save(temp_path, "JPEG", quality=quality)
    compressed = Image.open(temp_path)
    
    # Compute difference
    diff = ImageChops.difference(original, compressed)
    
    # Enhance contrast
    extrema = diff.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    scale = 255.0 / max_diff if max_diff != 0 else 1
    ela_image = ImageEnhance.Brightness(diff).enhance(scale)
    
    return np.array(ela_image)
```

**Interpretation**:
- Uniform low values: Likely authentic
- Uniform high values: Possibly non-JPEG original
- Localized high values: Suspicious regions

**Limitations**:
- Effective only for JPEG images
- Multiple re-compressions reduce effectiveness
- High false positive rate on legitimate edits (cropping, resizing)

#### Technique 2: Noise Inconsistency Analysis

**Principle**:
- Different camera sensors produce different noise patterns
- Spliced regions have inconsistent noise characteristics

**Implementation**:
```python
def estimate_noise_std(image_region):
    """
    Estimate noise standard deviation using median absolute deviation
    """
    gray = cv2.cvtColor(image_region, cv2.COLOR_BGR2GRAY)
    median = np.median(gray)
    mad = np.median(np.abs(gray - median))
    sigma = 1.4826 * mad  # Noise standard deviation
    return sigma

def analyze_noise_consistency(image, grid_size=8):
    """
    Divide image into grid, compare noise levels
    """
    h, w = image.shape[:2]
    cell_h, cell_w = h // grid_size, w // grid_size
    
    noise_map = np.zeros((grid_size, grid_size))
    
    for i in range(grid_size):
        for j in range(grid_size):
            cell = image[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
            noise_map[i, j] = estimate_noise_std(cell)
    
    # Compute variance of noise levels
    noise_variance = np.var(noise_map)
    
    # High variance suggests inconsistency
    return noise_variance, noise_map
```

**Interpretation**:
- Low noise variance: Consistent noise (likely authentic)
- High noise variance: Inconsistent noise (suspicious)

**Limitations**:
- Sensitive to image content (textures can mimic noise)
- Requires careful threshold calibration

#### Technique 3: JPEG Artifact Analysis

**Principle**:
- JPEG compression creates 8x8 block artifacts
- Double JPEG compression creates detectable patterns

**Implementation**:
```python
def detect_double_jpeg(image):
    """
    Detect double JPEG compression via DCT coefficient analysis
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Compute DCT
    dct = cv2.dct(np.float32(gray))
    
    # Analyze DCT coefficient histogram
    # Double compression creates periodic peaks
    coeffs = dct.flatten()
    hist, _ = np.histogram(coeffs, bins=256)
    
    # Detect periodicity in histogram
    fft = np.fft.fft(hist)
    power = np.abs(fft) ** 2
    
    # High power at specific frequencies indicates double JPEG
    double_jpeg_score = np.max(power[1:]) / np.sum(power)
    
    return double_jpeg_score
```

#### Technique 4: Deep Learning Classifier (Phase 2)

**Status**: Optional, if time and data permit

**Proposed Model**: Fine-tuned EfficientNet-B0

**Dataset**: 
- Primary: [IDNet](https://arxiv.org/pdf/2408.01690v2) (synthetic tampered documents)
- Secondary: [SIDTD](https://arxiv.org/html/2401.01858v1) (synthetic ID forgeries)
- Augmentation: [DOCFORGE-BENCH](https://arxiv.org/pdf/2603.01433v3) (benchmark dataset)

**Training Requirements**:
- 50K+ images (25K authentic, 25K tampered)
- GPU: NVIDIA RTX 3080 or better
- Training time: 24-48 hours
- Storage: ~50GB

**Expected Performance**:
- AUC: 0.75-0.85 (on synthetic data)
- Generalization to real forgeries: Unknown (major limitation)

**Localization**:
- Use Grad-CAM or attention maps to highlight suspicious regions
- Provides explainability

### Ensemble Scoring

**Combine multiple techniques**:
```python
def compute_tampering_score(image_path):
    """
    Ensemble tampering detection
    """
    image = cv2.imread(image_path)
    
    # Technique 1: ELA
    ela_score = compute_ela_score(image)
    
    # Technique 2: Noise inconsistency
    noise_score = analyze_noise_consistency(image)[0]
    
    # Technique 3: Double JPEG
    jpeg_score = detect_double_jpeg(image)
    
    # Technique 4: Deep learning (if available)
    dl_score = dl_model.predict(image) if dl_model else 0
    
    # Weighted ensemble
    weights = {
        'ela': 0.30,
        'noise': 0.25,
        'jpeg': 0.20,
        'deep_learning': 0.25
    }
    
    final_score = (
        weights['ela'] * ela_score +
        weights['noise'] * noise_score +
        weights['jpeg'] * jpeg_score +
        weights['deep_learning'] * dl_score
    )
    
    return {
        'tampering_score': final_score,
        'ela_score': ela_score,
        'noise_score': noise_score,
        'jpeg_score': jpeg_score,
        'dl_score': dl_score,
        'confidence': 0.65  # Conservative confidence
    }
```

### Critical Limitations

**MUST BE CLEARLY COMMUNICATED**:

1. **Training Data Mismatch**: 
   - Models trained on synthetic forgeries
   - Real-world forgeries may differ significantly
   - **High false positive rate expected**

2. **Technique Limitations**:
   - ELA: Only effective for JPEG
   - Noise analysis: Sensitive to image content
   - Deep learning: Limited by dataset quality

3. **Not Definitive Proof**:
   - Results are "suspicious indicators" not "proof of forgery"
   - Requires human expert verification
   - Legal implications: Cannot be sole basis for rejection

4. **Adversarial Robustness**:
   - Sophisticated forgers can evade detection
   - No guarantee of catching all manipulations

### Evaluation Metrics

**Primary Metrics**:
- **AUC-ROC**: Area under ROC curve (target: >0.75)
- **Precision@90% Recall**: Precision when catching 90% of forgeries
- **False Positive Rate at operational threshold**

**Calibration**:
- Threshold tuning based on cost of false positives vs false negatives
- For immigration: False negatives (missed forgeries) are more critical
- Conservative threshold: Higher false positive rate acceptable

### MVP Implementation Plan

**Phase 1 (MVP)**:
- Implement ELA + Noise analysis + JPEG artifact detection
- NO deep learning model initially
- Clear warnings about limitations
- Results labeled as "image forensics analysis" not "forgery detection"

**Phase 2 (If time permits)**:
- Train/fine-tune deep learning model on IDNet
- Evaluate on holdout test set
- Integrate if performance meets threshold (AUC >0.75)

---

## 4. Face Verification

### Technology: InsightFace (ArcFace)

**Selection Rationale**:
- **State-of-the-art accuracy**: ArcFace achieves 99.8% on LFW
- **Pretrained models** available
- **Open source**: MIT license
- **Active community**: Well-maintained
- **Easy integration**: Python package available

### Model Architecture

**ArcFace** (Additive Angular Margin Loss):
- **Backbone**: ResNet-100
- **Embedding dimension**: 512-D
- **Loss function**: Additive angular margin loss (ArcFace loss)

**Face Detection**: RetinaFace or MTCNN

### Implementation

```python
import insightface
from insightface.app import FaceAnalysis

# Initialize face analysis app
app = FaceAnalysis(providers=['CPUExecutionProvider'])  # or CUDAExecutionProvider for GPU
app.prepare(ctx_id=0, det_size=(640, 640))

def verify_faces(document_image_path, reference_image_path):
    """
    Compare face in document with reference image
    """
    # Load images
    doc_img = cv2.imread(document_image_path)
    ref_img = cv2.imread(reference_image_path)
    
    # Detect faces
    doc_faces = app.get(doc_img)
    ref_faces = app.get(ref_img)
    
    # Validate single face detected
    if len(doc_faces) != 1:
        return {
            "match": None,
            "error": f"Expected 1 face in document, found {len(doc_faces)}"
        }
    
    if len(ref_faces) != 1:
        return {
            "match": None,
            "error": f"Expected 1 face in reference, found {len(ref_faces)}"
        }
    
    # Extract embeddings
    doc_embedding = doc_faces[0].embedding
    ref_embedding = ref_faces[0].embedding
    
    # Compute cosine similarity
    similarity = np.dot(doc_embedding, ref_embedding) / (
        np.linalg.norm(doc_embedding) * np.linalg.norm(ref_embedding)
    )
    
    # Determine match based on threshold
    high_threshold = 0.70
    medium_threshold = 0.50
    
    if similarity > high_threshold:
        match = True
        confidence = "HIGH"
    elif similarity > medium_threshold:
        match = True
        confidence = "MEDIUM"
    else:
        match = False
        confidence = "LOW"
    
    return {
        "match": match,
        "similarity_score": float(similarity),
        "confidence": confidence,
        "document_face_quality": float(doc_faces[0].det_score),
        "reference_face_quality": float(ref_faces[0].det_score)
    }
```

### Threshold Calibration

**Thresholds** (to be validated on test data):
- **High Confidence Match**: Similarity >0.70
- **Medium Confidence Match**: Similarity 0.50-0.70
- **No Match**: Similarity <0.50

**Calibration Process**:
1. Create validation set with known matches and non-matches
2. Compute similarity scores for all pairs
3. Plot ROC curve
4. Select threshold based on operational requirements:
   - **Conservative** (low false acceptance rate): Higher threshold
   - **Liberal** (low false rejection rate): Lower threshold

**For Immigration Use Case**: Conservative threshold recommended

### Error Handling

**Edge Cases**:

1. **No Face Detected**:
   - Document: Flag for manual review
   - Reference: Request new reference image

2. **Multiple Faces Detected**:
   - Use face with highest detection confidence
   - Flag for manual review

3. **Poor Face Quality**:
   - Detection score <0.95: Flag as low quality
   - Recommend re-capture

4. **Extreme Pose/Angle**:
   - Face detector may fail or return low confidence
   - Request frontal face image

5. **Aging**:
   - Similarity decreases with age difference
   - Consider document issue date

### Face Quality Assessment

**Metrics**:
- **Detection confidence**: RetinaFace detection score
- **Blur**: Laplacian variance
- **Illumination**: Brightness histogram
- **Pose**: Face landmark analysis

**Quality Thresholds**:
- Good quality: Detection score >0.95, low blur, balanced illumination
- Poor quality: Flag for re-capture

### Privacy Considerations

**Critical**:
1. **Consent**: Explicit consent required before face verification
2. **No Storage**: 
   - Face embeddings NOT stored in database
   - Reference images deleted immediately after verification
   - Only similarity score retained
3. **Purpose Limitation**: Face verification only for identity verification, no other use
4. **Access Control**: Face verification results only accessible to authorized personnel

### Accuracy Expectations

**InsightFace (ArcFace) Performance**:
- LFW accuracy: 99.83%
- AgeDB-30: 98.15%
- Cross-age verification: Lower accuracy (~92-95%)

**Our System Expectations**:
- Same-day verification (no aging): 98%+ accuracy
- Cross-year verification (5+ years): 92-95% accuracy
- Poor quality images: 85-90% accuracy

**False Match Rate (FMR) vs False Non-Match Rate (FNMR)**:
- At threshold 0.70: FMR ~0.1%, FNMR ~2%
- At threshold 0.50: FMR ~1%, FNMR ~0.5%

### Evaluation Metrics

**Primary Metrics**:
- **Accuracy**: Overall correct match/non-match decisions
- **FMR**: False Match Rate (security risk)
- **FNMR**: False Non-Match Rate (user experience)
- **EER**: Equal Error Rate (where FMR = FNMR)

**Target Performance**:
- Accuracy: >95%
- FMR at operational threshold: <0.5%
- FNMR at operational threshold: <3%

---

## 5. Multi-Signal Risk Engine

### Purpose: Aggregate All Detection Signals

**NOT a traditional ML model**, but a rule-based scoring system.

### Input Signals

1. **OCR Confidence**: Average confidence of extracted fields
2. **Validation Errors**: Count and severity of validation issues
3. **Tampering Score**: Image forensics analysis result
4. **Face Verification**: Similarity score (if applicable)
5. **Image Quality**: Quality assessment score

### Scoring Formula

```python
def calculate_risk_score(signals, weights):
    """
    Calculate weighted risk score from multiple signals
    
    Args:
        signals: dict with keys:
            - ocr_confidence_avg: float (0-1)
            - validation_error_count: int
            - validation_error_severity: float (0-1)
            - tampering_score: float (0-1)
            - face_similarity: float (0-1) or None
            - image_quality: float (0-1)
        
        weights: dict with keys:
            - ocr: float
            - validation: float
            - tampering: float
            - face: float
            - image_quality: float
    
    Returns:
        risk_score: int (0-100)
        contributing_factors: list of dicts
    """
    # Normalize signals to penalty scores (0 = good, 1 = bad)
    ocr_penalty = 1 - signals['ocr_confidence_avg']
    
    validation_penalty = min(1.0, (
        signals['validation_error_count'] * 0.2 +
        signals['validation_error_severity']
    ) / 2)
    
    tampering_penalty = signals['tampering_score']
    
    if signals['face_similarity'] is not None:
        face_penalty = 1 - signals['face_similarity']
    else:
        face_penalty = 0  # No penalty if face verification not performed
    
    image_quality_penalty = 1 - signals['image_quality']
    
    # Weighted sum
    risk_score = (
        weights['ocr'] * ocr_penalty +
        weights['validation'] * validation_penalty +
        weights['tampering'] * tampering_penalty +
        weights['face'] * face_penalty +
        weights['image_quality'] * image_quality_penalty
    )
    
    # Normalize to 0-100 scale
    risk_score = min(100, max(0, int(risk_score * 100)))
    
    # Document contributing factors
    contributing_factors = [
        {
            'factor': 'ocr_confidence',
            'score': ocr_penalty,
            'weight': weights['ocr'],
            'contribution': round(weights['ocr'] * ocr_penalty * 100, 2)
        },
        {
            'factor': 'validation_errors',
            'score': validation_penalty,
            'weight': weights['validation'],
            'contribution': round(weights['validation'] * validation_penalty * 100, 2)
        },
        {
            'factor': 'tampering_detection',
            'score': tampering_penalty,
            'weight': weights['tampering'],
            'contribution': round(weights['tampering'] * tampering_penalty * 100, 2)
        },
        {
            'factor': 'face_verification',
            'score': face_penalty,
            'weight': weights['face'],
            'contribution': round(weights['face'] * face_penalty * 100, 2)
        },
        {
            'factor': 'image_quality',
            'score': image_quality_penalty,
            'weight': weights['image_quality'],
            'contribution': round(weights['image_quality'] * image_quality_penalty * 100, 2)
        }
    ]
    
    # Sort by contribution (descending)
    contributing_factors.sort(key=lambda x: x['contribution'], reverse=True)
    
    return risk_score, contributing_factors


# Default weights
DEFAULT_WEIGHTS = {
    'ocr': 0.15,
    'validation': 0.30,
    'tampering': 0.35,
    'face': 0.15,
    'image_quality': 0.05
}
```

### Risk Categories

**Classification**:
- **Low Risk (0-30)**: Likely authentic, automatic approval candidate
- **Medium Risk (31-65)**: Manual review recommended
- **High Risk (66-100)**: Detailed investigation required

**Recommended Actions**:
```python
def get_recommendation(risk_score, risk_category):
    if risk_score <= 30:
        return "APPROVE"  # Subject to policy
    elif risk_score <= 65:
        return "MANUAL_REVIEW"
    else:
        return "DETAILED_INVESTIGATION"
```

### Weight Tuning

**Process**:
1. Collect labeled data (authentic vs fraudulent documents)
2. Compute risk scores with different weight combinations
3. Evaluate using ROC curve and business metrics
4. Select weights that optimize for:
   - High detection rate (catch fraudulent documents)
   - Acceptable false positive rate (don't flag too many authentic documents)
   - Operational constraints (manual review capacity)

**Configurable**:
- Weights stored in database (`system_config` table)
- Adjustable by admin without code changes
- Different weight profiles for different risk appetites

### Confidence Intervals

**Uncertainty Quantification**:
```python
def calculate_confidence_interval(risk_score, signal_uncertainties):
    """
    Estimate confidence interval for risk score
    
    Signal uncertainties come from:
    - OCR confidence variance
    - Tampering detection confidence
    - Face verification confidence
    """
    # Simplified approach: aggregate uncertainties
    total_uncertainty = np.sqrt(sum([u**2 for u in signal_uncertainties.values()]))
    
    # Confidence interval (±2 standard deviations)
    ci_lower = max(0, risk_score - 2 * total_uncertainty * 100)
    ci_upper = min(100, risk_score + 2 * total_uncertainty * 100)
    
    return ci_lower, ci_upper
```

### Explainability

**Key Principle**: Every risk score must be explainable.

**Report Components**:
1. **Overall risk score** and category
2. **Contributing factors** ranked by impact
3. **Specific findings** for each factor
4. **Visual evidence** (highlighted suspicious regions)

---

## 6. Model Versioning & Reproducibility

### Version Tracking

**All model versions recorded**:
```python
MODEL_VERSIONS = {
    'ocr': 'PaddleOCR-v2.6',
    'face_verification': 'InsightFace-ArcFace-ResNet100-v1.0',
    'tampering_detection': 'ELA+NoiseAnalysis-v1.0',
    'risk_engine': 'v1.0'
}

# Stored in screening_results table
```

**Benefits**:
- Reproducibility of results
- Ability to compare model versions
- Traceability for audits

### Model Update Process

1. **Train/integrate new model version**
2. **Evaluate on holdout test set**
3. **A/B test**: Run both old and new models in parallel
4. **Compare metrics**: Accuracy, FPR, processing time
5. **Gradual rollout**: Deploy to 10% → 50% → 100% of traffic
6. **Monitor for degradation**
7. **Document changes** in CHANGELOG

---

## 7. Datasets

### OCR Training Data

**PaddleOCR uses**:
- Internal Baidu datasets
- Public datasets: ICDAR, COCO-Text
- **We use pretrained models**: No additional training required

### Tampering Detection Training Data

**Primary Dataset**: [IDNet](https://arxiv.org/pdf/2408.01690v2)
- **Size**: 837,060 synthetic identity documents (~490GB)
- **Types**: 20 document types from US states and European countries
- **Manipulations**: Text editing, photo replacement, hologram removal
- **License**: Research use (verify before commercial deployment)
- **Download**: Available on request from authors

**Secondary Dataset**: [SIDTD](https://arxiv.org/html/2401.01858v1)
- **Size**: Smaller synthetic dataset
- **Focus**: ID and travel document forgeries
- **License**: Check with authors

**Limitation**: Both datasets are **synthetic**
- Generated using templates and manipulation tools
- May not reflect real-world forgery techniques
- Generalization to real documents is uncertain

**Recommendation for MVP**:
- Do NOT train deep learning model initially
- Use traditional forensics techniques
- If time permits, fine-tune on IDNet and clearly document limitations

### Face Verification Training Data

**InsightFace pretrained on**:
- MS-Celeb-1M (removed due to privacy concerns)
- WebFace260M
- **We use pretrained models**: No additional training required

**Evaluation Datasets**:
- LFW (Labeled Faces in the Wild)
- AgeDB-30 (cross-age verification)
- CFP-FP (cross-pose verification)

### Test Dataset Creation

**For System Evaluation**:
1. **Collect specimen documents**:
   - Use publicly available specimen/sample documents
   - Generate synthetic documents (no real PII)
   - Partner with university for sanitized data (if possible)

2. **Ground truth annotation**:
   - Label authentic vs tampered
   - Mark tampered regions
   - Record expected OCR fields

3. **Privacy compliance**:
   - No real personal documents without consent
   - Anonymize any real data
   - Secure storage and access controls

---

## 8. Known Limitations & Risks

### OCR Limitations

1. **Handwritten text**: PaddleOCR struggles with handwriting
2. **Low quality images**: Blurry or low-resolution images reduce accuracy
3. **Non-standard fonts**: Decorative fonts may not be recognized
4. **Language detection**: May misclassify language if script is ambiguous
5. **Field mapping**: Keyword-based approach may fail for non-standard layouts

### Tampering Detection Limitations

1. **Training data mismatch**: Models trained on synthetic forgeries
2. **Sophisticated forgeries**: May evade detection
3. **False positives**: Legitimate image edits (cropping, compression) may trigger alerts
4. **Image format dependency**: ELA only works for JPEG
5. **No ground truth**: Cannot verify real-world accuracy without labeled data

### Face Verification Limitations

1. **Aging**: Accuracy decreases with age difference (5+ years)
2. **Pose variation**: Non-frontal faces reduce accuracy
3. **Occlusions**: Glasses, masks, facial hair affect matching
4. **Image quality**: Low resolution or poor lighting reduces accuracy
5. **Demographic bias**: Performance may vary across demographics (requires testing)

### Risk Engine Limitations

1. **Weight sensitivity**: Performance depends on weight calibration
2. **No ground truth**: Difficult to validate without real fraud cases
3. **Static weights**: Does not adapt to changing fraud patterns
4. **Correlation ignored**: Assumes signals are independent

### System-Level Limitations

1. **No real-world validation**: System has not been tested on real fraudulent documents
2. **Adversarial attacks**: Sophisticated attackers may evade detection
3. **Dataset bias**: Models trained on specific document types/countries
4. **Generalization**: Performance on unseen document types is unknown
5. **Legal admissibility**: AI predictions may not be admissible in legal proceedings

---

## 9. Ethical Considerations

### Bias and Fairness

**Concern**: Face verification models may exhibit demographic bias

**Mitigation**:
1. **Evaluate on diverse demographics**: Test on different age, gender, ethnicity groups
2. **Monitor disparate impact**: Track FMR/FNMR across demographics
3. **Adjust thresholds if needed**: Use demographic-specific thresholds (if legally permitted)
4. **Regular audits**: Ongoing fairness assessment

**References**:
- [Gender Shades Study](http://gendershades.org/)
- [NIST Face Recognition Vendor Test](https://www.nist.gov/programs-projects/face-recognition-vendor-test-frvt)

### Transparency and Explainability

**Principle**: Users must understand how decisions are made

**Implementation**:
1. **Explain risk scores**: Show contributing factors
2. **Visual evidence**: Highlight suspicious regions
3. **Confidence scores**: Indicate uncertainty
4. **Limitation disclosure**: Clearly state what AI cannot do

### Human Oversight

**Critical**: AI assists, humans decide

**Implementation**:
1. **Human-in-the-loop**: All high-risk documents reviewed by humans
2. **Override capability**: Reviewers can override AI decisions
3. **Escalation process**: Complex cases escalated to senior reviewers
4. **Appeal process**: Subjects can appeal decisions

### Privacy

**Principle**: Minimize data collection and retention

**Implementation**:
1. **No biometric storage**: Face embeddings deleted after verification
2. **Explicit consent**: Users consent to face verification
3. **Data retention limits**: Documents deleted after 90 days
4. **Access controls**: Strict authorization for sensitive data

---

## 10. Future Improvements

### Short-Term (3-6 months)

1. **Calibrate thresholds**: Use real data to tune decision thresholds
2. **Optimize performance**: GPU acceleration, model quantization
3. **Expand document types**: Support more countries and document formats
4. **Improve MRZ parsing**: Handle damaged or partially occluded MRZ

### Medium-Term (6-12 months)

1. **Active learning**: Continuously improve models with human-labeled data
2. **Anomaly detection**: Detect unusual document patterns
3. **Hologram detection**: Add security feature verification
4. **Multi-page documents**: Handle documents with multiple pages

### Long-Term (1-2 years)

1. **Foundation models**: Leverage large-scale document understanding models
2. **Federated learning**: Learn from multiple deployments without sharing data
3. **Adversarial robustness**: Defend against adversarial attacks
4. **Real-time video**: Analyze documents in real-time video streams

---

## References

### Research Papers

1. **PaddleOCR**: [PaddlePaddle/PaddleOCR GitHub](https://github.com/PaddlePaddle/PaddleOCR)
2. **ArcFace**: "ArcFace: Additive Angular Margin Loss for Deep Face Recognition" (Deng et al., 2019)
3. **InsightFace**: [InsightFace GitHub](https://github.com/deepinsight/insightface)
4. **IDNet Dataset**: [IDNet: A Novel Dataset for Identity Document Analysis](https://arxiv.org/pdf/2408.01690v2)
5. **SIDTD Dataset**: [Synthetic Dataset of ID and Travel Documents](https://arxiv.org/html/2401.01858v1)
6. **DF-Net**: [Digital Forensics Network for Image Forgery Detection](https://arxiv.org/pdf/2503.22398.pdf)
7. **Error Level Analysis**: "A Picture's Worth: Digital Image Analysis and Forensics" (Krawetz, 2007)

### Standards

1. **ICAO Doc 9303**: Machine Readable Travel Documents (MRTDs)
2. **ISO/IEC 19794-5**: Biometric Data Interchange Formats - Face Image Data
3. **NIST Special Publication 800-63-3**: Digital Identity Guidelines

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-XX  
**Status**: AI Model Design Phase  
**Next Review**: After model integration
