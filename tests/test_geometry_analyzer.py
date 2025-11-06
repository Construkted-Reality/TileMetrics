"""Tests for geometry_analyzer module."""

import sys
from pathlib import Path

import numpy as np
import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from geometry_analyzer import (
    MeshData,
    TrianglePixelData,
    calculate_pixel_size_per_triangle,
    calculate_triangle_area_2d,
    calculate_triangle_area_3d,
    count_polygons,
)


def test_mesh_data_creation():
    """Test MeshData creation with required fields."""
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)

    mesh = MeshData(positions=positions, indices=indices)
    assert mesh.positions.shape == (3, 3)
    assert mesh.indices.shape == (1, 3)
    assert mesh.uvs is None


def test_mesh_data_with_uvs():
    """Test MeshData with UV coordinates."""
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)
    uvs = np.array([[0, 0], [1, 0], [0, 1]], dtype=np.float32)

    mesh = MeshData(positions=positions, indices=indices, uvs=uvs)
    assert mesh.uvs.shape == (3, 2)


def test_calculate_triangle_area_unit_triangle():
    """Test area of right triangle with unit sides."""
    v0 = np.array([0.0, 0.0, 0.0])
    v1 = np.array([1.0, 0.0, 0.0])
    v2 = np.array([0.0, 1.0, 0.0])

    area = calculate_triangle_area_3d(v0, v1, v2)
    assert np.isclose(area, 0.5)


def test_calculate_triangle_area_3d_space():
    """Test area of triangle in 3D space."""
    v0 = np.array([0.0, 0.0, 0.0])
    v1 = np.array([1.0, 0.0, 0.0])
    v2 = np.array([0.0, 0.0, 1.0])

    area = calculate_triangle_area_3d(v0, v1, v2)
    assert np.isclose(area, 0.5)


def test_calculate_triangle_area_degenerate():
    """Test degenerate triangle (zero area)."""
    v0 = np.array([0.0, 0.0, 0.0])
    v1 = np.array([1.0, 0.0, 0.0])
    v2 = np.array([2.0, 0.0, 0.0])  # Collinear

    area = calculate_triangle_area_3d(v0, v1, v2)
    assert np.isclose(area, 0.0, atol=1e-10)


def test_calculate_triangle_area_scaled():
    """Test area scales with vertex positions."""
    v0 = np.array([0.0, 0.0, 0.0])
    v1 = np.array([2.0, 0.0, 0.0])
    v2 = np.array([0.0, 2.0, 0.0])

    area = calculate_triangle_area_3d(v0, v1, v2)
    assert np.isclose(area, 2.0)  # 4x the unit triangle


def test_calculate_triangle_area_2d_unit():
    """Test area of unit right triangle in UV space."""
    uv0 = np.array([0.0, 0.0])
    uv1 = np.array([1.0, 0.0])
    uv2 = np.array([0.0, 1.0])

    area = calculate_triangle_area_2d(uv0, uv1, uv2)
    assert np.isclose(area, 0.5)


def test_calculate_triangle_area_2d_small():
    """Test area of small triangle in UV space."""
    uv0 = np.array([0.0, 0.0])
    uv1 = np.array([0.1, 0.0])
    uv2 = np.array([0.0, 0.1])

    area = calculate_triangle_area_2d(uv0, uv1, uv2)
    assert np.isclose(area, 0.005)


def test_calculate_triangle_area_2d_degenerate():
    """Test degenerate triangle in UV space."""
    uv0 = np.array([0.5, 0.5])
    uv1 = np.array([0.5, 0.5])
    uv2 = np.array([0.5, 0.5])

    area = calculate_triangle_area_2d(uv0, uv1, uv2)
    assert np.isclose(area, 0.0, atol=1e-10)


def test_calculate_triangle_area_2d_negative():
    """Test that area is always positive (absolute value)."""
    uv0 = np.array([0.0, 0.0])
    uv1 = np.array([0.0, 1.0])  # Reversed winding
    uv2 = np.array([1.0, 0.0])

    area = calculate_triangle_area_2d(uv0, uv1, uv2)
    assert area >= 0.0


def test_count_polygons_single_mesh():
    """Test counting polygons in single mesh."""
    positions = np.zeros((6, 3))
    indices = np.array([[0, 1, 2], [3, 4, 5]])
    mesh = MeshData(positions=positions, indices=indices)

    count = count_polygons([mesh])
    assert count == 2


def test_count_polygons_multiple_meshes():
    """Test counting polygons across multiple meshes."""
    mesh1 = MeshData(np.zeros((3, 3)), np.array([[0, 1, 2]]))
    mesh2 = MeshData(np.zeros((6, 3)), np.array([[0, 1, 2], [3, 4, 5]]))

    count = count_polygons([mesh1, mesh2])
    assert count == 3


def test_count_polygons_empty():
    """Test counting with no meshes."""
    count = count_polygons([])
    assert count == 0


def test_calculate_pixel_size_simple():
    """Test pixel size calculation for simple case."""
    # 1m x 1m triangle in world space
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)
    # Takes up 0.25 of UV space (half of 0.5 x 0.5 square)
    uvs = np.array([[0, 0], [0.5, 0], [0, 0.5]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)

    # 512x512 texture
    results = calculate_pixel_size_per_triangle(mesh, 512, 512)

    assert len(results) == 1
    assert np.isclose(results[0].world_area, 0.5)
    assert results[0].pixel_size > 0


def test_calculate_pixel_size_with_transform():
    """Test pixel size with scale transform."""
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)
    uvs = np.array([[0, 0], [1, 0], [0, 1]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)

    # 2x scale transform (column-major)
    transform = np.array(
        [2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 0, 1], dtype=np.float32
    )

    results = calculate_pixel_size_per_triangle(mesh, 256, 256, transform)

    # Area should be 4x larger (2x scale squared)
    assert np.isclose(results[0].world_area, 2.0)


def test_calculate_pixel_size_no_uvs():
    """Test handling mesh without UVs."""
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)
    mesh = MeshData(positions, indices, uvs=None)

    results = calculate_pixel_size_per_triangle(mesh, 256, 256)
    assert len(results) == 0


def test_calculate_pixel_size_degenerate_triangle():
    """Test skipping degenerate triangles."""
    positions = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]], dtype=np.float32)
    indices = np.array([[0, 1, 2]], dtype=np.uint32)
    uvs = np.array([[0, 0], [1, 0], [0, 1]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)

    results = calculate_pixel_size_per_triangle(mesh, 256, 256)
    assert len(results) == 0  # Should skip zero-area triangle
