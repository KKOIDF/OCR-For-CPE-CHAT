"""
JSON Schema for SDS Data Structure
"""
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class Section1Identification(BaseModel):
    """SECTION 1: Identification"""
    product_form: Optional[str] = Field(None, description="Product form")
    substance_name: Optional[str] = Field(None, description="Substance name")
    substance_name_th: Optional[str] = Field(None, description="Substance name in Thai")
    cas_number: Optional[str] = Field(None, description="CAS number")
    product_code: Optional[str] = Field(None, description="Product code")
    formula: Optional[str] = Field(None, description="Chemical formula")
    synonyms: Optional[List[str]] = Field(None, description="Synonyms")
    recommended_use: Optional[str] = Field(None, description="Recommended use")
    supplier_name: Optional[str] = Field(None, description="Supplier name")
    emergency_number: Optional[str] = Field(None, description="Emergency telephone")


class GHSHazard(BaseModel):
    """GHS Hazard Classification"""
    hazard_category: Optional[str] = Field(None, description="Hazard category (e.g., Category 2)")
    hazard_code: Optional[str] = Field(None, description="H-statement code (e.g., H225)")
    hazard_description: Optional[str] = Field(None, description="English hazard description")
    hazard_description_th: Optional[str] = Field(None, description="Thai hazard description")


class Section2HazardIdentification(BaseModel):
    """SECTION 2: Hazard(s) identification"""
    ghs_classification: Optional[List[str]] = Field(None, description="GHS classification")
    hazards: Optional[List[GHSHazard]] = Field(None, description="List of GHS hazards")
    signal_word: Optional[str] = Field(None, description="Signal word (Danger/Warning)")
    signal_word_th: Optional[str] = Field(None, description="Signal word in Thai")
    hazard_statements: Optional[List[str]] = Field(None, description="H-statements")
    precautionary_statements: Optional[List[str]] = Field(None, description="P-statements")


class SDSData(BaseModel):
    """Complete SDS Data Structure"""
    file_name: Optional[str] = Field(None, description="Source file name")
    extraction_date: Optional[str] = Field(None, description="Extraction date")
    
    # Section 1
    section_1: Optional[Section1Identification] = None
    
    # Section 2
    section_2: Optional[Section2HazardIdentification] = None
    
    # Additional fields
    extraction_status: str = Field(default="pending", description="Status of extraction")
    confidence_score: Optional[float] = Field(None, description="Confidence score 0-1")
    raw_text: Optional[str] = Field(None, description="Raw SDS text")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "section_1": {
                    "substance_name": "Isopropyl Alcohol",
                    "cas_number": "67-63-0"
                }
            }
        }


# Template for DOCX mapping
TEMPLATE_MAPPING = {
    "ชื่อสาร": "section_1.substance_name_th",
    "เลขหมายประจำ CAS": "section_1.cas_number",
    "สูตรเคมี": "section_1.formula",
    "สัญญาณ": "section_2.signal_word_th",
}
