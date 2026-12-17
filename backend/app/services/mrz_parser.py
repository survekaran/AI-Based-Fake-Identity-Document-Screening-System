"""
MRZ (Machine Readable Zone) parser for passports
Implements ICAO-9303 standard for TD-3 (passport) format
"""
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MRZParser:
    """Parser for passport MRZ (ICAO-9303 TD-3)"""
    
    @staticmethod
    def _check_digit(data: str) -> int:
        """
        Calculate MRZ check digit
        
        Args:
            data: String to calculate check digit for
            
        Returns:
            Check digit (0-9)
        """
        weights = [7, 3, 1]
        total = 0
        
        for i, char in enumerate(data):
            if char.isdigit():
                value = int(char)
            elif char.isupper():
                value = ord(char) - ord('A') + 10
            else:  # '<' or other
                value = 0
            
            total += value * weights[i % 3]
        
        return total % 10
    
    @staticmethod
    def _parse_date(date_str: str) -> Optional[str]:
        """
        Parse MRZ date format (YYMMDD) to ISO format
        
        Args:
            date_str: Date in YYMMDD format
            
        Returns:
            Date in YYYY-MM-DD format or None if invalid
        """
        try:
            yy = int(date_str[0:2])
            mm = int(date_str[2:4])
            dd = int(date_str[4:6])
            
            # Determine century (assume 20xx for < 50, 19xx for >= 50)
            year = 2000 + yy if yy < 50 else 1900 + yy
            
            # Validate date
            datetime(year, mm, dd)
            
            return f"{year:04d}-{mm:02d}-{dd:02d}"
        except (ValueError, IndexError):
            return None
    
    @staticmethod
    def parse(line1: str, line2: str) -> Dict[str, Any]:
        """
        Parse passport MRZ (TD-3 format)
        
        Line 1: P<ISOCODENAME<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
        Line 2: PASSPORT_NO<NATIONALITY<DOB<SEX<EXPIRY<PERSONAL_NO<<CHECK
        
        Args:
            line1: First MRZ line (44 characters)
            line2: Second MRZ line (44 characters)
            
        Returns:
            Dict with parsed data and validation results
        """
        # Validate length
        if len(line1) != 44 or len(line2) != 44:
            return {
                "valid": False,
                "error": f"Invalid MRZ length: line1={len(line1)}, line2={len(line2)} (expected 44 each)",
                "data": {}
            }
        
        # Ensure uppercase and replace potential OCR errors
        line1 = line1.upper().replace(" ", "<").replace("O", "0")
        line2 = line2.upper().replace(" ", "<").replace("O", "0")
        
        # Parse line 1
        document_type = line1[0]
        issuing_country = line1[2:5]
        name_section = line1[5:44]
        
        # Parse name (format: SURNAME<<GIVEN_NAMES)
        name_parts = name_section.replace('<', ' ').strip().split('  ')
        surname = name_parts[0] if name_parts else ""
        given_names = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ""
        
        # Parse line 2
        passport_number = line2[0:9].replace('<', '')
        check_digit_1 = int(line2[9]) if line2[9].isdigit() else 0
        
        nationality = line2[10:13]
        
        dob_raw = line2[13:19]
        check_digit_2 = int(line2[19]) if line2[19].isdigit() else 0
        
        sex = line2[20]
        
        expiry_raw = line2[21:27]
        check_digit_3 = int(line2[27]) if line2[27].isdigit() else 0
        
        personal_number = line2[28:42].replace('<', '')
        check_digit_4 = int(line2[42]) if line2[42].isdigit() else 0
        
        final_check_digit = int(line2[43]) if line2[43].isdigit() else 0
        
        # Verify check digits
        checks = {
            "passport_number": {
                "calculated": MRZParser._check_digit(line2[0:9]),
                "expected": check_digit_1,
                "valid": MRZParser._check_digit(line2[0:9]) == check_digit_1
            },
            "date_of_birth": {
                "calculated": MRZParser._check_digit(dob_raw),
                "expected": check_digit_2,
                "valid": MRZParser._check_digit(dob_raw) == check_digit_2
            },
            "expiry_date": {
                "calculated": MRZParser._check_digit(expiry_raw),
                "expected": check_digit_3,
                "valid": MRZParser._check_digit(expiry_raw) == check_digit_3
            },
            "personal_number": {
                "calculated": MRZParser._check_digit(line2[28:42]),
                "expected": check_digit_4,
                "valid": MRZParser._check_digit(line2[28:42]) == check_digit_4
            }
        }
        
        # Overall check digit (line2[0:10] + line2[13:20] + line2[21:43])
        composite = line2[0:10] + line2[13:20] + line2[21:43]
        checks["composite"] = {
            "calculated": MRZParser._check_digit(composite),
            "expected": final_check_digit,
            "valid": MRZParser._check_digit(composite) == final_check_digit
        }
        
        all_checks_valid = all(c["valid"] for c in checks.values())
        
        # Parse dates
        date_of_birth = MRZParser._parse_date(dob_raw)
        expiry_date = MRZParser._parse_date(expiry_raw)
        
        # Build result
        data = {
            "document_type": "PASSPORT" if document_type == "P" else document_type,
            "issuing_country": issuing_country,
            "passport_number": passport_number,
            "surname": surname,
            "given_names": given_names,
            "nationality": nationality,
            "date_of_birth": date_of_birth,
            "sex": sex if sex in ["M", "F", "X"] else "UNKNOWN",
            "expiry_date": expiry_date,
            "personal_number": personal_number if personal_number else None,
            "mrz_line1": line1,
            "mrz_line2": line2
        }
        
        return {
            "valid": all_checks_valid,
            "checksum_validation": checks,
            "data": data,
            "error": None if all_checks_valid else "One or more MRZ checksums are invalid"
        }
