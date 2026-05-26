"""
Test Script - Demonstrates SDS parsing without LLM
Run with: python test_parser.py
"""
import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from parser import SDSParser


def test_regex_parser():
    """Test regex-based SDS parser"""
    
    print("="*70)
    print("SDS Automation System - Regex Parser Test")
    print("="*70)
    print()
    
    # Load test file
    test_file = os.path.join(os.path.dirname(__file__), "input", "IPA_LabChem.txt")
    
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    print(f"📄 Testing with: {os.path.basename(test_file)}")
    print()
    
    # Read file
    with open(test_file, 'r', encoding='utf-8') as f:
        sds_text = f.read()
    
    print(f"📊 File size: {len(sds_text)} characters")
    print()
    
    # Parse with regex
    parser = SDSParser()
    
    print("🔍 Parsing Section 1: Identification")
    print("-" * 70)
    section_1 = parser.parse_section_1(sds_text)
    
    for key, value in section_1.items():
        if value:
            if isinstance(value, list):
                print(f"  {key:20s}: {', '.join(value[:3])}")
            else:
                print(f"  {key:20s}: {value}")
    
    print()
    print("🔍 Parsing Section 2: Hazard Identification")
    print("-" * 70)
    section_2 = parser.parse_section_2(sds_text)
    
    for key, value in section_2.items():
        if value:
            if isinstance(value, list):
                print(f"  {key:20s}: {len(value)} items")
                for item in value[:3]:
                    print(f"    - {item}")
            else:
                print(f"  {key:20s}: {value}")
    
    print()
    print("✅ Regex parsing completed successfully!")
    print()
    
    # Save results
    output = {
        "section_1": section_1,
        "section_2": section_2,
    }
    
    output_file = os.path.join(
        os.path.dirname(__file__),
        "output",
        "IPA_LabChem_regex_parsed.json"
    )
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Results saved to: {output_file}")
    print()
    
    print("="*70)
    print("Next Steps:")
    print("="*70)
    print()
    print("1. To use LLM features:")
    print("   - Set your OPENAI_API_KEY in .env")
    print("   - Run: python main.py")
    print()
    print("2. To process batch files:")
    print("   - Place SDS files in: input/")
    print("   - Set template in: sds_automation/SDS Form Blank .docx")
    print("   - Run: python main.py")
    print()
    print("3. To generate DOCX:")
    print("   - Ensure template is available")
    print("   - Results will be in: output/")
    print()


if __name__ == "__main__":
    test_regex_parser()
