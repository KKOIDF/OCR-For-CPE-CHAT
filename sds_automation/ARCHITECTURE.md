# 🏗️ SDS AUTOMATION SYSTEM - ARCHITECTURE GUIDE

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    SDS AUTOMATION PIPELINE                      │
└─────────────────────────────────────────────────────────────────┘

INPUT
  ↓
  📄 English SDS Text File
  └─ Format: TXT (can be extended to PDF)
  └─ Example: IPA_LabChem.txt (28KB)

PROCESSING LAYER
  ├─ 🔍 REGEX PARSER (Offline)
  │  ├─ Extract patterns using regex
  │  ├─ Fast (< 1 sec)
  │  ├─ No API needed
  │  └─ High confidence for standard fields
  │
  ├─ 🤖 LLM PARSER (With OpenAI)
  │  ├─ Intelligent field extraction
  │  ├─ Thai translation
  │  ├─ Data validation
  │  ├─ Quality scoring
  │  └─ 5-10 sec per file
  │
  └─ 📊 VALIDATION ENGINE
     ├─ Confidence scoring
     ├─ Field completeness check
     ├─ Format validation
     └─ Error handling

TRANSFORMATION LAYER
  ├─ JSON CONVERTER
  │  ├─ Structured data output
  │  ├─ Pydantic validation
  │  └─ Schema enforcement
  │
  └─ DOCX MAPPER
     ├─ Template field mapping
     ├─ Auto-fill logic
     └─ Format preservation

OUTPUT
  ├─ 📋 JSON (output/file_extracted.json)
  ├─ 📝 DOCX (output/file_filled.docx)
  ├─ 📊 Summary (output/batch_summary.json)
  └─ 📈 Logs (console output)
```

---

## Detailed Component Architecture

### 1. PARSER LAYER

```python
┌──────────────────────────────┐
│      Input: SDS Text         │
└──────────────────────────────┘
              ↓
    ┌─────────────────────┐
    │   Regex Parser      │
    ├─────────────────────┤
    │ • extract_sections()│
    │ • parse_section_1() │
    │ • parse_section_2() │
    │ • validate_fields() │
    └─────────────────────┘
              ↓
    ┌─────────────────────┐
    │   LLM Parser        │
    ├─────────────────────┤
    │ • extract_and_      │
    │   translate()       │
    │ • translate_hazard()│
    │ • validate_         │
    │   extraction()      │
    └─────────────────────┘
              ↓
    ┌─────────────────────┐
    │  Validated Data     │
    │  (Dict/JSON)        │
    └─────────────────────┘
```

### 2. DATA MODEL (Pydantic Schemas)

```
SDS Data Structure
│
├── Section 1: Identification
│   ├── product_form
│   ├── substance_name
│   ├── substance_name_th
│   ├── cas_number
│   ├── formula
│   ├── recommended_use
│   ├── synonyms []
│   ├── supplier_name
│   └── emergency_number
│
├── Section 2: Hazard Identification
│   ├── signal_word
│   ├── signal_word_th
│   ├── ghs_classification []
│   ├── hazards []
│   │   ├── hazard_category
│   │   ├── hazard_code
│   │   ├── hazard_description
│   │   └── hazard_description_th
│   ├── hazard_statements []
│   └── precautionary_statements []
│
└── Metadata
    ├── extraction_status
    ├── confidence_score
    ├── notes
    └── raw_text
```

### 3. GENERATOR LAYER

```
┌─────────────────────────────┐
│   Extracted JSON Data       │
└─────────────────────────────┘
              ↓
    ┌─────────────────────┐
    │   DOCX Writer       │
    ├─────────────────────┤
    │ • load_template()   │
    │ • fill_sds_data()   │
    │ • map_fields()      │
    │ • preserve_format() │
    │ • save()            │
    └─────────────────────┘
              ↓
┌─────────────────────────────┐
│   Filled DOCX Template      │
│   (Professional Output)     │
└─────────────────────────────┘
```

### 4. ORCHESTRATION (Main Pipeline)

```
SDSAutomationPipeline
│
├── process_sds_file()
│   ├── Read file
│   ├── Call regex parser
│   ├── Call LLM parser (if enabled)
│   ├── Validate data
│   ├── Generate JSON
│   ├── Generate DOCX (if template available)
│   └── Save outputs
│
└── process_batch()
    ├── List all input files
    ├── Loop through each file
    ├── Call process_sds_file()
    ├── Collect results
    └── Generate summary report
