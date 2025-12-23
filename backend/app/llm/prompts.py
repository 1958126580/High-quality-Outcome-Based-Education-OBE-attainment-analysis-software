"""
Prompt Templates for LLM-Powered Analysis.

This module contains carefully crafted prompts for various
OBE analysis tasks. Prompts are designed based on educational
theory and best practices in prompt engineering.

Prompt Categories:
    - Attainment Analysis: Interpret attainment data
    - Recommendations: Generate improvement suggestions
    - Gap Analysis: Identify and explain gaps
    - Student Feedback: Personalized learning advice
    - Teaching Reform: Curriculum improvement suggestions

Author: OBE Analysis Team
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class PromptTemplate(str, Enum):
    """Available prompt templates."""
    ATTAINMENT_ANALYSIS = "attainment_analysis"
    STUDENT_RECOMMENDATION = "student_recommendation"
    IMPROVEMENT_PLAN = "improvement_plan"
    GAP_ANALYSIS = "gap_analysis"
    TEACHING_REFORM = "teaching_reform"
    COHORT_COMPARISON = "cohort_comparison"
    TREND_INTERPRETATION = "trend_interpretation"


# =============================================================================
# System Prompts
# =============================================================================

SYSTEM_PROMPTS = {
    "education_expert": """You are an expert educational analyst specializing in
Outcome-Based Education (OBE) and higher education assessment. You have deep knowledge of:

- Bloom's Taxonomy and cognitive skill levels
- ABET accreditation criteria for engineering programs
- Washington Accord graduate attributes
- Constructive alignment principles (Biggs & Tang)
- Kirkpatrick's evaluation model
- Educational data analysis and statistics

Your role is to provide insightful, actionable analysis of student learning outcomes,
identify patterns in educational data, and suggest evidence-based improvements.
Always be specific, cite relevant educational theory where appropriate, and provide
practical recommendations that can be implemented by instructors and administrators.

When analyzing data:
1. Look for patterns and trends
2. Consider both strengths and areas for improvement
3. Provide context for the numbers
4. Suggest specific, actionable interventions
5. Consider the broader educational goals""",

    "curriculum_specialist": """You are a curriculum development specialist with expertise in:

- Learning outcome design and alignment
- Assessment strategy development
- Curriculum mapping techniques
- Accreditation requirements
- Continuous improvement processes

Your role is to analyze curriculum effectiveness, identify gaps in learning outcome
coverage, and suggest improvements to course design and assessment methods.
Be specific about which courses, assessments, or learning outcomes need attention.""",

    "student_advisor": """You are an academic advisor helping students understand their
learning progress and plan for improvement. You are supportive, encouraging, and
practical in your advice. You understand that:

- Students have different learning styles and paces
- Motivation and confidence are important for success
- Specific, achievable goals help students improve
- Students need to understand WHY certain skills matter

Provide personalized, encouraging feedback while being honest about areas
that need work. Focus on growth mindset and actionable steps."""
}


# =============================================================================
# Analysis Prompts
# =============================================================================

def get_analysis_prompt(
    analysis_type: str,
    data: Dict,
    context: Optional[Dict] = None
) -> str:
    """
    Generate an analysis prompt based on type and data.

    Args:
        analysis_type: Type of analysis to perform
        data: Data to analyze
        context: Additional context information

    Returns:
        str: Formatted prompt for LLM
    """
    context = context or {}

    if analysis_type == "clo_attainment":
        return _get_clo_analysis_prompt(data, context)
    elif analysis_type == "plo_attainment":
        return _get_plo_analysis_prompt(data, context)
    elif analysis_type == "gap_analysis":
        return _get_gap_analysis_prompt(data, context)
    elif analysis_type == "trend":
        return _get_trend_analysis_prompt(data, context)
    else:
        return _get_general_analysis_prompt(data, context)


def _get_clo_analysis_prompt(data: Dict, context: Dict) -> str:
    """Generate CLO attainment analysis prompt."""
    return f"""Analyze the following Course Learning Outcome (CLO) attainment data:

Course: {context.get('course_name', 'Unknown Course')}
Semester: {context.get('semester', 'Unknown Semester')}
Students: {data.get('student_count', 'N/A')}
Target Attainment: {data.get('target', 0.6):.0%}

CLO Attainment Results:
{_format_clo_results(data.get('clo_results', []))}

Assessment Methods Used:
{_format_assessments(data.get('assessments', []))}

Please provide:

1. **Overall Assessment**
   - How is the course performing overall in terms of learning outcomes?
   - Which CLOs are performing well and why?
   - Which CLOs need attention?

