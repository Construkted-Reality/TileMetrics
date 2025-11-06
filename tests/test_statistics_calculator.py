"""Tests for statistics_calculator module."""

import sys
from pathlib import Path

import numpy as np
import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from geometry_analyzer import TrianglePixelData
from statistics_calculator import PixelSizeStatistics, calculate_statistics


def test_pixel_size_statistics_creation():
    """Test PixelSizeStatistics creation."""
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
        histogram_bins=[0.0, 0.01, 0.02],
        histogram_counts=[500, 450],
    )
    assert stats.mean == 0.01
    assert stats.total_triangles == 1000


def test_calculate_statistics_uniform():
    """Test statistics with uniform pixel sizes."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0) for _ in range(100)
    ]

    stats = calculate_statistics(triangle_data)
    assert np.isclose(stats.mean, 0.01, atol=1e-6)
    assert np.isclose(stats.std_dev, 0.0, atol=1e-6)
    assert stats.total_triangles == 100


def test_calculate_statistics_varied():
    """Test statistics with varied pixel sizes."""
    pixel_sizes = np.linspace(0.001, 0.1, 100)
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, float(ps), 1.0 / ps) for ps in pixel_sizes
    ]

    stats = calculate_statistics(triangle_data)
    assert stats.min < stats.percentile_10 < stats.percentile_25
    assert stats.percentile_25 < stats.median < stats.percentile_75
    assert stats.percentile_75 < stats.percentile_90 < stats.max


def test_calculate_statistics_histogram():
    """Test histogram generation."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0) for _ in range(50)
    ]

    stats = calculate_statistics(triangle_data, num_histogram_bins=10)
    assert len(stats.histogram_bins) == 11  # n_bins + 1 edges
    assert len(stats.histogram_counts) == 10
    assert sum(stats.histogram_counts) == 50


def test_calculate_statistics_empty():
    """Test with empty data."""
    stats = calculate_statistics([])
    assert stats.mean == 0.0
    assert stats.total_triangles == 0
