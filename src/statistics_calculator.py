"""Statistics calculator for pixel size analysis."""

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

import numpy as np

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from geometry_analyzer import TrianglePixelData


@dataclass
class PixelSizeStatistics:
    """Statistical summary of pixel sizes."""

    mean: float
    median: float
    std_dev: float
    min: float
    max: float
    percentile_10: float
    percentile_25: float
    percentile_75: float
    percentile_90: float
    total_triangles: int
    triangles_with_uvs: int
    histogram_bins: List[float]
    histogram_counts: List[int]


def calculate_statistics(
    triangle_data: List[TrianglePixelData], num_histogram_bins: int = 20
) -> PixelSizeStatistics:
    """
    Calculate statistical summary of pixel sizes.

    Args:
        triangle_data: List of TrianglePixelData from all triangles
        num_histogram_bins: Number of bins for histogram

    Returns:
        PixelSizeStatistics object

    Notes:
        - Statistics are weighted by triangle world area
        - Histogram uses log scale for better distribution visualization
    """
    if not triangle_data:
        # Return empty statistics
        return PixelSizeStatistics(
            mean=0.0,
            median=0.0,
            std_dev=0.0,
            min=0.0,
            max=0.0,
            percentile_10=0.0,
            percentile_25=0.0,
            percentile_75=0.0,
            percentile_90=0.0,
            total_triangles=0,
            triangles_with_uvs=0,
            histogram_bins=[],
            histogram_counts=[],
        )

    # Extract pixel sizes and weights (world areas)
    pixel_sizes = np.array([t.pixel_size for t in triangle_data])
    world_areas = np.array([t.world_area for t in triangle_data])

    # Calculate area-weighted statistics
    total_area = np.sum(world_areas)

    # Weighted mean
    mean = np.sum(pixel_sizes * world_areas) / total_area

    # Weighted standard deviation
    variance = np.sum(world_areas * (pixel_sizes - mean) ** 2) / total_area
    std_dev = np.sqrt(variance)

    # For percentiles, we need to sort and use cumulative weights
    sorted_indices = np.argsort(pixel_sizes)
    sorted_pixel_sizes = pixel_sizes[sorted_indices]
    sorted_areas = world_areas[sorted_indices]
    cumulative_areas = np.cumsum(sorted_areas)
    cumulative_areas_normalized = cumulative_areas / total_area

    # Find percentiles using interpolation
    def find_percentile(p):
        idx = np.searchsorted(cumulative_areas_normalized, p / 100.0)
        if idx >= len(sorted_pixel_sizes):
            return sorted_pixel_sizes[-1]
        return sorted_pixel_sizes[idx]

    median = find_percentile(50)
    percentile_10 = find_percentile(10)
    percentile_25 = find_percentile(25)
    percentile_75 = find_percentile(75)
    percentile_90 = find_percentile(90)

    # Min and max
    min_val = float(np.min(pixel_sizes))
    max_val = float(np.max(pixel_sizes))

    # Create histogram
    # Use logarithmic bins if range is large
    if max_val / min_val > 100:
        # Log scale bins
        log_min = np.log10(min_val)
        log_max = np.log10(max_val)
        bins = np.logspace(log_min, log_max, num_histogram_bins + 1)
    else:
        # Linear bins
        bins = np.linspace(min_val, max_val, num_histogram_bins + 1)

    counts, _ = np.histogram(pixel_sizes, bins=bins)

    return PixelSizeStatistics(
        mean=float(mean),
        median=float(median),
        std_dev=float(std_dev),
        min=min_val,
        max=max_val,
        percentile_10=float(percentile_10),
        percentile_25=float(percentile_25),
        percentile_75=float(percentile_75),
        percentile_90=float(percentile_90),
        total_triangles=len(triangle_data),
        triangles_with_uvs=len(triangle_data),
        histogram_bins=bins.tolist(),
        histogram_counts=counts.tolist(),
    )