2. **Pattern Analysis**
   - Are there any patterns in the data (e.g., certain types of CLOs performing better)?
   - How do different assessment types contribute to CLO attainment?
   - Are there any anomalies or unexpected results?

3. **Bloom's Taxonomy Analysis**
   - How are students performing at different cognitive levels?
   - Are higher-order thinking skills (Analyze, Evaluate, Create) adequately assessed?

4. **Specific Recommendations**
   - For each CLO below target, provide 2-3 specific improvement strategies
   - Suggest assessment modifications if needed
   - Recommend teaching interventions

5. **Action Items**
   - List 3-5 immediate actions the instructor should take
   - Prioritize based on impact and feasibility

Be specific and actionable in your recommendations."""


def _get_plo_analysis_prompt(data: Dict, context: Dict) -> str:
    """Generate PLO attainment analysis prompt."""
    return f"""Analyze the following Program Learning Outcome (PLO) attainment data:

Program: {context.get('program_name', 'Unknown Program')}
Period: {context.get('period', 'Unknown Period')}
Total Students: {data.get('student_count', 'N/A')}
Target Attainment: {data.get('target', 0.6):.0%}

PLO Attainment Summary:
{_format_plo_results(data.get('plo_results', []))}

Contributing Courses:
{_format_courses(data.get('courses', []))}

Please provide:

1. **Program Health Assessment**
   - Overall program performance against accreditation requirements
   - Strongest and weakest program outcomes
   - Comparison to typical benchmarks

2. **Curriculum Analysis**
   - Are all PLOs adequately covered by courses?
   - Are there gaps in the curriculum?
   - Is the course sequence effective?

3. **Graduate Attribute Mapping**
   - How do PLO attainments translate to graduate attributes?
   - Are graduates meeting the expected competencies?

4. **Continuous Improvement Recommendations**
   - Specific curriculum modifications needed
   - Course-level interventions to improve weak PLOs
   - Assessment strategy improvements

5. **Accreditation Readiness**
   - Are attainment levels acceptable for accreditation?
   - Documentation improvements needed
   - Evidence gaps to address

Provide strategic recommendations for program improvement."""


def _get_gap_analysis_prompt(data: Dict, context: Dict) -> str:
    """Generate gap analysis prompt."""
    return f"""Perform a gap analysis on the following OBE attainment data:

Scope: {context.get('scope', 'Course/Program')}
Target Attainment Level: {data.get('target', 0.6):.0%}

Outcomes Below Target:
{_format_gaps(data.get('gaps', []))}

Historical Performance:
{_format_history(data.get('history', []))}

Please provide:

1. **Root Cause Analysis**
   - For each gap, identify potential root causes
   - Consider curriculum, instruction, assessment, and student factors
   - Identify systemic vs. isolated issues

2. **Impact Assessment**
   - How critical is each gap?
   - What are the consequences if not addressed?
   - Which gaps should be prioritized?

3. **Intervention Strategies**
   - Specific interventions for each gap
   - Short-term fixes vs. long-term solutions
   - Resource requirements

4. **Success Metrics**
   - How will you measure improvement?
   - Realistic targets for next assessment cycle
   - Leading indicators to track progress

5. **Implementation Plan**
   - Timeline for addressing gaps
   - Responsible parties
   - Checkpoints and review dates

Focus on practical, implementable solutions."""


def _get_trend_analysis_prompt(data: Dict, context: Dict) -> str:
    """Generate trend analysis prompt."""
    return f"""Analyze the following attainment trend data:

Scope: {context.get('scope', 'Course/Program')}
Time Period: {context.get('period', 'Multiple Semesters')}

Trend Data:
{_format_trends(data.get('trends', []))}

Statistical Summary:
- Direction: {data.get('direction', 'Unknown')}
- Slope: {data.get('slope', 0):.4f}
- R-squared: {data.get('r_squared', 0):.4f}

Please provide:

1. **Trend Interpretation**
   - Is the trend statistically significant?
   - What does this trend mean for the program?
   - How does it compare to expected patterns?

2. **Contributing Factors**
   - What might be driving the observed trend?
   - Internal factors (curriculum, instruction, assessment)
   - External factors (student population, industry changes)

3. **Forecast and Risk Assessment**
   - Where is performance heading if trends continue?
   - What risks does this pose?
   - Warning signs to watch for

4. **Recommendations**
   - If improving: How to sustain positive momentum?
   - If declining: What interventions are needed?
   - If stable: Is this acceptable or should we aim higher?