```

---

## Data Flow Diagram

```
                    START
                      ↓
              ┌─────────────────┐
              │ Load SDS File   │
              └────────┬────────┘
                       ↓
            ┌──────────────────────┐
            │  Regex Parser        │
            │ (Section 1 & 2)      │
            └────────┬─────────────┘
                     ↓
        ┌────────────────────────────┐
        │  LLM Parser Available?     │
        └────┬──────────────────┬────┘
             │ YES              │ NO
             ↓                  ↓
      ┌─────────────────┐  ┌─────────────────┐
      │ Call LLM        │  │ Use Regex Data  │
      │ • Extract       │  │ Only            │
      │ • Translate     │  └────────┬────────┘
      │ • Validate      │           │
      └────────┬────────┘           │
               ↓                    ↓
        ┌──────────────────────────────┐
        │  Merge/Validate Data         │
        │  • Fill missing fields       │
        │  • Calculate confidence      │
        │  • Check quality             │
        └────────┬─────────────────────┘
                 ↓
        ┌──────────────────────────────┐
        │  Save JSON Output            │
        │  output/file_extracted.json  │
        └────────┬─────────────────────┘
                 ↓
        ┌──────────────────────────────┐
        │  Template Available?         │
        └────┬──────────────────┬──────┘
             │ YES              │ NO
             ↓                  ↓
      ┌─────────────────┐  ┌─────────────┐
      │ Fill DOCX       │  │ Skip DOCX   │
      │ • Load template │  │ Generation  │
      │ • Map fields    │  └─────┬───────┘
      │ • Save output   │        ↓
      └────────┬────────┘  ┌─────────────┐
               ↓           │  Generate   │
        ┌─────────────────┐│  Summary    │
        │ DOCX Saved      ││  Report     │
        │ output/         │└─────┬───────┘
        │ file_filled.    │      ↓
        │ docx            │  ┌─────────────┐
        └────────┬────────┘  │   END       │
                 ↓           └─────────────┘
        ┌──────────────────────────┐
        │  Return Result Dict      │
        │  • status                │
        │  • files processed       │
        │  • extraction quality    │
        │  • output paths          │
        └────────┬─────────────────┘
                 ↓
            [COMPLETE]
```

---

## Interaction Diagram

### User Perspective

```
User Action                 System Response
───────────────────────────────────────────

1. Start pipeline
   python main.py    →    Initialize config
                    ↓     Load parsers
                    ←     Ready

2. Process file
   input/IPA.txt    →    Read file
                    ↓     Parse (Regex)
                    ↓     Parse (LLM if API key)
                    ↓     Validate
                    ↓     Generate outputs
                    ←     output/IPA_extracted.json
                    ←     output/IPA_filled.docx

