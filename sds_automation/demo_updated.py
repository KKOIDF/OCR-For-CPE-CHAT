"""
Demo Script - Gemini & Claude Support + Smart Form Filling
Shows how to use the updated SDS automation system
"""
import json
import os
from main import SDSAutomationPipeline


def demo_provider_comparison():
    """Demo: Compare different LLM providers"""
    
    print("\n" + "="*80)
    print("🤖 DEMO: Multi-Provider LLM Support")
    print("="*80 + "\n")
    
    providers = ["openai", "gemini", "claude"]
    
    for provider in providers:
        print(f"\n📍 Testing {provider.upper()} provider:")
        print("-" * 60)
        
        pipeline = SDSAutomationPipeline(
            use_llm=False,  # Start with regex for demo
            llm_provider=provider
        )
        
        print(f"✓ Pipeline initialized with {provider}")
        print(f"  API Key configured: ", end="")
        
        # Check if API key is available
        if provider == "openai":
            has_key = os.getenv("OPENAI_API_KEY") is not None
        elif provider == "gemini":
            has_key = os.getenv("GEMINI_API_KEY") is not None
        elif provider == "claude":
            has_key = os.getenv("CLAUDE_API_KEY") is not None
        
        if has_key:
            print("✅ YES (ready to use)")
        else:
            print("❌ NO (set in .env to enable)")


def demo_regex_and_smart_fill():
    """Demo: Regex + Smart Form Filling"""
    
    print("\n" + "="*80)
    print("📋 DEMO: Smart Form Field Detection & Filling")
    print("="*80 + "\n")
    
    # Initialize without LLM (offline mode)
    pipeline = SDSAutomationPipeline(use_llm=False)
    
    # Process file
    result = pipeline.process_sds_file(
        "input/IPA_LabChem.txt",
        generate_docx=False
    )
    
    print(json.dumps({
        "status": result["status"],
        "file": result["file_name"],
        "provider": result["provider"],
        "steps": result["steps"],
        "extracted_fields": {
            "section_1": {
                "substance_name": result.get("data", {}).get("section_1", {}).get("substance_name"),
                "cas_number": result.get("data", {}).get("section_1", {}).get("cas_number"),
            },
            "section_2": {
                "signal_word": result.get("data", {}).get("section_2", {}).get("signal_word"),
                "hazard_count": len(result.get("data", {}).get("section_2", {}).get("hazard_statements", [])),
            }
        }
    }, indent=2, ensure_ascii=False))


def demo_gemini_translation():
    """Demo: Gemini Translation (if API key available)"""
    
    print("\n" + "="*80)
    print("🌐 DEMO: Gemini AI Translation")
    print("="*80 + "\n")
    
    if not os.getenv("GEMINI_API_KEY"):
        print("⚠️  GEMINI_API_KEY not configured")
        print("To enable this demo:")
        print("  1. Get API key from: https://makersuite.google.com/app/apikey")
        print("  2. Set GEMINI_API_KEY in .env")
        print("  3. Run: python demo_gemini.py")
        return
    
    print("ℹ️  Initializing Gemini pipeline...")
    
    pipeline = SDSAutomationPipeline(
        use_llm=True,
        llm_provider="gemini",
        template_path="SDS Form Blank .docx" if os.path.exists("SDS Form Blank .docx") else None
    )
    
    result = pipeline.process_sds_file(
        "input/IPA_LabChem.txt",
        generate_docx=bool(pipeline.template_path)
    )
    
    print(json.dumps({
        "status": result["status"],
        "provider": result["provider"],
        "outputs": {
            "json": result.get("json_output"),
            "docx": result.get("docx_output"),
        }
    }, indent=2, ensure_ascii=False))


def demo_claude_translation():
    """Demo: Claude Translation (if API key available)"""
    
    print("\n" + "="*80)
    print("🧠 DEMO: Claude AI Translation")
    print("="*80 + "\n")
    
    if not os.getenv("CLAUDE_API_KEY"):
        print("⚠️  CLAUDE_API_KEY not configured")
        print("To enable this demo:")
        print("  1. Get API key from: https://console.anthropic.com")
        print("  2. Set CLAUDE_API_KEY in .env")
        print("  3. Run: python demo_claude.py")
        return
    
    print("ℹ️  Initializing Claude pipeline...")
    
    pipeline = SDSAutomationPipeline(
        use_llm=True,
        llm_provider="claude",
        template_path="SDS Form Blank .docx" if os.path.exists("SDS Form Blank .docx") else None
    )
    
    result = pipeline.process_sds_file(
        "input/IPA_LabChem.txt",
        generate_docx=bool(pipeline.template_path)
    )
    
    print(json.dumps({
        "status": result["status"],
        "provider": result["provider"],
        "outputs": {
            "json": result.get("json_output"),
            "docx": result.get("docx_output"),
        }
    }, indent=2, ensure_ascii=False))


