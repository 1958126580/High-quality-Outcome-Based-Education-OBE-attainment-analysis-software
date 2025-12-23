"""
LLM Integration Module for OBE Attainment Analysis.

This module provides integration with Large Language Models (LLMs)
for intelligent analysis and recommendations:
    - Score pattern analysis
    - Qualitative feedback interpretation
    - Personalized learning recommendations
    - Teaching reform suggestions
    - Gap analysis and improvement plans

Supported Providers:
    - OpenAI (GPT-4, GPT-3.5)
    - Anthropic (Claude)

Author: OBE Analysis Team
Version: 1.0.0
"""

from app.llm.service import (
    LLMService,
    LLMProvider,
    get_llm_service,
)
from app.llm.prompts import (
    PromptTemplate,
    get_analysis_prompt,
    get_recommendation_prompt,
    get_improvement_prompt,
)
from app.llm.analyzer import (
    AnalysisEngine,
    analyze_attainment_patterns,
    generate_improvement_suggestions,
    generate_personalized_recommendations,
)

__all__ = [
    # Service
    "LLMService",
    "LLMProvider",
    "get_llm_service",
    # Prompts
    "PromptTemplate",
    "get_analysis_prompt",
    "get_recommendation_prompt",
    "get_improvement_prompt",
    # Analyzer
    "AnalysisEngine",
    "analyze_attainment_patterns",
    "generate_improvement_suggestions",
    "generate_personalized_recommendations",
]
