# 🌐 Using Gemini with SDS Automation

## Quick Start (2 minutes)

### Step 1: Get Gemini API Key
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API key"
3. Copy the key

### Step 2: Add to .env
```env
GEMINI_API_KEY=your_api_key_here
LLM_PROVIDER=gemini
```

### Step 3: Run Pipeline
```bash
python main.py
```

---

## Why Gemini? 🤔

| Feature | Gemini | Claude | GPT-4 |
|---------|--------|--------|-------|
| **Cost** | FREE (generous free tier) | $$ | $$$ |
| **Speed** | ⚡ Very Fast | ⚡⚡ | 🐢 |
| **Quality** | ✅ Good | ✅✅ Best | ✅✅✅ |
| **Thai Support** | ✅ Excellent | ✅✅ | ✅✅ |

**Verdict:** Best for cost-conscious operations. Excellent Thai translation.

---

## Configuration Examples

### Example 1: Basic Gemini Setup
```python
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(
    use_llm=True,
    llm_provider="gemini"
)

result = pipeline.process_sds_file("input/IPA_LabChem.txt")
print(result)
```

### Example 2: With Custom Model
```python
# In .env:
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-1.5-pro  # or gemini-pro

# In Python:
pipeline = SDSAutomationPipeline(llm_provider="gemini")
```

### Example 3: Batch Processing with Gemini
```python
pipeline = SDSAutomationPipeline(
    use_llm=True,
    llm_provider="gemini",
    template_path="SDS Form Blank .docx"
)

results = pipeline.process_batch(
    input_folder="input/",
    output_folder="output/",
    generate_docx=True
)

# 100+ files processed with Gemini translation
# All outputs in output/ folder
```

---

## Available Gemini Models

```
gemini-1.5-pro      ← RECOMMENDED (best quality + speed)
gemini-pro          (older but stable)
gemini-1.5-flash    (fastest, slightly lower quality)
```

---

## Troubleshooting Gemini

### ❌ "GEMINI_API_KEY not configured"
**Fix:** 
1. Set in .env: `GEMINI_API_KEY=your_key`
2. Or pass directly: `create_llm_parser("gemini", api_key="your_key")`

### ❌ "Failed to initialize Gemini parser"
**Fix:**
1. Check API key is valid
2. Verify internet connection
3. Try: `pip install --upgrade google-generativeai`

### ❌ "Rate limit exceeded"
**Fix:**
1. Wait a moment and retry
2. Use batching with delays
3. Consider upgrading quota

### ❌ "Thai translation not working"
**Fix:**
1. Gemini supports Thai natively - should work
2. Try: `GEMINI_MODEL=gemini-1.5-pro`
3. Check input SDS has clear Thai sections

---

## Performance Tips

### 1. Use Right Model for Task
```python
# For bulk processing (cost-effective):
GEMINI_MODEL=gemini-1.5-flash

# For complex extraction (higher quality):
GEMINI_MODEL=gemini-1.5-pro
```

### 2. Batch Processing
```python
# Process 100+ files efficiently
results = pipeline.process_batch(
    input_folder="ocr_txt/",
    generate_docx=True
)
# Gemini API handles rate limiting automatically
```

### 3. Disable LLM if Not Needed
```python
# Just extraction (fast, free):
pipeline = SDSAutomationPipeline(use_llm=False)

# With Gemini translation:
pipeline = SDSAutomationPipeline(use_llm=True, llm_provider="gemini")
```

---

## Output Examples

### Input
```
Safety Data Sheet: Isopropyl Alcohol
Language: English
```

### Output with Gemini
```json
{
  "section_1": {
    "substance_name_en": "Isopropyl Alcohol",
    "substance_name_th": "แอลกอฮอล์ไอโซโพรพิล",
    "cas_number": "67-63-0",
    "formula": "C₃H₈O"
  },
  "section_2": {
    "signal_word_en": "Danger",
    "signal_word_th": "อันตราย",
    "hazard_statements": [...],
    "precautionary_statements": [...]
  }
}
```

---

## Cost Analysis

### Scenario: 100 SDS Files Processing

**With Gemini (Free Tier):**
- Free tier: ~1M tokens/month
- Avg SDS: ~3000 tokens
- ~333 files free/month
- Cost: **$0** ✅

**With Claude:**
- ~$10-20/100 files
- Cost: **$10-20** 

**With GPT-4:**
- ~$30-50/100 files
- Cost: **$30-50**

**Recommendation:** Use Gemini for production batch processing!

---

## Multi-Language Support with Gemini

Gemini-1.5 supports excellent Thai translation:

```python
# Automatic Thai translation
result = llm_parser.extract_and_translate(sds_text, "Thai")

# Output will include:
# - English fields (original)
# - Thai fields (translated by Gemini)
```

---

## FAQ

**Q: Is Gemini good for chemical/technical Thai?**
A: Yes! Gemini-1.5 has been trained on technical documentation in Thai.

**Q: Can I process 1000+ files?**
A: Yes, use batch processing with automatic rate limiting.

**Q: How fast is Gemini?**
A: ~1-2 seconds per SDS file (very fast).

**Q: Do I need to pay?**
A: Free tier is generous. Pay-as-you-go after quota.

**Q: What if API changes?**
A: We use factory pattern - easy to swap providers.

---

## Switching Between Providers

```python
# Easy provider switching
for provider in ["openai", "gemini", "claude"]:
    pipeline = SDSAutomationPipeline(llm_provider=provider)
    result = pipeline.process_sds_file("input/IPA_LabChem.txt")
    print(f"{provider}: {result['status']}")
```

---

## Getting Help

1. **Check logs:**
   ```bash
   python main.py 2>&1 | more
   ```

2. **Verify setup:**
   ```bash
   python demo_updated.py
   ```

3. **Test API key:**
   ```python
   from parser.llm_parser import create_llm_parser
   parser = create_llm_parser("gemini")
   print("✓ Gemini configured correctly")
   ```

---

**Ready to start?** Run: `python main.py`

**Questions?** Check [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) for more details.
