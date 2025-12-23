"""
LLM-Powered Analysis Engine for OBE Attainment.

This module provides high-level analysis functions that combine
the OBE calculation engine with LLM-powered insights to generate
comprehensive analysis reports.

Features:
    - Attainment pattern analysis
    - Automated improvement suggestions
    - Personalized student recommendations
    - Teaching reform proposals
    - Gap analysis with root causes

Author: OBE Analysis Team
Version: 1.0.0
"""

import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.llm.service import LLMService, LLMResponse, get_llm_service
from app.llm.prompts import (
    SYSTEM_PROMPTS,
    get_analysis_prompt,
    get_recommendation_prompt,
    get_improvement_prompt,
)
from app.obe_engine.calculator import AttainmentResult


@dataclass
class AnalysisReport:
    """
    Comprehensive analysis report structure.

    Attributes:
        analysis_type: Type of analysis performed
        summary: Executive summary
        findings: Key findings list
        recommendations: List of recommendations
        action_items: Prioritized action items
        raw_response: Raw LLM response
        metadata: Additional metadata
    """
    analysis_type: str
    summary: str
    findings: List[Dict[str, Any]]
    recommendations: List[Dict[str, Any]]
    action_items: List[Dict[str, Any]]
    raw_response: str
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "analysis_type": self.analysis_type,
            "summary": self.summary,
            "findings": self.findings,
            "recommendations": self.recommendations,
            "action_items": self.action_items,
            "metadata": self.metadata
        }


@dataclass
class ImprovementSuggestion:
    """
    Structured improvement suggestion.

    Attributes:
        title: Suggestion title
        category: Category (curriculum, assessment, teaching, etc.)
        priority: Priority level (1-5, 1 being highest)
        description: Detailed description
        actions: Specific actions to take
        expected_impact: Expected improvement
        timeline: Suggested timeline
        resources: Required resources
    """
    title: str
    category: str
    priority: int
    description: str
    actions: List[str]
    expected_impact: str
    timeline: str
    resources: List[str]

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "category": self.category,
            "priority": self.priority,
            "description": self.description,
            "actions": self.actions,
            "expected_impact": self.expected_impact,
            "timeline": self.timeline,
            "resources": self.resources
        }


@dataclass
class StudentRecommendation:
    """
    Personalized student recommendation.

    Attributes:
        student_id: Student identifier
        strengths: Identified strengths
        improvement_areas: Areas for improvement
        learning_activities: Suggested activities
        short_term_goals: Goals for this semester
        long_term_goals: Goals for graduation
        study_tips: Personalized study tips
    """
    student_id: int
    strengths: List[str]
    improvement_areas: List[str]
    learning_activities: List[Dict[str, str]]
    short_term_goals: List[str]
    long_term_goals: List[str]
    study_tips: List[str]

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "student_id": self.student_id,
            "strengths": self.strengths,
            "improvement_areas": self.improvement_areas,
            "learning_activities": self.learning_activities,
            "short_term_goals": self.short_term_goals,
            "long_term_goals": self.long_term_goals,
            "study_tips": self.study_tips
        }


