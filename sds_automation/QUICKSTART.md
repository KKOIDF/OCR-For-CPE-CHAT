# 🚀 SDS Automation System - Quick Start Guide

## What You Have

A complete Python-based system to automate Safety Data Sheet (SDS) processing:

```
English SDS (PDF/Text) 
    ↓
Extract Data (Regex or LLM)
    ↓
Translate to Thai (Optional, with LLM)
    ↓
Generate Structured JSON
    ↓
Fill DOCX Template
    ↓
Thai SDS Document (DOCX)
```

---

## 📂 Project Location

```
c:\Users\KritChaJ\OCR For CPE CHAT\OCR-For-SDS\sds_automation\
```

---

## ⚡ Quick Start (5 minutes)

### Step 1: Install Dependencies

```bash
cd sds_automation
pip install -r requirements.txt
```

### Step 2: Test Regex Parser (No API key needed!)

```bash
python test_parser.py
```

You should see:
```
✅ Regex parsing completed successfully!
💾 Results saved to: output/IPA_LabChem_regex_parsed.json
```

### Step 3: See Full Example

```bash
python demo.py
```

### Step 4: (Optional) Add OpenAI API Key

1. Get key from: https://platform.openai.com/api-keys
2. Edit `.env`:
   ```
   OPENAI_API_KEY=sk-xxxxx
   ```
3. Re-run demo (it will now translate to Thai)

---

## 📖 What Each Component Does

| Component | Purpose | Dependencies |
|-----------|---------|---|
| `parser/regex_parser.py` | Extract SDS fields using regex | None (fast, offline) |
| `parser/llm_parser.py` | Extract + Translate using GPT-4 | OpenAI API |
| `generator/docx_writer.py` | Fill DOCX template | python-docx |
| `main.py` | Orchestrate pipeline | All above |

---

## 🎯 Usage Examples

### Example 1: Extract Data from One SDS

```python
from parser import SDSParser

parser = SDSParser()
with open("input/IPA_LabChem.txt") as f:
    sds_text = f.read()

data = parser.extract_sections(sds_text)
print(data["section_1"]["substance_name"])
# Output: Isopropyl Alcohol (2-Propanol)
```

### Example 2: Full Pipeline with DOCX

```python
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(
    use_llm=True,  # Use LLM for translation
    template_path="SDS Form Blank .docx"
)

result = pipeline.process_sds_file(
    "input/IPA_LabChem.txt",
    generate_docx=True
)

print(f"✓ JSON: {result['json_output']}")
print(f"✓ DOCX: {result['docx_output']}")
```

### Example 3: Batch Process All Files

```python
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(use_llm=False)
results = pipeline.process_batch()

print(f"Processed: {results['successful']}/{results['total_files']}")
```

---

## 📁 File Structure

```
sds_automation/
├── input/
│   └── IPA_LabChem.txt          ← Place SDS files here
│
├── output/
│   ├── IPA_LabChem_extracted.json
│   ├── IPA_LabChem_filled.docx
│   └── batch_summary.json
│
├── parser/
│   ├── regex_parser.py          ← Regex extraction
│   └── llm_parser.py            ← LLM extraction + translation
│
├── generator/
│   └── docx_writer.py           ← DOCX auto-fill
│
├── main.py                      ← Main pipeline
├── test_parser.py               ← Test regex parser
├── demo.py                      ← Full demo
├── config.py                    ← Configuration
├── schemas.py                   ← Data models
├── requirements.txt             ← Dependencies
├── .env                         ← API keys (create this)
└── README.md                    ← Full documentation
```

---

## 🔧 Configuration

### `.env` File

Create in `sds_automation/` folder:

```bash
# OpenAI settings
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4-turbo
LOG_LEVEL=INFO
```

---

## 📊 What Gets Extracted

### Section 1: Identification
- Product form
- Substance name (English + Thai if LLM enabled)
- CAS number
- Chemical formula
- Recommended use
- Supplier info
- Emergency contact

### Section 2: Hazard Identification
- GHS signal word (Danger/Warning + Thai)
- H-statements (e.g., H225)
- P-statements (e.g., P210)
- GHS classification
- Hazard descriptions (translated if LLM enabled)

### Output Formats
- **JSON**: Structured data for further processing
- **DOCX**: Filled template for printing/sharing

---

## 💡 Tips & Tricks

### Tip 1: Offline Mode
Use regex parser (no API key needed):
```python
pipeline = SDSAutomationPipeline(use_llm=False)
```

### Tip 2: Better Translations
Use GPT-4 (more accurate):
```bash
OPENAI_MODEL=gpt-4
```

Or use GPT-3.5 (faster, cheaper):
```bash
OPENAI_MODEL=gpt-3.5-turbo
```

### Tip 3: Check Results
Always look at `output/batch_summary.json` after batch processing:
```json
{
  "total_files": 10,
  "successful": 9,
  "failed": 1,
  "files": [...]
}
```

### Tip 4: Custom Fields
Add fields to `schemas.py`:
```python
class Section1Identification(BaseModel):
    your_new_field: Optional[str] = None
```

---

## ⚠️ Troubleshooting

### Issue: ModuleNotFoundError: No module named 'openai'

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: OPENAI_API_KEY not found

**Solution:**
1. Check `.env` file exists in `sds_automation/`
2. Restart terminal
3. Verify key is valid

### Issue: Template not found

**Solution:**
Copy template to root:
```
c:\Users\KritChaJ\OCR For CPE CHAT\OCR-For-SDS\sds_automation\
SDS Form Blank .docx  ← Copy here
```

### Issue: Low confidence scores

**Solution:**
- Try different LLM model
- SDS format might be non-standard
- Review extracted data manually

---

## 🚀 Advanced Features (Coming Soon)

- [ ] PDF → OCR → Processing
- [ ] Web UI for upload
- [ ] Batch cloud processing
- [ ] Auto GHS pictogram insertion
- [ ] Multi-language support
- [ ] Automated QA checks

---

## 📈 Cost Estimate

| Volume | Cost | Model |
|--------|------|-------|
| 1 file | $0.05-0.15 | gpt-4-turbo |
| 100 files | $5-15 | gpt-4-turbo |
| 1,000 files | $50-150 | gpt-4-turbo |
| 100 files | $0.50-1.50 | gpt-3.5-turbo |

---

## 📞 Support

- Check `README.md` for full documentation
- Run `python demo.py` for examples
- Check log output for error details
- See `output/` folder for generated files

---

## 🎓 Learning Path

1. **Beginner**: Run `python test_parser.py`
2. **Intermediate**: Run `python demo.py`
3. **Advanced**: Edit `main.py` to customize
4. **Expert**: Add custom extraction logic in `parser/`

---

**Ready to go! Start with: `python test_parser.py`**