def show_features():
    """Show all available features"""
    
    print("\n" + "="*80)
    print("✨ NEW FEATURES")
    print("="*80 + "\n")
    
    features = """
1️⃣  Multi-Provider LLM Support
   ✅ OpenAI (GPT-4, GPT-3.5)
   ✅ Google Gemini (gemini-1.5-pro, gemini-pro)
   ✅ Anthropic Claude (Claude 3 models)
   
   Usage:
   - Set LLM_PROVIDER in .env (openai, gemini, claude)
   - Or: pipeline = SDSAutomationPipeline(llm_provider="gemini")

2️⃣  Smart Form Field Detection
   ✅ Auto-detect form fields in DOCX
   ✅ Fuzzy field matching (60%+ similarity)
   ✅ Thai label recognition
   ✅ Table and paragraph field support
   
   Usage:
   - create_filled_document(..., detect_fields=True)
   - Fields auto-matched to extracted data

3️⃣  Intelligent Form Filling
   ✅ Pattern-based field identification
   ✅ Confidence scoring
   ✅ Fallback strategies
   ✅ Preservation of formatting
   
   Usage:
   - Works automatically with SmartDOCXWriter
   - No manual field mapping needed

4️⃣  Provider Configuration in .env
   ✅ LLM_PROVIDER=openai|gemini|claude
   ✅ Per-provider API keys
   ✅ Per-provider model selection
   
   Example .env:
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=...
   GEMINI_MODEL=gemini-1.5-pro

5️⃣  Form Mapping Config
   ✅ Customizable field mapping
   ✅ Thai label support
   ✅ Multiple language support
   ✅ Extension points for custom mappers
"""
    
    print(features)


def main():
    """Run all demonstrations"""
    
    print("\n\n")
    print("█"*80)
    print("█  SDS AUTOMATION SYSTEM - UPDATED FEATURES DEMO")
    print("█"*80)
    
    # Show features
    show_features()
    
    # Demo 1: Provider comparison
    demo_provider_comparison()
    
    # Demo 2: Regex + Smart fill
    demo_regex_and_smart_fill()
    
    # Demo 3: Gemini (if available)
    demo_gemini_translation()
    
    # Demo 4: Claude (if available)
    demo_claude_translation()
    
    print("\n" + "="*80)
    print("📚 NEXT STEPS")
    print("="*80 + "\n")
    
    steps = """
1. Set your preferred LLM provider in .env:
   LLM_PROVIDER=gemini  # or openai, claude

2. Set the corresponding API key:
   GEMINI_API_KEY=...
   
   Or:
   - OpenAI: https://platform.openai.com/api-keys
   - Gemini: https://makersuite.google.com/app/apikey
   - Claude: https://console.anthropic.com

3. Install dependencies:
   pip install -r requirements.txt

4. Run the pipeline:
   python main.py
   
   Or with your chosen provider:
   pipeline = SDSAutomationPipeline(llm_provider="gemini")

5. Check results:
   - JSON: output/IPA_LabChem_extracted.json
   - DOCX: output/IPA_LabChem_filled.docx
"""
    
    print(steps)
    
    print("\n" + "="*80)
    print("🎯 COMPARISON GUIDE")
    print("="*80 + "\n")
    
    comparison = """
┌─────────────┬──────────────────┬──────────────┬───────────┐
│ Provider    │ Speed            │ Cost         │ Quality   │
├─────────────┼──────────────────┼──────────────┼───────────┤
│ Gemini      │ ⚡ Very Fast    │ 💰 Cheapest  │ ✅ Good   │
│ Claude      │ ⚡⚡ Fast       │ 💰💰 Cheap  │ ✅✅ Best │
│ OpenAI GPT-4│ 🐢 Moderate     │ 💰💰💰 Exp │ ✅✅✅Max │
│ OpenAI 3.5  │ ⚡⚡⚡ Fastest  │ 💰 Cheap    │ ✅ Good   │
└─────────────┴──────────────────┴──────────────┴───────────┘

Recommendation:
- Best quality: Claude (balanced)
- Best speed: OpenAI 3.5-turbo
- Best value: Gemini (free tier available)
- Most accurate: OpenAI GPT-4
"""
    
    print(comparison)


if __name__ == "__main__":
    main()
