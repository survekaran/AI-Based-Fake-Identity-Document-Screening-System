"""
OCR service using PaddleOCR
"""
from typing import Dict, Any, Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)


class OCRService:
    """Service for OCR text extraction"""
    
    def __init__(self):
        """Initialize OCR service"""
        self._ocr = None
    
    def _get_ocr(self):
        """Lazy load PaddleOCR"""
        if self._ocr is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr = PaddleOCR(
                    use_angle_cls=True,
                    lang='en',
                    use_gpu=False,
                    show_log=False
                )
            except ImportError:
                logger.error("PaddleOCR not installed. OCR functionality will not work.")
                raise ImportError("PaddleOCR is not installed. Install with: pip install paddleocr")
        return self._ocr
    
    def extract_text(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text from image using OCR
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dict with extracted text and confidence scores
        """
        try:
            ocr = self._get_ocr()
            result = ocr.ocr(image_path, cls=True)
            
            if not result or not result[0]:
                return {
                    "status": "FAILED",
                    "error": "No text detected in image",
                    "lines": [],
                    "confidence": 0.0
                }
            
            # Parse results
            lines = []
            total_confidence = 0.0
            count = 0
            
            for line in result[0]:
                bbox, (text, confidence) = line
                lines.append({
                    "bbox": bbox,
                    "text": text,
                    "confidence": float(confidence)
                })
                total_confidence += confidence
                count += 1
            
            avg_confidence = total_confidence / count if count > 0 else 0.0
            
            # Determine status
            if avg_confidence > 0.8:
                status = "COMPLETE"
            elif avg_confidence > 0.6:
                status = "PARTIAL"
            else:
                status = "FAILED"
            
            return {
                "status": status,
                "lines": lines,
                "confidence": float(avg_confidence),
                "line_count": count
            }
            
        except ImportError as e:
            return {
                "status": "FAILED",
                "error": str(e),
                "lines": [],
                "confidence": 0.0
            }
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return {
                "status": "FAILED",
                "error": f"OCR processing error: {str(e)}",
                "lines": [],
                "confidence": 0.0
            }
    
    def find_mrz_lines(self, ocr_result: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
        """
        Find MRZ lines in OCR result
        
        MRZ for passports (TD-3) consists of two lines of 44 characters each
        
        Args:
            ocr_result: Result from extract_text
            
        Returns:
            Tuple of (line1, line2) or (None, None) if not found
        """
        if not ocr_result.get("lines"):
            return None, None
        
        # Sort lines by vertical position (y-coordinate of bbox)
        lines = ocr_result["lines"]
        sorted_lines = sorted(lines, key=lambda x: x["bbox"][0][1])
        
        # Look for lines that could be MRZ (mostly uppercase, digits, and < characters)
        potential_mrz_lines = []
        
        for line in sorted_lines:
            text = line["text"].upper().replace(" ", "").replace("O", "0")
            
            # MRZ characteristics:
            # - Mostly uppercase letters, digits, and < symbols
            # - Should be 44 characters (may be slightly less due to OCR errors)
            # - Should be near bottom of image
            
            if len(text) >= 40 and len(text) <= 48:
                # Count valid MRZ characters
                valid_chars = sum(1 for c in text if c.isupper() or c.isdigit() or c == '<')
                if valid_chars / len(text) > 0.9:
                    potential_mrz_lines.append({
                        "text": text,
                        "y_pos": line["bbox"][0][1],
                        "confidence": line["confidence"]
                    })
        
        # Take the last two high-confidence lines
        if len(potential_mrz_lines) >= 2:
            # Sort by y position and take last two
            potential_mrz_lines.sort(key=lambda x: x["y_pos"])
            mrz_lines = potential_mrz_lines[-2:]
            
            line1 = mrz_lines[0]["text"][:44].ljust(44, '<')
            line2 = mrz_lines[1]["text"][:44].ljust(44, '<')
            
            return line1, line2
        
        return None, None
