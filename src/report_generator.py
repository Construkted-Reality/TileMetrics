"""Report generator for creating output reports."""

import csv
import io
import json
import sys
from pathlib import Path
from typing import List

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))
from geometry_analyzer import TrianglePixelData
from statistics_calculator import PixelSizeStatistics
from texture_analyzer import TextureInfo


def generate_text_report(
    polygon_count: int,
    texture_info: List[TextureInfo],
    pixel_stats: PixelSizeStatistics,
) -> str:
    """
    Generate human-readable text report.

    Args:
        polygon_count: Total triangle count at highest LOD
        texture_info: List of texture information
        pixel_stats: Pixel size statistics

    Returns:
        Formatted text report as string
    """
    lines = []
    lines.append("=" * 70)
    lines.append("TILEMETRICS ANALYSIS REPORT")
    lines.append("=" * 70)
    lines.append("")

    # Polygon count section
    lines.append("POLYGON COUNT (Highest LOD)")
    lines.append("-" * 70)
    lines.append(f"Total Triangles: {polygon_count:,}")
    lines.append("")

    # Texture resolution section
    lines.append("TEXTURE RESOLUTION")
    lines.append("-" * 70)
    total_pixels = sum(t.total_pixels for t in texture_info)
    lines.append(f"Total Textures: {len(texture_info)}")
    lines.append(f"Total Pixels: {total_pixels:,}")
    lines.append("")

    if texture_info:
        lines.append("Per-Texture Breakdown:")
        for tex in texture_info:
            lines.append(
                f"  Texture {tex.index}: {tex.width}x{tex.height} "
                f"({tex.total_pixels:,} pixels, {tex.format}, {tex.source})"
            )
        lines.append("")

    # Pixel size statistics section
    lines.append("PIXEL SIZE STATISTICS")
    lines.append("-" * 70)
    lines.append(
        f"Triangles Analyzed: {pixel_stats.triangles_with_uvs:,} "
        f"(of {pixel_stats.total_triangles:,} total)"
    )
    lines.append("")
    lines.append(f"Mean Pixel Size:   {pixel_stats.mean:.6f} meters/pixel")
    lines.append(f"Median Pixel Size: {pixel_stats.median:.6f} meters/pixel")
    lines.append(f"Std Deviation:     {pixel_stats.std_dev:.6f}")
    lines.append("")
    lines.append(f"Min:  {pixel_stats.min:.6f} meters/pixel")
    lines.append(f"10%:  {pixel_stats.percentile_10:.6f} meters/pixel")
    lines.append(f"25%:  {pixel_stats.percentile_25:.6f} meters/pixel")
    lines.append(f"50%:  {pixel_stats.median:.6f} meters/pixel")
    lines.append(f"75%:  {pixel_stats.percentile_75:.6f} meters/pixel")
    lines.append(f"90%:  {pixel_stats.percentile_90:.6f} meters/pixel")
    lines.append(f"Max:  {pixel_stats.max:.6f} meters/pixel")
    lines.append("")

    # Texel density (inverse of pixel size)
    if pixel_stats.mean > 0:
        mean_texel_density = 1.0 / (pixel_stats.mean**2)
        lines.append(f"Mean Texel Density: {mean_texel_density:.2f} pixels/m²")
        lines.append("")

    lines.append("=" * 70)

    return "\n".join(lines)


def generate_json_report(
    polygon_count: int,
    texture_info: List[TextureInfo],
    pixel_stats: PixelSizeStatistics,
) -> str:
    """
    Generate JSON format report.

    Args:
        polygon_count: Total triangle count at highest LOD
        texture_info: List of texture information
        pixel_stats: Pixel size statistics

    Returns:
        JSON string
    """
    report_data = {
        "polygon_count": polygon_count,
        "textures": [
            {
                "index": tex.index,
                "width": tex.width,
                "height": tex.height,
                "total_pixels": tex.total_pixels,
                "format": tex.format,
                "source": tex.source,
            }
            for tex in texture_info
        ],
        "total_texture_pixels": sum(t.total_pixels for t in texture_info),
        "pixel_size_statistics": {
            "mean": pixel_stats.mean,
            "median": pixel_stats.median,
            "std_dev": pixel_stats.std_dev,
            "min": pixel_stats.min,
            "max": pixel_stats.max,
            "percentile_10": pixel_stats.percentile_10,
            "percentile_25": pixel_stats.percentile_25,
            "percentile_75": pixel_stats.percentile_75,
            "percentile_90": pixel_stats.percentile_90,
            "total_triangles": pixel_stats.total_triangles,
            "triangles_with_uvs": pixel_stats.triangles_with_uvs,
            "histogram": {
                "bins": pixel_stats.histogram_bins,
                "counts": pixel_stats.histogram_counts,
            },
        },
    }

    return json.dumps(report_data, indent=2)


def generate_csv_report(triangle_data: List[TrianglePixelData]) -> str:
    """
    Generate CSV with per-triangle data.

    Args:
        triangle_data: List of TrianglePixelData

    Returns:
        CSV string with headers
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(
        [
            "triangle_index",
            "world_area",
            "uv_area",
            "texture_width",
            "texture_height",
            "pixel_size",
            "texel_density",
        ]
    )

    # Write data rows
    for idx, data in enumerate(triangle_data):
        writer.writerow(
            [
                idx,
                data.world_area,
                data.uv_area,
                data.texture_width,
                data.texture_height,
                data.pixel_size,
                data.texel_density,
            ]
        )

    return output.getvalue()
