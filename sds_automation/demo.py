"""
Demo Script - Full Pipeline Example
Shows how to use the complete SDS automation system
"""
import json
import os
from main import SDSAutomationPipeline


def demo_regex_only():
    """Demo: Parse with regex only (no LLM, no API key needed)"""
    
    print("\n" + "="*70)
    print("DEMO 1: Regex Parsing Only (No OpenAI API needed)")
    print("="*70 + "\n")
    
    # Initialize pipeline WITHOUT LLM
    pipeline = SDSAutomationPipeline(use_llm=False)
    
    # Process file
    result = pipeline.process_sds_file(
        "input/IPA_LabChem.txt",
        generate_docx=False  # No template yet
    )
    
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    return result


def demo_with_llm():
    """Demo: Full pipeline with LLM (requires OpenAI API key)"""
    
    print("\n" + "="*70)
    print("DEMO 2: Full Pipeline with LLM Translation")
    print("="*70 + "\n")
    
    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY") or "your-key-here" in os.getenv("OPENAI_API_KEY", ""):
        print("⚠️  OPENAI_API_KEY not configured in .env")
        print("To enable this demo:")
        print("  1. Get API key from https://platform.openai.com/api-keys")
        print("  2. Set OPENAI_API_KEY in .env file")
        return None
    
    # Initialize pipeline WITH LLM
    template_path = "SDS Form Blank .docx" if os.path.exists("SDS Form Blank .docx") else None
    
    pipeline = SDSAutomationPipeline(
        use_llm=True,
        template_path=template_path
    )
    
    # Process file with LLM
    result = pipeline.process_sds_file(
        "input/IPA_LabChem.txt",
        generate_docx=bool(template_path)
    )
    
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    return result


def demo_batch_processing():
    """Demo: Batch processing multiple files"""
    
    print("\n" + "="*70)
    print("DEMO 3: Batch Processing")
    print("="*70 + "\n")
    
    pipeline = SDSAutomationPipeline(use_llm=False)  # Use regex only for demo
    
    results = pipeline.process_batch(
        generate_docx=False
    )
    
    print(json.dumps(results, indent=2, ensure_ascii=False))
    
    return results


def show_usage_examples():
    """Show Python usage examples"""
    
    print("\n" + "="*70)
    print("PYTHON USAGE EXAMPLES")
    print("="*70 + "\n")
    
    examples = """
# Example 1: Simple parsing with regex
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(use_llm=False)
result = pipeline.process_sds_file("input/IPA_LabChem.txt")
print(result["data"])


# Example 2: Full pipeline with LLM and translation
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(
    use_llm=True,
    template_path="SDS Form Blank .docx"
)
result = pipeline.process_sds_file(
    "input/IPA_LabChem.txt",
    generate_docx=True
)
print(f"DOCX saved to: {result['docx_output']}")


# Example 3: Batch processing all files
from main import SDSAutomationPipeline

pipeline = SDSAutomationPipeline(use_llm=False)
results = pipeline.process_batch()
print(f"Processed: {results['successful']}/{results['total_files']} files")


# Example 4: Access extracted data
from parser import SDSParser

parser = SDSParser()
with open("input/IPA_LabChem.txt") as f:
    text = f.read()

data = parser.extract_sections(text)
print(f"CAS Number: {data['section_1']['cas_number']}")
print(f"Hazards: {data['section_2']['hazard_statements']}")
"""
    
    print(examples)


def main():
    """Run demonstrations"""
    
    print("\n\n")
    print("█"*70)
    print("█  SDS AUTOMATION SYSTEM - DEMONSTRATION")
    print("█"*70)
    
    # Demo 1: Regex only
    demo_regex_only()
    
    # Demo 2: With LLM (if API key available)
    demo_with_llm()
    
    # Show usage
    show_usage_examples()
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70 + "\n")
    
    print("""
1. Copy SDS files to:  sds_automation/input/
2. For DOCX generation:
   - Copy template to: sds_automation/SDS Form Blank .docx
   - Set use_llm=True or False in pipeline
3. For LLM translation:
   - Set OPENAI_API_KEY in .env
   - Call pipeline with use_llm=True
4. Run: python main.py

For more info, see: README.md
    """)


if __name__ == "__main__":
    main()
