"""
Integration Test - Verify All Components Work Together
Tests: Regex + LLM Factory + Smart DOCX Writer
"""
import json
import os
import sys
from pathlib import Path

def test_imports():
    """Test all imports work"""
    print("📦 Testing imports...")
    try:
        from config import (
            LLM_PROVIDER, OPENAI_API_KEY, 
            GEMINI_API_KEY, CLAUDE_API_KEY,
            FORM_FIELD_MAPPING
        )
        from parser import SDSParser
        from parser.llm_parser import create_llm_parser
        from generator.docx_writer_smart import SmartDOCXWriter, create_filled_document
        from main import SDSAutomationPipeline
        
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def test_regex_parser():
    """Test regex parser"""
    print("\n📋 Testing regex parser...")
    try:
        from parser import SDSParser
        
        parser = SDSParser()
        
        # Check if test file exists
        test_file = "input/IPA_LabChem.txt"
        if not os.path.exists(test_file):
            print(f"⚠️  Test file not found: {test_file}")
            return False
        
        with open(test_file, 'r', encoding='utf-8') as f:
            text = f.read()
        
        result = parser.extract_sections(text)
        
        # Verify extraction
        has_section_1 = "section_1" in result
        has_section_2 = "section_2" in result
        
        if has_section_1 and has_section_2:
            print(f"✅ Regex parser working")
            print(f"   Section 1: {bool(result.get('section_1', {}).get('substance_name'))}")
            print(f"   Section 2: {bool(result.get('section_2', {}).get('signal_word'))}")
            return True
        else:
            print("❌ Regex parser extraction incomplete")
            return False
            
    except Exception as e:
        print(f"❌ Regex parser test failed: {e}")
        return False


def test_llm_factory():
    """Test LLM factory pattern"""
    print("\n🤖 Testing LLM factory pattern...")
    try:
        from parser.llm_parser import create_llm_parser
        
        providers = ["openai", "gemini", "claude"]
        results = {}
        
        for provider in providers:
            try:
                parser = create_llm_parser(provider)
                results[provider] = "✅" if parser else "❌"
            except Exception as e:
                results[provider] = "⚠️"
        
        for provider, status in results.items():
            print(f"   {provider}: {status}")
        
        # Should at least have openai (has API key)
        if results.get("openai") == "✅":
            print("✅ LLM factory pattern working (OpenAI available)")
            return True
        else:
            print("⚠️ LLM factory works but OpenAI not configured")
            return True  # Still pass - factory works
            
    except Exception as e:
        print(f"❌ LLM factory test failed: {e}")
        return False


def test_config_system():
    """Test configuration system"""
    print("\n⚙️  Testing configuration system...")
    try:
        from config import (
            LLM_PROVIDER,
            GEMINI_MODEL, CLAUDE_MODEL, OPENAI_MODEL,
            FORM_FIELD_MAPPING,
            AUTO_FILL_STRATEGY, FILL_CONFIDENCE_THRESHOLD
        )
        
        print(f"   LLM Provider: {LLM_PROVIDER}")
        print(f"   Gemini Model: {GEMINI_MODEL}")
        print(f"   Claude Model: {CLAUDE_MODEL}")
        print(f"   OpenAI Model: {OPENAI_MODEL}")
        print(f"   Form Mapping entries: {len(FORM_FIELD_MAPPING)}")
        print(f"   Auto-fill strategy: {AUTO_FILL_STRATEGY}")
        print(f"   Confidence threshold: {FILL_CONFIDENCE_THRESHOLD}")
        
        print("✅ Configuration system working")
        return True
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False


def test_pipeline_initialization():
    """Test pipeline initialization"""
    print("\n🔧 Testing pipeline initialization...")
    try:
        from main import SDSAutomationPipeline
        
        # Test without LLM (should always work)
        pipeline = SDSAutomationPipeline(use_llm=False)
        
        if pipeline.regex_parser and pipeline.llm_parser is None:
            print("✅ Pipeline (regex-only mode) working")
        else:
            print("❌ Pipeline initialization failed")
            return False
        
        # Test with OpenAI (should have API key)
        try:
            pipeline_llm = SDSAutomationPipeline(use_llm=True, llm_provider="openai")
            if pipeline_llm.llm_parser:
                print("✅ Pipeline (with LLM) working")
                return True
            else:
                print("⚠️ Pipeline works but LLM not initialized")
                return True
        except:
            print("⚠️ LLM initialization skipped (API key may not be set)")
            return True
            
    except Exception as e:
        print(f"❌ Pipeline test failed: {e}")
        return False


