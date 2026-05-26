"""
Main SDS Automation Pipeline (Updated with Gemini & Cl Claude support)
Orchestrates extraction, translation, mapping, and DOCX generation
"""
import logging
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime

from config import (
    OPENAI_API_KEY, OPENAI_MODEL, INPUT_DIR, OUTPUT_DIR, 
    TEMPLATES_DIR, LOG_LEVEL, LLM_PROVIDER,
    GEMINI_API_KEY, GEMINI_MODEL,
    CLAUDE_API_KEY, CLAUDE_MODEL,
)
from parser import SDSParser
from parser.llm_parser import create_llm_parser
from generator.docx_writer_smart import SmartDOCXWriter, create_filled_document


# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SDSAutomationPipeline:
    """Main orchestration pipeline for SDS processing (Multi-Provider LLM)"""
    
    def __init__(
        self,
        use_llm: bool = True,
        llm_provider: str = "openai",
        template_path: Optional[str] = None
    ):
        """
        Initialize pipeline
        
        Args:
            use_llm: Whether to use LLM for extraction and translation
            llm_provider: LLM provider (openai, gemini, claude)
            template_path: Path to DOCX template
        """
        self.use_llm = use_llm
        self.llm_provider = llm_provider or LLM_PROVIDER
        self.template_path = template_path
        self.regex_parser = SDSParser()
        
        if use_llm:
            self.llm_parser = self._init_llm_parser()
        else:
            self.llm_parser = None
        
        logger.info(f"Pipeline initialized (LLM: {use_llm}, Provider: {self.llm_provider})")
    
    def _init_llm_parser(self):
        """Initialize LLM parser based on provider"""
        
        try:
            parser = create_llm_parser(
                provider=self.llm_provider,
            )
            
            if parser:
                logger.info(f"✓ {self.llm_provider.upper()} parser initialized")
                return parser
            else:
                logger.warning(f"Failed to initialize {self.llm_provider} parser")
                return None
        
        except Exception as e:
            logger.error(f"Error initializing LLM parser: {e}")
            return None
    
    def process_sds_file(
        self,
        file_path: str,
        output_format: str = "json",
        generate_docx: bool = False
    ) -> Dict[str, Any]:
        """
        Process a single SDS file
        
        Args:
            file_path: Path to SDS text file
            output_format: Output format (json, dict, etc.)
            generate_docx: Whether to generate DOCX file
        
        Returns:
            Result dictionary with status and data
        """
        
        logger.info(f"📄 Processing: {file_path}")
        
        result = {
            "file_name": os.path.basename(file_path),
            "timestamp": datetime.now().isoformat(),
            "status": "pending",
            "steps": {},
            "provider": self.llm_provider if self.use_llm else "regex_only"
        }
        
        try:
            # Step 1: Read file
            with open(file_path, 'r', encoding='utf-8') as f:
                sds_text = f.read()
            
            result["steps"]["read_file"] = "✓"
            logger.info("✓ File read")
            
            # Step 2: Parse with regex
            regex_data = self.regex_parser.extract_sections(sds_text)
            result["steps"]["regex_parsing"] = "✓"
            logger.info("✓ Regex parsing")
            
            # Step 3: LLM extraction and translation (if enabled)
            if self.use_llm and self.llm_parser:
                llm_result = self.llm_parser.extract_and_translate(sds_text, "Thai")
                
                if llm_result["status"] == "success":
                    extracted_data = llm_result["data"]
                    result["steps"]["llm_extraction"] = "✓"
                    result["llm_usage"] = llm_result.get("usage", {})
                    logger.info(f"✓ {self.llm_provider.upper()} extraction + translation")
                else:
                    # Fallback to regex
                    extracted_data = regex_data
                    result["steps"]["llm_extraction"] = "⚠ (using regex)"
                    logger.warning(f"⚠ {self.llm_provider.upper()} failed, using regex data")
            else:
                extracted_data = regex_data
                result["steps"]["llm_extraction"] = "skipped"
            
            # Step 4: Validate extraction
            if self.llm_parser:
                validation = self.llm_parser.validate_extraction(extracted_data)
            else:
                validation = {"confidence_score": 0.7, "issues": []}
            
            result["validation"] = validation
            logger.info(f"✓ Validation (confidence: {validation.get('confidence_score', 'N/A'):.2f})")
            
            # Step 5: Generate DOCX if requested
            if generate_docx and self.template_path:
                docx_output = self._generate_docx(file_path, extracted_data)
                result["docx_output"] = docx_output
                result["steps"]["docx_generation"] = "✓"
                logger.info(f"✓ DOCX generated")
            
            # Step 6: Save JSON output
            json_output = self._save_json_output(file_path, extracted_data)
            result["json_output"] = json_output
            result["steps"]["json_output"] = "✓"
            
            result["status"] = "success"
            result["data"] = extracted_data
            
            logger.info(f"✓ Processing complete")
        
        except Exception as e:
            logger.error(f"✗ Processing failed: {e}")
            result["status"] = "error"
            result["error"] = str(e)
        
        return result
    
    def process_batch(
        self,
        input_folder: Optional[str] = None,
        output_folder: Optional[str] = None,
        generate_docx: bool = False
    ) -> Dict[str, Any]:
        """
        Process multiple SDS files
        
        Args:
            input_folder: Input folder (uses config default if None)
            output_folder: Output folder (uses config default if None)
            generate_docx: Whether to generate DOCX files
        
        Returns:
            Summary of batch processing
        """
        
        input_folder = input_folder or INPUT_DIR
        output_folder = output_folder or OUTPUT_DIR
        
        logger.info(f"🔄 Batch processing: {input_folder}")
        
        results = {
            "timestamp": datetime.now().isoformat(),
            "provider": self.llm_provider if self.use_llm else "regex_only",
            "total_files": 0,
            "successful": 0,
            "failed": 0,
            "files": []
        }
        
        # Get all .txt files
        txt_files = [f for f in os.listdir(input_folder) if f.endswith('.txt')]
        results["total_files"] = len(txt_files)
        
        logger.info(f"Found {len(txt_files)} SDS files")
        
        for file_name in txt_files:
            file_path = os.path.join(input_folder, file_name)
            
            try:
                result = self.process_sds_file(
                    file_path,
                    generate_docx=generate_docx
                )
                
                if result["status"] == "success":
                    results["successful"] += 1
                else:
                    results["failed"] += 1
                
                results["files"].append(result)
            
            except Exception as e:
                logger.error(f"Error processing {file_name}: {e}")
                results["failed"] += 1
                results["files"].append({
                    "file_name": file_name,
                    "status": "error",
                    "error": str(e)
                })
        
        # Save summary
        summary_path = os.path.join(output_folder, "batch_summary.json")
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✓ Batch complete: {results['successful']}/{results['total_files']} success")
        logger.info(f"  Summary: {summary_path}")
        
        return results
    
    def _generate_docx(self, sds_file_path: str, extracted_data: Dict[str, Any]) -> str:
        """Generate DOCX file from extracted data"""
        
        if not self.template_path:
            raise ValueError("Template path not set")
        
        # Create output path
        base_name = os.path.splitext(os.path.basename(sds_file_path))[0]
        output_path = os.path.join(OUTPUT_DIR, f"{base_name}_filled.docx")
        
        # Create filled document
        success = create_filled_document(
            self.template_path,
            extracted_data,
            output_path,
            detect_fields=True
        )
        
        if success:
            logger.info(f"DOCX: {output_path}")
            return output_path
        else:
            raise Exception("Failed to generate DOCX")
    
    def _save_json_output(self, sds_file_path: str, extracted_data: Dict[str, Any]) -> str:
        """Save extracted data as JSON"""
        
        base_name = os.path.splitext(os.path.basename(sds_file_path))[0]
        output_path = os.path.join(OUTPUT_DIR, f"{base_name}_extracted.json")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(extracted_data, f, indent=2, ensure_ascii=False)
        
        return output_path


def main():
    """Main entry point"""
    
    logger.info("="*70)
    logger.info("SDS Automation Pipeline (Multi-Provider)")
    logger.info("="*70)
    
    # Initialize pipeline with configured provider
    template_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "SDS Form Blank .docx"
    )
    
    pipeline = SDSAutomationPipeline(
        use_llm=True,
        llm_provider=LLM_PROVIDER,
        template_path=template_path if os.path.exists(template_path) else None
    )
    
    # Example: Process a single file
    sample_file = os.path.join(INPUT_DIR, "IPA_LabChem.txt")
    
    if os.path.exists(sample_file):
        result = pipeline.process_sds_file(
            sample_file,
            generate_docx=bool(pipeline.template_path)
        )
        
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("ℹ️  Sample file not found. Set up input files to use the pipeline.")


if __name__ == "__main__":
    main()
