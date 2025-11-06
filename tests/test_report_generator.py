"""Tests for report_generator module."""

import json
import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from geometry_analyzer import TrianglePixelData
from report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_text_report,
)
from statistics_calculator import PixelSizeStatistics
from texture_analyzer import TextureInfo


def test_generate_text_report():
    """Test text report generation."""
    textures = [TextureInfo(0, 512, 512, 262144, "PNG", "embedded")]
    stats = PixelSizeStatistics(
        mean=0.01,
        median=0.009,
        std_dev=0.002,
        min=0.005,
        max=0.02,
        percentile_10=0.007,
        percentile_25=0.008,
        percentile_75=0.012,
        percentile_90=0.015,
        total_triangles=1000,
        triangles_with_uvs=950,
        histogram_bins=[],
        histogram_counts=[],
    )

    report = generate_text_report(1000, textures, stats)
    assert "Polygon Count" in report or "POLYGON COUNT" in report
    assert "1000" in report or "1,000" in report
    assert "512" in report
    assert "0.01" in report


def test_generate_json_report():
    """Test JSON report generation."""
    textures = [TextureInfo(0, 512, 512, 262144, "PNG", "embedded")]
    stats = PixelSizeStatistics(
        mean=0.01,
        median=0.009,
        std_dev=0.002,
        min=0.005,
        max=0.02,
        percentile_10=0.007,
        percentile_25=0.008,
        percentile_75=0.012,
        percentile_90=0.015,
        total_triangles=1000,
        triangles_with_uvs=950,
        histogram_bins=[],
        histogram_counts=[],
    )

    report = generate_json_report(1000, textures, stats)
    data = json.loads(report)
    assert data["polygon_count"] == 1000
    assert "textures" in data
    assert "pixel_size_statistics" in data


def test_generate_csv_report():
    """Test CSV report generation."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0),
        TrianglePixelData(2.0, 0.2, 512, 512, 0.015, 66.67),
    ]

    csv_text = generate_csv_report(triangle_data)
    lines = csv_text.strip().split("\n")
    assert len(lines) == 3  # Header + 2 rows
    assert "world_area" in lines[0]
    assert "pixel_size" in lines[0]