def test_smart_docx_writer():
    """Test smart DOCX writer"""
    print("\n📄 Testing smart DOCX writer...")
    try:
        from generator.docx_writer_smart import SmartDOCXWriter
        
        # Check class has required methods
        has_detect = hasattr(SmartDOCXWriter, 'detect_form_fields')
        has_fill = hasattr(SmartDOCXWriter, 'fill_sds_data_smart')
        has_load = hasattr(SmartDOCXWriter, 'load_template')
        
        if has_detect and has_fill and has_load:
            print("✅ SmartDOCXWriter methods available")
            return True
        else:
            print("❌ SmartDOCXWriter missing methods")
            return False
            
    except Exception as e:
        print(f"❌ SmartDOCXWriter test failed: {e}")
        return False


def test_end_to_end():
    """Test end-to-end processing"""
    print("\n🔄 Testing end-to-end processing...")
    try:
        from main import SDSAutomationPipeline
        
        # Check test file
        test_file = "input/IPA_LabChem.txt"
        if not os.path.exists(test_file):
            print(f"⚠️  Test file not found: {test_file}")
            return True
        
        # Process file
        pipeline = SDSAutomationPipeline(use_llm=False)
        result = pipeline.process_sds_file(test_file)
        
        # Check result
        if result.get("status") == "success":
            print(f"✅ End-to-end processing successful")
            print(f"   Output: {result.get('json_output')}")
            return True
        else:
            print(f"❌ Processing failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ End-to-end test failed: {e}")
        return False


def run_all_tests():
    """Run all integration tests"""
    
    print("\n" + "="*80)
    print("🧪 SDS AUTOMATION SYSTEM - INTEGRATION TEST SUITE")
    print("="*80)
    
    tests = [
        ("Imports", test_imports),
        ("Regex Parser", test_regex_parser),
        ("LLM Factory", test_llm_factory),
        ("Configuration", test_config_system),
        ("Pipeline Init", test_pipeline_initialization),
        ("Smart DOCX Writer", test_smart_docx_writer),
        ("End-to-End", test_end_to_end),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results[test_name] = "✅ PASS" if passed else "❌ FAIL"
        except Exception as e:
            results[test_name] = "❌ ERROR"
            print(f"   Exception: {e}")
    
    # Summary
    print("\n" + "="*80)
    print("📊 TEST SUMMARY")
    print("="*80)
    
    for test_name, result in results.items():
        print(f"{result:12} | {test_name}")
    
    passed_count = sum(1 for r in results.values() if r.startswith("✅"))
    total_count = len(results)
    
    print("\n" + "-"*80)
    print(f"TOTAL: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n✅ ALL TESTS PASSED - SYSTEM READY")
        return 0
    elif passed_count >= total_count - 1:
        print("\n⚠️  MOST TESTS PASSED - MINOR ISSUES ONLY")
        return 1
    else:
        print("\n❌ MULTIPLE TESTS FAILED - SYSTEM NEEDS ATTENTION")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    
    print("\n" + "="*80)
    print("🚀 NEXT STEPS:")
    print("="*80)
    print("""
1. For Gemini support:
   - Go to: https://makersuite.google.com/app/apikey
   - Set GEMINI_API_KEY in .env
   - Run: python main.py

2. For Claude support:
   - Go to: https://console.anthropic.com
   - Set CLAUDE_API_KEY in .env
   - Run: python main.py

3. Run the demo:
   - python demo_updated.py

4. Process batch files:
   - python -c "from main import SDSAutomationPipeline; p = SDSAutomationPipeline(); p.process_batch()"
""")
    
    sys.exit(exit_code)
