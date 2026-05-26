"""
DOCX Auto-Fill Module - Fill template with extracted SDS data
"""
import logging
from typing import Dict, Any, Optional
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

logger = logging.getLogger(__name__)


class DOCXWriter:
    """Write extracted SDS data into DOCX template"""
    
    def __init__(self, template_path: str):
        """Initialize DOCX writer with template"""
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        self.template_path = template_path
        self.document = None
    
    def load_template(self):
        """Load template document"""
        try:
            self.document = Document(self.template_path)
            logger.info("Template loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Error loading template: {e}")
            return False
    
    def fill_sds_data(self, extracted_data: Dict[str, Any]) -> bool:
        """Fill template with extracted SDS data"""
        
        if not self.document:
            if not self.load_template():
                return False
        
        try:
            # Fill Section 1 data
            if extracted_data.get("section_1"):
                self._fill_section_1(extracted_data["section_1"])
            
            # Fill Section 2 data
            if extracted_data.get("section_2"):
                self._fill_section_2(extracted_data["section_2"])
            
            logger.info("SDS data filled into template successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error filling template: {e}")
            return False
    
    def _fill_section_1(self, section_1_data: Dict[str, Any]):
        """Fill Section 1: Identification"""
        
        # Create mapping of Thai field names to data
        mapping = {
            "ชื่อสาร": "substance_name_th",
            "Substance Name": "substance_name",
            "CAS": "cas_number",
            "เลขหมายประจำ": "cas_number",
            "สูตรเคมี": "formula",
            "Formula": "formula",
            "การใช้งาน": "recommended_use",
        }
        
        for paragraph in self.document.paragraphs:
            for key_pattern, data_field in mapping.items():
                if key_pattern in paragraph.text:
                    value = section_1_data.get(data_field)
                    if value:
                        self._update_paragraph(paragraph, key_pattern, value)
    
    def _fill_section_2(self, section_2_data: Dict[str, Any]):
        """Fill Section 2: Hazard Identification"""
        
        mapping = {
            "สัญญาณ": "signal_word_th",
            "Signal Word": "signal_word",
            "อันตราย": "hazards_translated",
            "Hazards": "hazard_statements",
        }
        
        for paragraph in self.document.paragraphs:
            for key_pattern, data_field in mapping.items():
                if key_pattern in paragraph.text:
                    value = section_2_data.get(data_field)
                    if value:
                        if isinstance(value, list):
                            value = "; ".join(value)
                        self._update_paragraph(paragraph, key_pattern, str(value))
    
    def _update_paragraph(self, paragraph, key_pattern: str, value: str):
        """Update paragraph text with value"""
        try:
            # Find and replace in paragraph text
            for run in paragraph.runs:
                if key_pattern in run.text:
                    # Replace while preserving formatting
                    run.text = run.text.replace(key_pattern, f"{key_pattern}: {value}")
                    return
            
            # If not found in runs, try updating the whole paragraph
            if key_pattern in paragraph.text:
                paragraph.text = paragraph.text.replace(key_pattern, f"{key_pattern}: {value}")
        
        except Exception as e:
            logger.warning(f"Error updating paragraph with {key_pattern}: {e}")
    
    def save(self, output_path: str) -> bool:
        """Save filled document"""
        try:
            if not self.document:
                logger.error("No document loaded")
                return False
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            
            self.document.save(output_path)
            logger.info(f"Document saved to {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving document: {e}")
            return False
    
    def add_custom_section(self, title: str, content: str, style: str = "Heading 2"):
        """Add custom section to document"""
        try:
            # Add heading
            self.document.add_heading(title, level=2)
            
            # Add content
            if isinstance(content, list):
                for item in content:
                    self.document.add_paragraph(str(item), style="List Bullet")
            else:
                self.document.add_paragraph(str(content))
        
        except Exception as e:
            logger.error(f"Error adding custom section: {e}")
    
    def get_document_structure(self) -> Dict[str, Any]:
        """Get structure of current document"""
        if not self.document:
            if not self.load_template():
                return {}
        
        structure = {
            "paragraphs": len(self.document.paragraphs),
            "tables": len(self.document.tables),
            "sections": []
        }
        
        # Extract paragraph texts
        for para in self.document.paragraphs[:20]:  # First 20 paragraphs
            if para.text.strip():
                structure["sections"].append(para.text[:100])
        
        return structure


def create_filled_document(
    template_path: str,
    extracted_data: Dict[str, Any],
    output_path: str
) -> bool:
    """Convenience function to fill and save document in one call"""
    
    try:
        writer = DOCXWriter(template_path)
        
        if not writer.load_template():
            return False
        
        if not writer.fill_sds_data(extracted_data):
            return False
        
        return writer.save(output_path)
    
    except Exception as e:
        logger.error(f"Error creating filled document: {e}")
        return False
