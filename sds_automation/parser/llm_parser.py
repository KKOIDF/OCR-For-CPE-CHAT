"""
LLM-based SDS Parser - Supports OpenAI, Gemini, Claude
"""
import json
import logging
from typing import Dict, Optional, Any, Literal
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseLLMParser(ABC):
    """Base class for LLM parsers"""
    
    @abstractmethod
    def extract_and_translate(self, sds_text: str, language: str = "Thai") -> Dict[str, Any]:
        """Extract and translate SDS data"""
        pass
    
    @abstractmethod
    def translate_hazard(self, hazard_en: str, target_language: str = "Thai") -> str:
        """Translate a single hazard"""
        pass
    
    @abstractmethod
    def validate_extraction(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate extracted data"""
        pass


class OpenAISDSParser(BaseLLMParser):
    """OpenAI GPT-based parser"""
    
    def __init__(self, api_key: str, model: str = "gpt-4-turbo"):
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("Please install openai: pip install openai")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.provider = "openai"
        self.temperature = 0.7
        self.max_tokens = 4000
    
    def extract_and_translate(self, sds_text: str, language: str = "Thai") -> Dict[str, Any]:
        """Extract and translate using OpenAI"""
        
        prompt = self._build_extraction_prompt(sds_text, language)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert in Safety Data Sheet (SDS) analysis and translation. Extract key information accurately and translate to the specified language. Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            
            content = response.choices[0].message.content
            json_data = self._extract_json(content)
            
            return {
                "status": "success",
                "data": json_data,
                "provider": self.provider,
                "model": self.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                }
            }
        
        except Exception as e:
            logger.error(f"OpenAI extraction error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "provider": self.provider,
            }
    
    def translate_hazard(self, hazard_en: str, target_language: str = "Thai") -> str:
        """Translate a single hazard statement"""
        
        prompt = f"""Translate this safety hazard statement to {target_language}:

English: {hazard_en}

Respond with only the {target_language} translation, no explanation."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200,
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            logger.error(f"OpenAI translation error: {e}")
            return hazard_en
    
    def validate_extraction(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate extracted data"""
        confidence = 0.0
        issues = []
        
        if extracted_data.get("section_1"):
            s1 = extracted_data["section_1"]
            if s1.get("substance_name"):
                confidence += 0.2
            else:
                issues.append("Missing substance name")
            if s1.get("cas_number"):
                confidence += 0.1
        
        if extracted_data.get("section_2"):
            s2 = extracted_data["section_2"]
            if s2.get("hazard_statements"):
                confidence += 0.3
            if s2.get("signal_word"):
                confidence += 0.2
        
        return {
            "confidence_score": min(confidence, 1.0),
            "issues": issues,
            "is_valid": confidence >= 0.5
        }
    
    def _build_extraction_prompt(self, sds_text: str, language: str = "Thai") -> str:
        return f"""
Analyze this Safety Data Sheet (SDS) and extract key information in {language}.

SDS TEXT:
---
{sds_text[:3000]}
---

Extract and return the following information as JSON:

{{
    "section_1": {{
        "substance_name": "extracted in English",
        "substance_name_{language.lower()}": "translated to {language}",
        "cas_number": "extracted CAS number",
        "formula": "chemical formula"
    }},
    "section_2": {{
        "signal_word": "extracted signal word",
        "signal_word_{language.lower()}": "translated signal word",
        "hazard_statements": ["H-statements"],
        "hazards_translated": ["translated descriptions"]
    }},
    "extraction_confidence": 0.0-1.0
}}

Return ONLY valid JSON, no explanations.
"""
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        try:
            start_idx = text.find('{')
            end_idx = text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = text[start_idx:end_idx]
                return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.warning(f"JSON parse error: {e}")
        
        return {}


class GeminiSDSParser(BaseLLMParser):
    """Google Gemini-based parser"""
    
    def __init__(self, api_key: str, model: str = "gemini-1.5-pro"):
        try:
            import google.generativeai as genai
        except ImportError:
            raise ImportError("Please install google-generativeai: pip install google-generativeai")
        
        self.genai = genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
        self.provider = "gemini"
        self.temperature = 0.7
    
    def extract_and_translate(self, sds_text: str, language: str = "Thai") -> Dict[str, Any]:
        """Extract and translate using Gemini"""
        
        prompt = self._build_extraction_prompt(sds_text, language)
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=self.genai.types.GenerationConfig(
                    temperature=self.temperature,
                    max_output_tokens=4000,
                ),
            )
            
            content = response.text
            json_data = self._extract_json(content)
            
            return {
                "status": "success",
                "data": json_data,
                "provider": self.provider,
                "model": "gemini-1.5-pro",
            }
        
        except Exception as e:
            logger.error(f"Gemini extraction error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "provider": self.provider,
            }
    
    def translate_hazard(self, hazard_en: str, target_language: str = "Thai") -> str:
        """Translate a single hazard statement"""
        
        prompt = f"Translate to {target_language} only: {hazard_en}"
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        
        except Exception as e:
            logger.error(f"Gemini translation error: {e}")
            return hazard_en
    
    def validate_extraction(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        confidence = 0.0
        issues = []
        
        if extracted_data.get("section_1"):
            if extracted_data["section_1"].get("substance_name"):
                confidence += 0.2
            else:
                issues.append("Missing substance name")
            if extracted_data["section_1"].get("cas_number"):
                confidence += 0.1
        
        if extracted_data.get("section_2"):
            if extracted_data["section_2"].get("hazard_statements"):
                confidence += 0.3
            if extracted_data["section_2"].get("signal_word"):
                confidence += 0.2
        
        return {
            "confidence_score": min(confidence, 1.0),
            "issues": issues,
            "is_valid": confidence >= 0.5
        }
    
    def _build_extraction_prompt(self, sds_text: str, language: str = "Thai") -> str:
        return f"""
Analyze this SDS and extract key information in {language}.
Return ONLY valid JSON:

{sds_text[:3000]}

{{
    "section_1": {{"substance_name": "...", "cas_number": "..."}},
    "section_2": {{"signal_word": "...", "hazard_statements": []}}
}}
"""
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        try:
            start_idx = text.find('{')
            end_idx = text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                return json.loads(text[start_idx:end_idx])
        except Exception as e:
            logger.warning(f"JSON parse error: {e}")
        
        return {}


class ClaudeSDSParser(BaseLLMParser):
    """Anthropic Claude-based parser"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        try:
            from anthropic import Anthropic
        except ImportError:
            raise ImportError("Please install anthropic: pip install anthropic")
        
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.provider = "claude"
        self.temperature = 0.7
    
    def extract_and_translate(self, sds_text: str, language: str = "Thai") -> Dict[str, Any]:
        """Extract and translate using Claude"""
        
        prompt = self._build_extraction_prompt(sds_text, language)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                system="You are an expert in Safety Data Sheet analysis. Extract key information and translate to the specified language. Return only valid JSON.",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
            )
            
            content = response.content[0].text
            json_data = self._extract_json(content)
            
            return {
                "status": "success",
                "data": json_data,
                "provider": self.provider,
                "model": self.model,
                "usage": {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                }
            }
        
        except Exception as e:
            logger.error(f"Claude extraction error: {e}")
            return {
                "status": "error",
                "error": str(e),
                "provider": self.provider,
            }
    
    def translate_hazard(self, hazard_en: str, target_language: str = "Thai") -> str:
        """Translate a single hazard statement"""
        
        prompt = f"Translate only to {target_language}: {hazard_en}"
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=200,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )
            
            return response.content[0].text.strip()
        
        except Exception as e:
            logger.error(f"Claude translation error: {e}")
            return hazard_en
    
    def validate_extraction(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        confidence = 0.0
        issues = []
        
        if extracted_data.get("section_1"):
            if extracted_data["section_1"].get("substance_name"):
                confidence += 0.2
            else:
                issues.append("Missing substance name")
            if extracted_data["section_1"].get("cas_number"):
                confidence += 0.1
        
        if extracted_data.get("section_2"):
            if extracted_data["section_2"].get("hazard_statements"):
                confidence += 0.3
            if extracted_data["section_2"].get("signal_word"):
                confidence += 0.2
        
        return {
            "confidence_score": min(confidence, 1.0),
            "issues": issues,
            "is_valid": confidence >= 0.5
        }
    
    def _build_extraction_prompt(self, sds_text: str, language: str = "Thai") -> str:
        return f"""
Extract SDS information in {language}:

{sds_text[:3000]}

Return JSON only:
{{"section_1": {{}}, "section_2": {{}}}}
"""
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        try:
            start_idx = text.find('{')
            end_idx = text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                return json.loads(text[start_idx:end_idx])
        except Exception as e:
            logger.warning(f"JSON parse error: {e}")
        
        return {}


def create_llm_parser(
    provider: str = "openai",
    api_key: Optional[str] = None,
    model: Optional[str] = None
) -> Optional[BaseLLMParser]:
    """Factory function to create appropriate LLM parser"""
    
    provider = provider.lower().strip()
    
    if provider == "openai":
        if not api_key:
            from config import OPENAI_API_KEY
            api_key = OPENAI_API_KEY
        if not model:
            from config import OPENAI_MODEL
            model = OPENAI_MODEL
        
        return OpenAISDSParser(api_key, model)
    
    elif provider == "gemini":
        if not api_key:
            from config import GEMINI_API_KEY
            api_key = GEMINI_API_KEY
        if not model:
            from config import GEMINI_MODEL
            model = GEMINI_MODEL
        
        return GeminiSDSParser(api_key, model)
    
    elif provider == "claude":
        if not api_key:
            from config import CLAUDE_API_KEY
            api_key = CLAUDE_API_KEY
        if not model:
            from config import CLAUDE_MODEL
            model = CLAUDE_MODEL
        
        return ClaudeSDSParser(api_key, model)
    
    else:
        logger.error(f"Unknown LLM provider: {provider}")
        return None


# Backward compatibility - keep original class name
LLMSDSParser = create_llm_parser
