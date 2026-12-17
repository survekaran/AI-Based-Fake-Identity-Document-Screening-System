"""
Image quality assessment service
"""
import cv2
import numpy as np
from typing import Dict, Any, Tuple
from pathlib import Path


class ImageQualityService:
    """Service for assessing image quality"""
    
    # Thresholds
    MIN_WIDTH = 1200
    MIN_HEIGHT = 1600
    MIN_BLUR_SCORE = 40.0  # Laplacian variance
    MIN_BRIGHTNESS = 80
    MAX_BRIGHTNESS = 180
    MAX_OVEREXPOSED_PERCENT = 10.0
    
    @staticmethod
    def assess_quality(image_path: str) -> Dict[str, Any]:
        """
        Assess image quality
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dict with quality assessment results
        """
        image = cv2.imread(image_path)
        if image is None:
            return {
                "status": "UNACCEPTABLE",
                "issues": [{
                    "type": "CANNOT_READ_IMAGE",
                    "severity": "HIGH",
                    "message": "Image file cannot be read",
                    "impact": "Cannot process document"
                }],
                "metrics": {}
            }
        
        height, width = image.shape[:2]
        issues = []
        metrics = {
            "resolution": {"width": width, "height": height},
            "blur_score": 0.0,
            "mean_brightness": 0.0,
            "overexposed_percentage": 0.0
        }
        
        # Check resolution
        if width < ImageQualityService.MIN_WIDTH or height < ImageQualityService.MIN_HEIGHT:
            issues.append({
                "type": "LOW_RESOLUTION",
                "severity": "HIGH",
                "message": f"Resolution {width}x{height} is below minimum {ImageQualityService.MIN_WIDTH}x{ImageQualityService.MIN_HEIGHT}",
                "measured_value": f"{width}x{height}",
                "threshold": f"{ImageQualityService.MIN_WIDTH}x{ImageQualityService.MIN_HEIGHT}",
                "impact": "May affect OCR accuracy and security feature inspection"
            })
        
        # Check blur (Laplacian variance)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        blur_score = laplacian.var()
        metrics["blur_score"] = float(blur_score)
        
        if blur_score < ImageQualityService.MIN_BLUR_SCORE:
            issues.append({
                "type": "BLUR",
                "severity": "MEDIUM",
                "message": f"Image appears blurry (score: {blur_score:.1f})",
                "measured_value": blur_score,
                "threshold": ImageQualityService.MIN_BLUR_SCORE,
                "impact": "May reduce OCR accuracy"
            })
        
        # Check brightness
        mean_brightness = np.mean(gray)
        metrics["mean_brightness"] = float(mean_brightness)
        
        if mean_brightness < ImageQualityService.MIN_BRIGHTNESS:
            issues.append({
                "type": "POOR_LIGHTING",
                "severity": "MEDIUM",
                "message": f"Image is too dark (brightness: {mean_brightness:.1f})",
                "measured_value": mean_brightness,
                "threshold": ImageQualityService.MIN_BRIGHTNESS,
                "impact": "May affect text readability"
            })
        elif mean_brightness > ImageQualityService.MAX_BRIGHTNESS:
            issues.append({
                "type": "POOR_LIGHTING",
                "severity": "MEDIUM",
                "message": f"Image is too bright (brightness: {mean_brightness:.1f})",
                "measured_value": mean_brightness,
                "threshold": ImageQualityService.MAX_BRIGHTNESS,
                "impact": "May affect text readability"
            })
        
        # Check for overexposure (glare)
        overexposed = np.sum(gray > 240) / gray.size * 100
        metrics["overexposed_percentage"] = float(overexposed)
        
        if overexposed > ImageQualityService.MAX_OVEREXPOSED_PERCENT:
            issues.append({
                "type": "GLARE",
                "severity": "MEDIUM",
                "message": f"Image has significant glare ({overexposed:.1f}% overexposed)",
                "measured_value": overexposed,
                "threshold": ImageQualityService.MAX_OVEREXPOSED_PERCENT,
                "impact": "May obscure text and security features"
            })
        
        # Determine overall status
        high_severity_issues = [i for i in issues if i["severity"] == "HIGH"]
        medium_severity_issues = [i for i in issues if i["severity"] == "MEDIUM"]
        
        if high_severity_issues:
            status = "UNACCEPTABLE"
        elif len(medium_severity_issues) >= 2:
            status = "POOR"
        elif medium_severity_issues:
            status = "POOR"
        else:
            status = "ACCEPTABLE"
        
        return {
            "status": status,
            "issues": issues,
            "metrics": metrics
        }
