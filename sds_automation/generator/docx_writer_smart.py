"""
Smart DOCX Auto-Fill Module - Intelligent form field detection and filling
"""
import logging
import os
from typing import Dict, Any, Optional, List, Tuple
from difflib import SequenceMatcher
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


class SmartDOCXWriter:
    """Intelligent DOCX writer with fuzzy field matching"""
    
    def __init__(self, template_path: str):
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        self.template_path = template_path
        self.document = None
        self.field_mapping = {}
    
    def load_template(self) -> bool:
        """Load template document"""
        try:
            self.document = Document(self.template_path)
            logger.info(f"Template loaded: {len(self.document.paragraphs)} paragraphs, {len(self.document.tables)} tables")
            return True
        except Exception as e:
            logger.error(f"Error loading template: {e}")
            return False
    
    def detect_form_fields(self) -> Dict[str, str]:
        """Auto-detect form fields by scanning the document"""
        
        fields = {}
        field_candidates = []
        
        # Scan paragraphs for form labels
        for i, para in enumerate(self.document.paragraphs):
            text = para.text.strip()
            
            # Skip empty paragraphs
            if not text or len(text) < 2:
                continue
            
            # Likely field labels are short lines ending with : or ：
            if text.endswith((':','：')) and len(text) < 100:
                field_candidates.append((i, text))
            
            # Thai labels often start with specific characters
            if any(thai_word in text for thai_word in ['ชื่อ', 'CAS', 'สูตร', 'สัญญาณ', 'อันตราย', 'เลข']):
                field_candidates.append((i, text))
        
        # Scan tables for form fields
        for t_idx, table in enumerate(self.document.tables):
            for r_idx, row in enumerate(table.rows):
                for c_idx, cell in enumerate(row.cells):
                    text = cell.text.strip()
                    if text and len(text) < 100:
                        if text.endswith((':','：')) or any(thai_word in text for thai_word in ['ชื่อ', 'CAS', 'สูตร']):
                            field_candidates.append((f"table_{t_idx}_{r_idx}_{c_idx}", text))
        
        logger.info(f"Detected {len(field_candidates)} potential form fields")
        
        return {
            'fields': field_candidates,
            'count': len(field_candidates)
        }
    
    def fill_sds_data_smart(self, extracted_data: Dict[str, Any]) -> bool:
        """Intelligently fill form with extracted data"""
        
        if not self.document:
            if not self.load_template():
                return False
        
        try:
            # Get all text to fill
            fill_values = self._flatten_extracted_data(extracted_data)
            
            logger.info(f"Preparing to fill {len(fill_values)} data points")
            
            # Fill paragraphs
            for para in self.document.paragraphs:
                para_text = para.text.strip()
                
                # Match and fill
                for value_key, value_text in fill_values.items():
                    if self._should_fill_paragraph(para_text, value_key):
                        self._fill_paragraph(para, value_text, para_text)
                        break
            
            # Fill tables
            for table in self.document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        cell_text = cell.text.strip()
                        
                        for value_key, value_text in fill_values.items():
                            if self._should_fill_cell(cell_text, value_key):
                                self._fill_cell(cell, value_text, cell_text)
                                break
            
            logger.info("✓ Form filled successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error filling form: {e}")
            return False
    
    def _flatten_extracted_data(self, data: Dict[str, Any]) -> Dict[str, str]:
        """Flatten nested extracted data into key-value pairs"""
        
        flat_data = {}
        
        # Section 1
        if data.get("section_1"):
            s1 = data["section_1"]
            flat_data.update({
                "substance_name": s1.get("substance_name", ""),
                "substance_name_th": s1.get("substance_name_th", ""),
                "cas_number": s1.get("cas_number", ""),
                "formula": s1.get("formula", ""),
                "cas_no": s1.get("cas_number", ""),  # Alternative name
            })
        
        # Section 2
        if data.get("section_2"):
            s2 = data["section_2"]
            hazards = []
            
            if s2.get("hazard_statements"):
                hazards.extend(s2["hazard_statements"])
            
            if s2.get("hazards_translated"):
                hazards.extend(s2["hazards_translated"])
            
            flat_data.update({
                "signal_word": s2.get("signal_word", ""),
                "signal_word_th": s2.get("signal_word_th", ""),
                "hazards": "; ".join(hazards) if hazards else "",
                "precautions": "; ".join(s2.get("precautionary_statements", [])) if s2.get("precautionary_statements") else "",
            })
        
        return flat_data
    
    def _should_fill_paragraph(self, para_text: str, value_key: str) -> bool:
        """Determine if paragraph should be filled with this value"""
        
        # Exact match
        if value_key.lower() in para_text.lower():
            return True
        
        # Fuzzy match (60% similarity)
        similarity = SequenceMatcher(None, para_text.lower(), value_key.lower()).ratio()
        if similarity > 0.6:
            return True
        
        # Thai matching
        thai_map = {
            "substance_name": "ชื่อสาร",
            "cas_number": "CAS",
            "formula": "สูตร",
            "signal_word": "สัญญาณ",
            "hazards": "อันตราย",
        }
        
        if value_key in thai_map and thai_map[value_key] in para_text:
            return True
        
        return False
    
    def _should_fill_cell(self, cell_text: str, value_key: str) -> bool:
        """Determine if cell should be filled with this value"""
        return self._should_fill_paragraph(cell_text, value_key)
    
    def _fill_paragraph(self, para, value: str, label_text: str):
        """Fill a paragraph with value"""
        try:
            # If paragraph ends with colon, append value
            if label_text.endswith((':','：')):
                if para.text.endswith((':','：')):
                    # Add to existing text
                    if para.runs:
                        para.runs[-1].text += f" {value}"
                    else:
                        para.text += f" {value}"
                else:
                    # Create new paragraph for value
                    para.text += f" {value}"
            else:
                para.text = f"{para.text} {value}".strip()
            
            logger.debug(f"Filled paragraph: {label_text[:30]}... → {value[:30]}...")
        
        except Exception as e:
            logger.warning(f"Error filling paragraph: {e}")
    
    def _fill_cell(self, cell, value: str, label_text: str):
        """Fill a table cell with value"""
        try:
            if label_text.endswith((':','：')):
                cell.text = f"{cell.text} {value}".strip()
            else:
                cell.text = f"{cell.text} {value}".strip()
            
            logger.debug(f"Filled cell: {label_text[:30]}... → {value[:30]}...")
        
        except Exception as e:
            logger.warning(f"Error filling cell: {e}")
    
    def save(self, output_path: str) -> bool:
        """Save filled document"""
        try:
            if not self.document:
                logger.error("No document loaded")
                return False
            
            # Ensure output directory exists
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            
            self.document.save(output_path)
            logger.info(f"✓ Document saved: {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving document: {e}")
            return False
    
    def get_document_info(self) -> Dict[str, Any]:
        """Get information about the current document"""
        
        if not self.document:
            return {"status": "not_loaded"}
        
        return {
            "paragraphs": len(self.document.paragraphs),
            "tables": len(self.document.tables),
            "sections": len(self.document.sections),
            "styles": len(self.document.styles),
        }


def create_filled_document(
    template_path: str,
    extracted_data: Dict[str, Any],
    output_path: str,
    detect_fields: bool = True
) -> bool:
    """
    Convenience function to fill and save document
    
    Args:
        template_path: Path to DOCX template
        extracted_data: Extracted SDS data
        output_path: Output file path
        detect_fields: Auto-detect form fields
    
    Returns:
        True if successful
    """
    
    try:
        writer = SmartDOCXWriter(template_path)
        
        if not writer.load_template():
            return False
        
        if detect_fields:
            fields = writer.detect_form_fields()
            logger.info(f"Auto-detected form fields: {fields['count']}")
        
        if not writer.fill_sds_data_smart(extracted_data):
            return False
        
        return writer.save(output_path)
    
    except Exception as e:
        logger.error(f"Error creating filled document: {e}")
        return False
