"""
Parser initialization
"""
from .regex_parser import SDSParser, parse_sds_file
from .llm_parser import LLMSDSParser

__all__ = ["SDSParser", "LLMSDSParser", "parse_sds_file"]
