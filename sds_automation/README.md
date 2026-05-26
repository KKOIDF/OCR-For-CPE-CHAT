# SDS Automation System

Python-based system to automate SDS (Safety Data Sheet) processing:
- **Extract** data from English SDS (using Regex + LLM)
- **Translate** to Thai (using OpenAI)
- **Fill** DOCX template automatically
- **Batch process** multiple SDS files

## Architecture

```
English SDS Text
    ↓
Regex Parser (basic field extraction)
    ↓
LLM Parser (advanced extraction + Thai translation)
    ↓
Structured JSON
    ↓
DOCX Auto-Fill (using template)
    ↓
Thai SDS DOCX
```

## Installation

### 1. Install Dependencies

```bash
cd sds_automation
pip install -r requirements.txt
```

### 2. Setup Environment Variables

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
OPENAI_MODEL=gpt-4-turbo
LOG_LEVEL=INFO
```

### 3. Prepare Template

Place your DOCX template in the project root:

```
SDS Form Blank .docx  ← Copy here
```

## Usage

### Option 1: Process Single File

```python
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(
    use_llm=True,
    template_path="SDS Form Blank .docx"
)

result = pipeline.process_sds_file(
    "input/IPA_LabChem.txt",
    generate_docx=True
)

print(result)
```

### Option 2: Batch Processing

```python
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(use_llm=True)

results = pipeline.process_batch(
    input_folder="input/",
    generate_docx=True
)
```

### Option 3: Command Line

```bash
python main.py
```

## Project Structure

```
sds_automation/
├── input/                    # Input SDS files (.txt)
├── output/                   # Generated files (JSON + DOCX)
├── templates/                # Template files
│
├── config.py                 # Configuration
├── schemas.py                # Pydantic data models
│
├── parser/
│   ├── regex_parser.py       # Regex-based extraction
│   ├── llm_parser.py         # LLM-based extraction + translation
│   └── __init__.py
│
├── translator/               # Translation utilities (extensible)
├── mapper/                   # Field mapping utilities (extensible)
│
├── generator/
│   ├── docx_writer.py        # DOCX auto-fill
│   └── __init__.py
│
├── main.py                   # Main pipeline orchestrator
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
└── README.md                # This file
```

## Output

### JSON Output

```json
{
  "section_1": {
    "substance_name": "Isopropyl Alcohol",
    "substance_name_th": "อิโซโพรพิลอัลกอฮอล์",
    "cas_number": "67-63-0",
    "formula": "C3H8O"
  },
  "section_2": {
    "signal_word": "Danger",
    "signal_word_th": "อันตราย",
    "hazard_statements": ["H225", "H319", "H335"],
    "hazards_translated": [...]
  }
}
```

### DOCX Output

Automatically filled with extracted data from the template.

## How It Works

### Step 1: Regex Parser
- Extracts basic fields using regex patterns
- Fast and reliable for standard formats
- Works offline

### Step 2: LLM Parser (Optional)
- Uses OpenAI GPT-4 for intelligent extraction
- Translates to Thai
- Handles non-standard formats
- Validates data quality

### Step 3: DOCX Generator
- Fills template with extracted data
- Preserves formatting
- Creates professional output

## Cost Estimation

- **Per file**: ~$0.05-0.15 USD (10k-30k tokens)
- **100 files**: ~$5-15 USD
- **1000 files**: ~$50-150 USD

## Customization

### Add Custom Fields

Edit `schemas.py` to add more fields:

```python
class Section1Identification(BaseModel):
    your_new_field: Optional[str] = Field(None, description="...")
```

### Modify Template Mapping

Edit `generator/docx_writer.py`:

```python
mapping = {
    "Your Thai Label": "field_name_th",
}
```

### Use Different LLM Model

Set in `.env`:

```
OPENAI_MODEL=gpt-4  # or gpt-3.5-turbo
```

## Troubleshooting

### ImportError: No module named 'openai'

```bash
pip install openai
```

### OPENAI_API_KEY not found

Check `.env` file is created and contains valid key:

```bash
cat .env
```

### Template not found

Ensure `SDS Form Blank .docx` is in the correct location.

### Low confidence score

- LLM may need better prompts
- SDS format might be non-standard
- Consider manual review

## Next Steps

1. **Batch Processing**: Process 100+ SDS files
2. **PDF Support**: Add PDF → OCR → Processing
3. **Web UI**: Upload SDS → Get DOCX
4. **Advanced QA**: Automated quality checks
5. **Multi-language**: Support more languages
6. **Auto Pictograms**: Insert GHS images automatically

## Support

For issues or questions, check the main pipeline logs.