3. Batch process
   input/*.txt      →    Loop through files
                    ↓     Process each
                    ↓     Generate summary
                    ←     output/batch_summary.json
```

---

## Module Dependencies

```
config.py ← Environment variables
           ← .env file

schemas.py ← Pydantic
            ← config.py

parser/regex_parser.py ← re module
                       ← logging
                       ← schemas.py

parser/llm_parser.py ← openai module
                     ← logging
                     ← schemas.py

generator/docx_writer.py ← python-docx
                         ← logging
                         ← schemas.py

main.py ← config.py
        ← schemas.py
        ← parser/*
        ← generator/*
        ← logging
```

---

## Processing Modes

### Mode 1: Regex Only (Offline)

```
✓ No internet required
✓ No API key needed
✓ Very fast (< 1 sec/file)
✗ Limited translation
✗ No advanced extraction

Use when:
- Offline environment
- Quick batch processing
- Cost sensitive
- Standard SDS format
```

### Mode 2: Full Pipeline (With LLM)

```
✓ Intelligent extraction
✓ Thai translation
✓ Better accuracy
✓ Confidence scoring
✗ Requires API key
✗ Slower (5-10 sec/file)
✗ Has cost per file

Use when:
- Translation needed
- Non-standard formats
- Budget available
- Quality critical
```

### Mode 3: Hybrid

```
✓ Use Regex first (fast)
✓ Fall back to LLM if needed
✓ Best of both worlds
✓ Flexible

Use when:
- Want speed with accuracy
- Some formats standard
- Some formats complex
```

---

## Configuration Options

```
config.py
├── OPENAI_API_KEY          ← Set in .env
├── OPENAI_MODEL            ← gpt-4 or gpt-3.5-turbo
├── LLM_TEMPERATURE         ← 0.0-1.0 (precision vs creativity)
├── LLM_MAX_TOKENS          ← Token limit per request
├── INPUT_DIR               ← Where to read SDS files
├── OUTPUT_DIR              ← Where to save results
├── TEMPLATES_DIR           ← Where templates are
├── LOG_LEVEL               ← DEBUG, INFO, WARNING, ERROR
└── SDS_SECTIONS            ← Sections to extract
```

---

## Error Handling Strategy

```
Try to Extract
    ↓
[Error?]
    ├─ YES ──→ Log error
    │        ↓
    │        Use available data
    │        ↓
    │        Mark confidence as low
    │        ↓
    │        Continue processing
    │
    └─ NO ──→ Continue normally
```

---

## Scalability

### Single File
- Time: 1-10 seconds
- Memory: < 100MB
- Cost: $0.01-0.15

### Batch (100 files)
- Time: 2-15 minutes
- Memory: < 500MB
- Cost: $1-15

### Large Batch (1000 files)
- Time: 20-150 minutes
- Memory: < 2GB
- Cost: $10-150

---

## Security Considerations

```
API Keys:
├─ Store in .env (never commit)
├─ Use environment variables
├─ Rotate keys regularly
└─ Monitor API usage

Data:
├─ All processing local or OpenAI
├─ No data stored permanently
├─ Users own their data
└─ GDPR compliant

File I/O:
├─ Validate file paths
├─ Check file encoding
├─ Handle permissions
└─ Error recovery
```

---

## Extension Points

Users can extend the system by:

1. **Adding Extractors**
   ```python
   # Create parser/pdf_parser.py
   class PDFSDSParser:
       def extract(self, pdf_path):
           # Custom PDF extraction logic
   ```

2. **Adding Translators**
   ```python
   # Create translator/thai_translator.py
   class ThaiTranslator:
       def translate(self, text):
           # Custom translation logic
   ```

3. **Adding Mappers**
   ```python
   # Create mapper/custom_mapper.py
   class CustomMapper:
       def map_fields(self, data):
           # Custom field mapping
   ```

4. **Custom Output Formats**
   ```python
   # Create generator/excel_writer.py
   class ExcelWriter:
       def generate(self, data, output_path):
           # Custom Excel generation
   ```

---

## Performance Optimization Tips

1. **Use Regex Mode for Large Batches**
   - 10x faster than LLM mode
   - No API costs

2. **Batch LLM Requests**
   - Process in parallel if possible
   - Use appropriate batch sizes

3. **Cache Results**
   - Save intermediate JSON
   - Reuse for multiple outputs

4. **Monitor API Costs**
   - Log token usage
   - Set cost alerts
   - Use GPT-3.5 for high volume

---

## Testing Strategy

```
Unit Tests:
├─ regex_parser_test.py
├─ llm_parser_test.py
├─ docx_writer_test.py
└─ schemas_test.py

Integration Tests:
├─ Pipeline end-to-end
├─ File I/O
└─ Error handling

Performance Tests:
├─ Parse speed
├─ Memory usage
└─ Cost tracking
```

---

## Deployment Options

### Local Desktop
```
✓ No setup required
✓ Full control
✗ Not scalable
✗ Manual execution
```

### Server/Cloud
```
✓ Scalable
✓ Scheduled jobs
✓ API endpoint
✗ Infrastructure cost
✗ Maintenance needed
```

### Web UI
```
✓ User-friendly
✓ No Python knowledge needed
✓ Accessible from anywhere
✗ More complex deployment
✗ Additional dependencies
```

---

## This Architecture Enables:

- ✅ Fast offline processing
- ✅ Intelligent cloud extraction
- ✅ Professional DOCX generation
- ✅ Batch automation
- ✅ Flexible customization
- ✅ Cost optimization
- ✅ Easy maintenance
- ✅ Future scalability

---

**Architecture designed for simplicity, power, and extensibility.**
