"""
SDS Parser - Extract data using Regex and structural analysis
"""
import re
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class SDSParser:
    """Parse SDS text using regex patterns"""
    
    # Regex patterns for common SDS fields
    PATTERNS = {
        "product_form": r"Product form\s*:\s*(.+?)(?=\n|$)",
        "substance_name": r"Substance name\s*:\s*(.+?)(?=\n|$)",
        "cas_number": r"CAS-No\.?\s*:\s*([0-9\-]+)",
        "product_code": r"Product code\s*:\s*(.+?)(?=\n|$)",
        "formula": r"Formula\s*:\s*(.+?)(?=\n|$)",
        "recommended_use": r"Recommended use\s*:\s*(.+?)(?=\n|$)",
        "supplier_name": r"(?:Company|Supplier|Manufacturer)\s*:\s*(.+?)(?=\n|$)",
        "emergency_number": r"Emergency\s*(?:telephone|number)\s*:\s*(.+?)(?=\n|$)",
        "signal_word": r"Signal word\s*(?:\(GHS[^)]*\))?\s*:\s*(.+?)(?=\n|$)",
        "h_statements": r"(H\d{3}\s*-\s*[^,\n]+)",
        "p_statements": r"(P\d{3}(?:\+P\d{3})*\s*-\s*[^,\n]+)",
    }
    
    def __init__(self):
        """Initialize parser"""
        self.compiled_patterns = {
            key: re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            for key, pattern in self.PATTERNS.items()
        }
    
    def parse_section_1(self, text: str) -> Dict[str, Optional[str]]:
        """Extract Section 1: Identification"""
        section_1 = {}
        
        section_1["product_form"] = self._extract_field(text, "product_form")
        section_1["substance_name"] = self._extract_field(text, "substance_name")
        section_1["cas_number"] = self._extract_field(text, "cas_number")
        section_1["product_code"] = self._extract_field(text, "product_code")
        section_1["formula"] = self._extract_field(text, "formula")
        section_1["recommended_use"] = self._extract_field(text, "recommended_use")
        section_1["supplier_name"] = self._extract_field(text, "supplier_name")
        section_1["emergency_number"] = self._extract_field(text, "emergency_number")
        
        # Extract synonyms (special handling)
        synonyms = self._extract_synonyms(text)
        if synonyms:
            section_1["synonyms"] = synonyms
        
        return section_1
    
    def parse_section_2(self, text: str) -> Dict[str, any]:
        """Extract Section 2: Hazard Identification"""
        section_2 = {}
        
        section_2["signal_word"] = self._extract_field(text, "signal_word")
        
        # Extract H-statements
        h_statements = self._extract_all_matches(text, "h_statements")
        if h_statements:
            section_2["hazard_statements"] = h_statements
        
        # Extract P-statements
        p_statements = self._extract_all_matches(text, "p_statements")
        if p_statements:
            section_2["precautionary_statements"] = p_statements
        
        # Extract GHS classification lines
        ghs_classification = self._extract_ghs_classification(text)
        if ghs_classification:
            section_2["ghs_classification"] = ghs_classification
        
        return section_2
    
    def _extract_field(self, text: str, field_name: str) -> Optional[str]:
        """Extract a single field using regex"""
        try:
            match = self.compiled_patterns[field_name].search(text)
            if match:
                value = match.group(1).strip()
                # Clean up common artifacts
                value = re.sub(r'\s+', ' ', value)
                return value if value else None
        except (KeyError, AttributeError) as e:
            logger.warning(f"Error extracting field {field_name}: {e}")
        
        return None
    
    def _extract_all_matches(self, text: str, field_name: str) -> List[str]:
        """Extract all matches for a field (returns list)"""
        try:
            matches = self.compiled_patterns[field_name].findall(text)
            return [m.strip() for m in matches if m.strip()]
        except KeyError:
            return []
    
    def _extract_synonyms(self, text: str) -> Optional[List[str]]:
        """Extract synonyms (often comma-separated)"""
        pattern = r"Synonyms?\s*:\s*(.+?)(?=\n\n|\n[A-Z]|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        
        if match:
            synonyms_text = match.group(1)
            # Split by / or comma
            synonyms = re.split(r'[/,]|(?:and|or)', synonyms_text)
            return [s.strip() for s in synonyms if s.strip()]
        
        return None
    
    def _extract_ghs_classification(self, text: str) -> List[str]:
        """Extract GHS classification lines"""
        pattern = r"(?:Flam\.|Acute|Skin|Eye|STOT|Carc\.)[^\n]*"
        matches = re.findall(pattern, text, re.MULTILINE)
        return [m.strip() for m in matches if m.strip()]
    
    def extract_sections(self, text: str) -> Dict[str, Dict]:
        """Extract all major SDS sections"""
        result = {
            "section_1": self.parse_section_1(text),
            "section_2": self.parse_section_2(text),
        }
        
        logger.info(f"Extracted {len(result)} sections from SDS")
        return result
    
    def get_section_text(self, text: str, section_num: int) -> Optional[str]:
        """Extract text for a specific section"""
        pattern = rf"(?:^|\n)SECTION {section_num}[:\-]?(.+?)(?=^SECTION \d+|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
        
        if match:
            return match.group(1).strip()
        
        return None


def parse_sds_file(file_path: str) -> Dict[str, any]:
    """Parse SDS file and extract structured data"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        parser = SDSParser()
        extracted_data = parser.extract_sections(text)
        
        return {
            "status": "success",
            "file_name": file_path,
            "data": extracted_data,
            "raw_text": text,
        }
    
    except Exception as e:
        logger.error(f"Error parsing SDS file {file_path}: {e}")
        return {
            "status": "error",
            "file_name": file_path,
            "error": str(e),
        }
