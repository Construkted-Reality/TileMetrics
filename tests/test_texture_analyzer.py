"""Tests for texture_analyzer module."""

import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from texture_analyzer import TextureInfo, calculate_total_texture_resolution


def test_texture_info_creation():
    """Test TextureInfo creation."""
    info = TextureInfo(
        index=0,
        width=512,
        height=512,
        total_pixels=262144,
        format="PNG",
        source="embedded",
    )
    assert info.width == 512
    assert info.height == 512
    assert info.total_pixels == 512 * 512


def test_calculate_total_single_texture():
    """Test total resolution with single texture."""
    textures = [TextureInfo(0, 512, 512, 262144, "PNG", "embedded")]

    total = calculate_total_texture_resolution(textures)
    assert total == 262144


def test_calculate_total_multiple_textures():
    """Test total resolution with multiple textures."""
    textures = [
        TextureInfo(0, 512, 512, 262144, "PNG", "embedded"),
        TextureInfo(1, 1024, 1024, 1048576, "PNG", "embedded"),
    ]

    total = calculate_total_texture_resolution(textures)
    assert total == 262144 + 1048576


def test_calculate_total_no_textures():
    """Test with no textures."""
    total = calculate_total_texture_resolution([])
    assert total == 0