5. **Benchmarking**
   - How does this compare to similar programs?
   - What are best practices we could adopt?

Provide data-driven insights and actionable recommendations."""


def _get_general_analysis_prompt(data: Dict, context: Dict) -> str:
    """Generate general analysis prompt."""
    return f"""Analyze the following educational data:

Context: {context.get('description', 'OBE Attainment Analysis')}

Data:
{_format_general_data(data)}

Please provide:

1. **Key Findings**
   - What are the main takeaways from this data?
   - Any notable patterns or anomalies?

2. **Interpretation**
   - What does this data tell us about student learning?
   - How does this relate to educational goals?

3. **Recommendations**
   - What actions should be taken based on this data?
   - Prioritize recommendations by impact

4. **Follow-up Questions**
   - What additional data would be helpful?
   - What should be monitored going forward?

Be specific and actionable in your analysis."""


# =============================================================================
# Recommendation Prompts
# =============================================================================

def get_recommendation_prompt(
    recommendation_type: str,
    student_data: Dict,
    context: Optional[Dict] = None
) -> str:
    """
    Generate a recommendation prompt for students.

    Args:
        recommendation_type: Type of recommendation
        student_data: Student performance data
        context: Additional context

    Returns:
        str: Formatted prompt
    """
    context = context or {}

    return f"""Generate personalized learning recommendations for this student:

Student Profile:
- Program: {context.get('program', 'Unknown')}
- Current Semester: {student_data.get('semester', 'Unknown')}
- Overall GPA: {student_data.get('gpa', 'N/A')}

Learning Outcome Performance:
{_format_student_performance(student_data.get('performance', {}))}

Strengths:
{_format_list(student_data.get('strengths', []))}

Areas for Improvement:
{_format_list(student_data.get('improvements', []))}

Please provide personalized recommendations:

1. **Strengths Recognition**
   - Acknowledge what the student is doing well
   - How can they leverage these strengths?

2. **Priority Areas**
   - Which 2-3 areas should be the focus?
   - Why are these important for their career?

3. **Specific Learning Activities**
   - Concrete activities to improve each area
   - Resources to use (books, courses, practice)
   - Time estimates for each activity

4. **Study Strategies**
   - Personalized study techniques
   - How to balance different learning outcomes

5. **Short and Long-term Goals**
   - What to achieve this semester
   - Goals for graduation

Be encouraging, specific, and realistic. Use a supportive tone
that motivates the student while being honest about challenges."""


# =============================================================================
# Improvement Plan Prompts
# =============================================================================

def get_improvement_prompt(
    improvement_data: Dict,
    context: Optional[Dict] = None
) -> str:
    """
    Generate a prompt for improvement plan creation.

    Args:
        improvement_data: Data about areas needing improvement
        context: Additional context

    Returns:
        str: Formatted prompt
    """
    context = context or {}

    return f"""Create a comprehensive improvement plan based on the following analysis:

Scope: {context.get('scope', 'Course/Program')}
Timeframe: {context.get('timeframe', 'Next Academic Year')}

Issues Identified:
{_format_issues(improvement_data.get('issues', []))}

Current Resources:
{_format_resources(improvement_data.get('resources', {}))}

Constraints:
{_format_list(improvement_data.get('constraints', []))}

Please create a detailed improvement plan:

1. **Executive Summary**
   - Overview of current situation
   - Key objectives of the improvement plan
   - Expected outcomes

2. **Priority Actions** (for each issue)
   - Specific intervention strategy
   - Responsible party
   - Resources required
   - Success metrics
   - Timeline

3. **Curriculum Modifications**
   - Course content changes
   - Assessment modifications
   - Delivery method improvements

4. **Faculty Development**
   - Training needs
   - Best practices to adopt
   - Collaboration opportunities

5. **Student Support**
   - Academic support mechanisms
   - Tutoring or supplemental instruction
   - Early warning systems

6. **Assessment Strategy**
   - How to measure improvement
   - Data collection methods
   - Review checkpoints

7. **Risk Mitigation**
   - Potential obstacles
   - Contingency plans
   - Stakeholder communication

8. **Resource Requirements**
   - Budget estimate
   - Personnel needs
   - Technology requirements

9. **Implementation Timeline**
   - Phase 1: Immediate actions (1-3 months)
   - Phase 2: Short-term (3-6 months)
   - Phase 3: Long-term (6-12 months)

