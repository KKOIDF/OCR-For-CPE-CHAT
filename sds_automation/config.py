"""
Configuration settings for SDS Automation System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# LLM Provider Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, gemini, claude
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-turbo")

# Google Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")

# Anthropic Claude Configuration
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-sonnet-20240229")

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Ensure directories exist
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# LLM Settings
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 4000
LLM_TIMEOUT = 30

# SDS Sections to Extract
SDS_SECTIONS = [
    "section_1_identification",
    "section_2_hazard_identification",
    "section_3_composition",
    "section_4_first_aid",
    "section_5_firefighting",
    "section_8_exposure_controls",
]

# Form Mapping Configuration (Thai field labels)
FORM_FIELD_MAPPING = {
    # Section 1: Identification
    "ชื่อสาร": "substance_name_th",
    "Substance Name": "substance_name",
    "เลขหมายประจำ CAS": "cas_number",
    "CAS No": "cas_number",
    "CAS Number": "cas_number",
    "สูตรเคมี": "formula",
    "Formula": "formula",
    
    # Section 2: Hazard
    "สัญญาณ": "signal_word_th",
    "Signal Word": "signal_word",
    "คำเตือน": "hazards_translated",
    "Hazard Statements": "hazard_statements",
    "Precautionary": "precautionary_statements",
}

# Auto-Fill Strategy
AUTO_FILL_STRATEGY = "smart"  # smart, exact, fuzzy
FILL_CONFIDENCE_THRESHOLD = 0.6