class AnalysisEngine:
    """
    Main analysis engine combining OBE calculations with LLM insights.

    This engine orchestrates the analysis workflow:
    1. Process raw attainment data
    2. Generate statistical analysis
    3. Call LLM for insights and recommendations
    4. Structure the results into actionable reports

    Example:
        >>> engine = AnalysisEngine()
        >>> report = await engine.analyze_course_attainment(
        ...     clo_results, assessments, context
        ... )
        >>> print(report.summary)
    """

    def __init__(self, llm_service: Optional[LLMService] = None):
        """
        Initialize the analysis engine.

        Args:
            llm_service: Optional LLM service instance
        """
        self.llm_service = llm_service or get_llm_service()

    async def analyze_attainment(
        self,
        attainment_results: List[AttainmentResult],
        analysis_type: str,
        context: Optional[Dict] = None
    ) -> AnalysisReport:
        """
        Analyze attainment results using LLM.

        Args:
            attainment_results: List of attainment calculation results
            analysis_type: Type of analysis (clo, plo, ga)
            context: Additional context information

        Returns:
            AnalysisReport: Comprehensive analysis report
        """
        context = context or {}

        # Prepare data for analysis
        data = {
            "results": [
                {
                    "code": r.outcome_code,
                    "name": r.outcome_code,  # Would be enriched with actual name
                    "attainment": r.attainment_value,
                    "target": r.target_value,
                    "level": r.level.value,
                    "student_count": r.student_count,
                    "statistics": r.statistics
                }
                for r in attainment_results
            ],
            "target": context.get("target_attainment", 0.6),
            "student_count": max((r.student_count for r in attainment_results), default=0)
        }

        # Map analysis type to prompt type
        prompt_type_map = {
            "clo": "clo_attainment",
            "plo": "plo_attainment",
            "ga": "ga_attainment"
        }
        prompt_type = prompt_type_map.get(analysis_type, "general")

        # Generate analysis prompt
        if prompt_type == "clo_attainment":
            data["clo_results"] = data["results"]
        elif prompt_type == "plo_attainment":
            data["plo_results"] = data["results"]

        prompt = get_analysis_prompt(prompt_type, data, context)

        # Get LLM response
        response = await self.llm_service.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPTS["education_expert"],
            temperature=0.7
        )

        # Parse and structure response
        return self._parse_analysis_response(
            response.content,
            analysis_type,
            data
        )

    async def generate_improvement_plan(
        self,
        gaps: List[Dict],
        context: Optional[Dict] = None
    ) -> List[ImprovementSuggestion]:
        """
        Generate improvement suggestions for identified gaps.

        Args:
            gaps: List of identified gaps
            context: Additional context

        Returns:
            List[ImprovementSuggestion]: Structured improvement suggestions
        """
        context = context or {}

        improvement_data = {
            "issues": [
                {
                    "title": g.get("name", "Unknown"),
                    "severity": "high" if g.get("gap", 0) > 0.2 else "medium",
                    "area": g.get("type", "learning_outcome")
                }
                for g in gaps
            ],
            "resources": context.get("resources", {}),
            "constraints": context.get("constraints", [])
        }

        prompt = get_improvement_prompt(improvement_data, context)

        response = await self.llm_service.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPTS["curriculum_specialist"],
            temperature=0.7
        )

        return self._parse_improvement_response(response.content)

    async def generate_student_recommendations(
        self,
        student_id: int,
        performance_data: Dict,
        context: Optional[Dict] = None
    ) -> StudentRecommendation:
        """
        Generate personalized recommendations for a student.

        Args:
            student_id: Student identifier
            performance_data: Student's performance data
            context: Additional context

        Returns:
            StudentRecommendation: Personalized recommendations
        """
        context = context or {}

        prompt = get_recommendation_prompt(
            "personalized",
            performance_data,
            context
        )

        response = await self.llm_service.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPTS["student_advisor"],
            temperature=0.8  # Slightly higher for more personalized responses
        )

        return self._parse_recommendation_response(student_id, response.content)

    async def analyze_trends(
        self,
        trend_data: List[tuple],
        context: Optional[Dict] = None
    ) -> Dict:
        """
        Analyze attainment trends over time.

        Args:
            trend_data: List of (period, attainment) tuples
            context: Additional context

        Returns:
            Dict: Trend analysis with insights
        """
        context = context or {}

        # Calculate basic trend statistics
        from app.obe_engine.statistics import perform_trend_analysis
        trend_stats = perform_trend_analysis(trend_data)

        data = {
            "trends": trend_data,
            "direction": trend_stats["direction"],
            "slope": trend_stats["slope"],
            "r_squared": trend_stats["r_squared"]
        }

        prompt = get_analysis_prompt("trend", data, context)

        response = await self.llm_service.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPTS["education_expert"],
            temperature=0.7
        )

        return {
            "statistics": trend_stats,
            "interpretation": response.content,
            "data": trend_data
        }

    def _parse_analysis_response(
        self,
        response: str,
        analysis_type: str,
        data: Dict
    ) -> AnalysisReport:
        """Parse LLM response into structured report."""
        # Extract sections from response
        sections = self._extract_sections(response)

        findings = []
        recommendations = []
        action_items = []

        # Parse findings
        if "findings" in sections:
            findings = [{"description": f} for f in sections["findings"]]
        elif "overall assessment" in sections:
            findings = [{"description": sections["overall assessment"]}]

        # Parse recommendations
        if "recommendations" in sections:
            recommendations = [
                {"description": r, "priority": i + 1}
                for i, r in enumerate(sections["recommendations"])
            ]
        elif "specific recommendations" in sections:
            recommendations = [
                {"description": r, "priority": i + 1}
                for i, r in enumerate(sections["specific recommendations"])
            ]

        # Parse action items
        if "action items" in sections:
            action_items = [
                {"description": a, "priority": i + 1}
                for i, a in enumerate(sections["action items"])
            ]

        # Generate summary
        summary = sections.get("summary", "")
        if not summary and findings:
            summary = findings[0].get("description", "Analysis completed.")[:500]

        return AnalysisReport(
            analysis_type=analysis_type,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            action_items=action_items,
            raw_response=response,
            metadata={
                "outcome_count": len(data.get("results", [])),
                "student_count": data.get("student_count", 0)
            }
        )

    def _parse_improvement_response(
        self,
        response: str
    ) -> List[ImprovementSuggestion]:
        """Parse LLM response into improvement suggestions."""
        suggestions = []

        # Simple parsing - extract numbered items
        lines = response.split("\n")
        current_suggestion = None
        current_category = "general"

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect category headers
            lower_line = line.lower()
            if "curriculum" in lower_line:
                current_category = "curriculum"
            elif "assessment" in lower_line:
                current_category = "assessment"
            elif "teaching" in lower_line or "faculty" in lower_line:
                current_category = "teaching"
            elif "student" in lower_line:
                current_category = "student_support"

            # Detect numbered items as suggestions
            if line and line[0].isdigit() and "." in line[:3]:
                if current_suggestion:
                    suggestions.append(current_suggestion)
                current_suggestion = ImprovementSuggestion(
                    title=line.split(".", 1)[-1].strip()[:100],
                    category=current_category,
                    priority=len(suggestions) + 1,
                    description=line,
                    actions=[],
                    expected_impact="Improved attainment",
                    timeline="1-3 months",
                    resources=[]
                )
            elif current_suggestion and line.startswith("-"):
                current_suggestion.actions.append(line[1:].strip())

        if current_suggestion:
            suggestions.append(current_suggestion)

        return suggestions[:10]  # Limit to top 10 suggestions

    def _parse_recommendation_response(
        self,
        student_id: int,
        response: str
    ) -> StudentRecommendation:
        """Parse LLM response into student recommendation."""
        sections = self._extract_sections(response)

        return StudentRecommendation(
            student_id=student_id,
            strengths=sections.get("strengths", [])[:5],
            improvement_areas=sections.get("priority areas", sections.get("areas for improvement", []))[:5],
            learning_activities=[
                {"activity": a, "description": ""}
                for a in sections.get("specific learning activities", sections.get("learning activities", []))[:5]
            ],
            short_term_goals=sections.get("short term goals", sections.get("short-term goals", []))[:3],
            long_term_goals=sections.get("long term goals", sections.get("long-term goals", []))[:3],
            study_tips=sections.get("study strategies", sections.get("study tips", []))[:5]
        )

    def _extract_sections(self, text: str) -> Dict[str, Any]:
        """Extract sections from LLM response."""
        sections = {}
        current_section = "general"
        current_content = []

        lines = text.split("\n")
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            # Check for section headers (markdown format)
            if stripped.startswith("#") or stripped.startswith("**"):
                # Save previous section
                if current_content:
                    sections[current_section.lower()] = self._parse_section_content(current_content)
                # Start new section
                current_section = stripped.lstrip("#* ").rstrip("*:")
                current_content = []
            else:
                current_content.append(stripped)

        # Save last section
        if current_content:
            sections[current_section.lower()] = self._parse_section_content(current_content)

        return sections

    def _parse_section_content(self, lines: List[str]) -> List[str]:
        """Parse section content into list of items."""
        items = []
        current_item = []

        for line in lines:
            if line.startswith("-") or line.startswith("•") or (line and line[0].isdigit()):
                if current_item:
                    items.append(" ".join(current_item))
                current_item = [line.lstrip("-•0123456789. ")]
            else:
                current_item.append(line)

        if current_item:
            items.append(" ".join(current_item))

        return items if items else [" ".join(lines)]


