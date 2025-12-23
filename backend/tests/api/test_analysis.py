"""
API Tests for Analysis Endpoints.

This module contains comprehensive tests for the OBE analysis API,
including CLO, PLO, and trend analysis endpoints.

Author: OBE Analysis Team
Version: 1.0.0
"""

import pytest
from httpx import AsyncClient
from fastapi import status


# =============================================================================
# CLO Analysis Tests
# =============================================================================

class TestCLOAnalysis:
    """Tests for CLO attainment analysis endpoints."""

    @pytest.mark.asyncio
    async def test_get_clo_attainment_success(self, client: AsyncClient):
        """Test successful CLO attainment retrieval."""
        response = await client.get(
            "/api/v1/analysis/clo/1",
            params={"offering_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "attainment" in data
        assert "target" in data
        assert "is_achieved" in data

    @pytest.mark.asyncio
    async def test_get_clo_attainment_with_method(self, client: AsyncClient):
        """Test CLO attainment with specific calculation method."""
        response = await client.get(
            "/api/v1/analysis/clo/1",
            params={"offering_id": 1, "method": "threshold"},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["method"] == "threshold"

    @pytest.mark.asyncio
    async def test_get_clo_attainment_invalid_clo(self, client: AsyncClient):
        """Test CLO attainment with non-existent CLO returns 404."""
        response = await client.get(
            "/api/v1/analysis/clo/99999",
            params={"offering_id": 1},
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_get_all_clos_for_offering(self, client: AsyncClient):
        """Test retrieving all CLO attainments for a course offering."""
        response = await client.get(
            "/api/v1/analysis/offering/1/clos",
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert "clo_id" in data[0]
            assert "attainment" in data[0]


# =============================================================================
# PLO Analysis Tests
# =============================================================================

class TestPLOAnalysis:
    """Tests for PLO attainment analysis endpoints."""

    @pytest.mark.asyncio
    async def test_get_plo_attainment_success(self, client: AsyncClient):
        """Test successful PLO attainment retrieval."""
        response = await client.get(
            "/api/v1/analysis/plo/1",
            params={"program_id": 1, "semester_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "attainment" in data
        assert "target" in data
        assert "contributing_clos" in data

    @pytest.mark.asyncio
    async def test_get_all_plos_for_program(self, client: AsyncClient):
        """Test retrieving all PLO attainments for a program."""
        response = await client.get(
            "/api/v1/analysis/program/1/plos",
            params={"semester_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_plo_attainment_includes_statistics(self, client: AsyncClient):
        """Test that PLO attainment includes statistical data."""
        response = await client.get(
            "/api/v1/analysis/plo/1",
            params={"program_id": 1, "semester_id": 1, "include_stats": True},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        if "statistics" in data:
            stats = data["statistics"]
            assert "mean" in stats or "sample_size" in stats


# =============================================================================
# Trend Analysis Tests
# =============================================================================

class TestTrendAnalysis:
    """Tests for trend analysis endpoints."""

    @pytest.mark.asyncio
    async def test_get_plo_trend_success(self, client: AsyncClient):
        """Test successful PLO trend retrieval."""
        response = await client.get(
            "/api/v1/analysis/trend/plo/1",
            params={"program_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "trends" in data
        assert isinstance(data["trends"], list)

    @pytest.mark.asyncio
    async def test_get_course_trend(self, client: AsyncClient):
        """Test course-level trend analysis."""
        response = await client.get(
            "/api/v1/analysis/trend/course/1",
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "course_id" in data
        assert "trends" in data

    @pytest.mark.asyncio
    async def test_trend_with_semester_range(self, client: AsyncClient):
        """Test trend analysis with semester range filter."""
        response = await client.get(
            "/api/v1/analysis/trend/plo/1",
            params={
                "program_id": 1,
                "start_semester_id": 1,
                "end_semester_id": 3,
            },
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "trends" in data


# =============================================================================
# Comparative Analysis Tests
# =============================================================================

class TestComparativeAnalysis:
    """Tests for comparative analysis endpoints."""

    @pytest.mark.asyncio
    async def test_compare_courses(self, client: AsyncClient):
        """Test comparing attainment across courses."""
        response = await client.post(
            "/api/v1/analysis/compare/courses",
            json={"course_ids": [1, 2, 3], "semester_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "comparisons" in data

    @pytest.mark.asyncio
    async def test_compare_semesters(self, client: AsyncClient):
        """Test comparing attainment across semesters."""
        response = await client.post(
            "/api/v1/analysis/compare/semesters",
            json={"plo_id": 1, "semester_ids": [1, 2, 3]},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "comparisons" in data


# =============================================================================
# LLM Insights Tests
# =============================================================================

class TestLLMInsights:
    """Tests for LLM-powered analysis insights."""

    @pytest.mark.asyncio
    async def test_get_clo_insights(self, client: AsyncClient):
        """Test getting LLM insights for CLO."""
        response = await client.get(
            "/api/v1/analysis/insights/clo/1",
            params={"offering_id": 1},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "insights" in data
        assert "recommendations" in data

    @pytest.mark.asyncio
    async def test_get_improvement_suggestions(self, client: AsyncClient):
        """Test getting improvement suggestions."""
        response = await client.post(
            "/api/v1/analysis/improvements",
            json={
                "target_type": "plo",
                "target_id": 1,
                "current_attainment": 0.65,
                "target_attainment": 0.70,
            },
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "suggestions" in data

    @pytest.mark.asyncio
    async def test_get_comprehensive_analysis(self, client: AsyncClient):
        """Test comprehensive analysis combining multiple data sources."""
        response = await client.post(
            "/api/v1/analysis/comprehensive",
            json={
                "program_id": 1,
                "semester_id": 1,
                "include_trends": True,
                "include_recommendations": True,
            },
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "plo_summary" in data
        assert "overall_attainment" in data


# =============================================================================
# Analysis Task Tests
# =============================================================================

class TestAnalysisTasks:
    """Tests for async analysis task management."""

    @pytest.mark.asyncio
    async def test_submit_analysis_task(self, client: AsyncClient):
        """Test submitting an analysis task."""
        response = await client.post(
            "/api/v1/analysis/tasks",
            json={
                "analysis_type": "comprehensive",
                "parameters": {
                    "program_id": 1,
                    "semester_id": 1,
                },
            },
        )

        assert response.status_code == status.HTTP_202_ACCEPTED
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "pending"

    @pytest.mark.asyncio
    async def test_get_task_status(self, client: AsyncClient):
        """Test getting analysis task status."""
        # Submit a task first
        submit_response = await client.post(
            "/api/v1/analysis/tasks",
            json={
                "analysis_type": "clo_attainment",
                "parameters": {"offering_id": 1},
            },
        )

        task_id = submit_response.json()["task_id"]

        # Get status
        response = await client.get(f"/api/v1/analysis/tasks/{task_id}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "status" in data
        assert data["status"] in ["pending", "processing", "completed", "failed"]

    @pytest.mark.asyncio
    async def test_list_user_tasks(self, client: AsyncClient):
        """Test listing user's analysis tasks."""
        response = await client.get("/api/v1/analysis/tasks")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)


# =============================================================================
# Export Tests
# =============================================================================

class TestAnalysisExport:
    """Tests for analysis data export functionality."""

    @pytest.mark.asyncio
    async def test_export_analysis_json(self, client: AsyncClient):
        """Test exporting analysis data as JSON."""
        response = await client.get(
            "/api/v1/analysis/export",
            params={
                "program_id": 1,
                "semester_id": 1,
                "format": "json",
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.headers["content-type"] == "application/json"

    @pytest.mark.asyncio
    async def test_export_analysis_csv(self, client: AsyncClient):
        """Test exporting analysis data as CSV."""
        response = await client.get(
            "/api/v1/analysis/export",
            params={
                "program_id": 1,
                "semester_id": 1,
                "format": "csv",
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert "text/csv" in response.headers["content-type"]


# =============================================================================
# Error Handling Tests
# =============================================================================

class TestAnalysisErrorHandling:
    """Tests for analysis API error handling."""

    @pytest.mark.asyncio
    async def test_invalid_method_parameter(self, client: AsyncClient):
        """Test handling of invalid calculation method."""
        response = await client.get(
            "/api/v1/analysis/clo/1",
            params={"offering_id": 1, "method": "invalid_method"},
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_missing_required_parameters(self, client: AsyncClient):
        """Test handling of missing required parameters."""
        response = await client.get("/api/v1/analysis/plo/1")
        # Missing program_id and semester_id

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_invalid_id_format(self, client: AsyncClient):
        """Test handling of invalid ID format."""
        response = await client.get(
            "/api/v1/analysis/clo/invalid",
            params={"offering_id": 1},
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