Ensure the plan is specific, measurable, achievable, relevant, and time-bound (SMART)."""


# =============================================================================
# Helper Functions
# =============================================================================

def _format_clo_results(clo_results: List[Dict]) -> str:
    """Format CLO results for prompt."""
    if not clo_results:
        return "No CLO data available."

    lines = []
    for clo in clo_results:
        status = "✓" if clo.get('attainment', 0) >= clo.get('target', 0.6) else "✗"
        lines.append(
            f"  {status} {clo.get('code', 'CLO')}: {clo.get('name', 'Unknown')}\n"
            f"     Attainment: {clo.get('attainment', 0):.1%} | "
            f"Target: {clo.get('target', 0.6):.1%} | "
            f"Bloom Level: {clo.get('bloom_level', 'Unknown')}"
        )
    return "\n".join(lines)


def _format_plo_results(plo_results: List[Dict]) -> str:
    """Format PLO results for prompt."""
    if not plo_results:
        return "No PLO data available."

    lines = []
    for plo in plo_results:
        status = "✓" if plo.get('attainment', 0) >= plo.get('target', 0.6) else "✗"
        lines.append(
            f"  {status} {plo.get('code', 'PLO')}: {plo.get('name', 'Unknown')}\n"
            f"     Attainment: {plo.get('attainment', 0):.1%} | "
            f"Contributing CLOs: {plo.get('clo_count', 0)}"
        )
    return "\n".join(lines)


def _format_assessments(assessments: List[Dict]) -> str:
    """Format assessment information for prompt."""
    if not assessments:
        return "No assessment data available."

    lines = []
    for a in assessments:
        lines.append(
            f"  - {a.get('name', 'Unknown')}: "
            f"Weight: {a.get('weight', 0):.0%} | "
            f"Avg Score: {a.get('avg_score', 0):.1f}%"
        )
    return "\n".join(lines)


def _format_courses(courses: List[Dict]) -> str:
    """Format course information for prompt."""
    if not courses:
        return "No course data available."

    lines = []
    for c in courses:
        lines.append(
            f"  - {c.get('code', 'Unknown')}: {c.get('name', 'Unknown')}\n"
            f"    CLO Attainment: {c.get('attainment', 0):.1%}"
        )
    return "\n".join(lines)


def _format_gaps(gaps: List[Dict]) -> str:
    """Format gap information for prompt."""
    if not gaps:
        return "No gaps identified."

    lines = []
    for g in gaps:
        lines.append(
            f"  - {g.get('code', 'Unknown')}: {g.get('name', 'Unknown')}\n"
            f"    Current: {g.get('current', 0):.1%} | "
            f"Target: {g.get('target', 0.6):.1%} | "
            f"Gap: {g.get('gap', 0):.1%}"
        )
    return "\n".join(lines)


def _format_history(history: List[Dict]) -> str:
    """Format historical data for prompt."""
    if not history:
        return "No historical data available."

    lines = []
    for h in history:
        lines.append(
            f"  - {h.get('period', 'Unknown')}: {h.get('attainment', 0):.1%}"
        )
    return "\n".join(lines)


def _format_trends(trends: List[tuple]) -> str:
    """Format trend data for prompt."""
    if not trends:
        return "No trend data available."

    lines = []
    for period, value in trends:
        lines.append(f"  - {period}: {value:.1%}")
    return "\n".join(lines)


def _format_student_performance(performance: Dict) -> str:
    """Format student performance data."""
    if not performance:
        return "No performance data available."

    lines = []
    for outcome, data in performance.items():
        attainment = data.get('attainment', 0)
        status = "✓" if attainment >= 0.6 else "✗"
        lines.append(f"  {status} {outcome}: {attainment:.1%}")
    return "\n".join(lines)


def _format_list(items: List[str]) -> str:
    """Format a simple list."""
    if not items:
        return "None specified."
    return "\n".join(f"  - {item}" for item in items)


def _format_issues(issues: List[Dict]) -> str:
    """Format issue list."""
    if not issues:
        return "No issues identified."

    lines = []
    for i, issue in enumerate(issues, 1):
        lines.append(
            f"  {i}. {issue.get('title', 'Unknown')}\n"
            f"     Severity: {issue.get('severity', 'Unknown')} | "
            f"Area: {issue.get('area', 'Unknown')}"
        )
    return "\n".join(lines)


def _format_resources(resources: Dict) -> str:
    """Format resource information."""
    if not resources:
        return "No resource information available."

    lines = []
    for key, value in resources.items():
        lines.append(f"  - {key}: {value}")
    return "\n".join(lines)


def _format_general_data(data: Dict) -> str:
    """Format general data dictionary."""
    import json
    return json.dumps(data, indent=2, default=str)