# =============================================================================
# Convenience Functions
# =============================================================================


async def analyze_attainment_patterns(
    attainment_results: List[AttainmentResult],
    context: Optional[Dict] = None
) -> AnalysisReport:
    """
    Convenience function for attainment pattern analysis.

    Args:
        attainment_results: Attainment calculation results
        context: Additional context

    Returns:
        AnalysisReport: Analysis report
    """
    engine = AnalysisEngine()
    return await engine.analyze_attainment(
        attainment_results,
        "clo",
        context
    )


async def generate_improvement_suggestions(
    gaps: List[Dict],
    context: Optional[Dict] = None
) -> List[ImprovementSuggestion]:
    """
    Convenience function for generating improvement suggestions.

    Args:
        gaps: Identified gaps
        context: Additional context

    Returns:
        List[ImprovementSuggestion]: Improvement suggestions
    """
    engine = AnalysisEngine()
    return await engine.generate_improvement_plan(gaps, context)


async def generate_personalized_recommendations(
    student_id: int,
    performance_data: Dict,
    context: Optional[Dict] = None
) -> StudentRecommendation:
    """
    Convenience function for student recommendations.

    Args:
        student_id: Student identifier
        performance_data: Student performance data
        context: Additional context

    Returns:
        StudentRecommendation: Personalized recommendations
    """
    engine = AnalysisEngine()
    return await engine.generate_student_recommendations(
        student_id,
        performance_data,
        context
    )
