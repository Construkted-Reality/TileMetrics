"""Tests for tile_content_loader module."""

import struct
import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tile_content_loader import (
    extract_gltf_from_b3dm,
    load_tile_content,
    parse_b3dm_header,
)


def test_parse_b3dm_header_valid():
    """Test parsing valid b3dm header."""
    header = struct.pack(
        "<4sIIIIII",
        b"b3dm",  # magic
        1,  # version
        1000,  # byteLength
        100,  # featureTableJSONByteLength
        200,  # featureTableBinaryByteLength
        50,  # batchTableJSONByteLength
        0,  # batchTableBinaryByteLength
    )

    version, byte_length, ft_json_len, ft_bin_len = parse_b3dm_header(header)
    assert version == 1
    assert byte_length == 1000
    assert ft_json_len == 100
    assert ft_bin_len == 200


def test_parse_b3dm_header_invalid_magic():
    """Test error handling for invalid magic header."""
    header = struct.pack("<4sIIIIII", b"xxxx", 1, 1000, 0, 0, 0, 0)

    with pytest.raises(ValueError, match="Invalid b3dm magic header"):
        parse_b3dm_header(header)


def test_parse_b3dm_header_too_short():
    """Test error handling for truncated header."""
    header = b"b3dm"  # Only 4 bytes instead of 28

    with pytest.raises(ValueError, match="too short"):
        parse_b3dm_header(header)


def test_extract_gltf_from_b3dm():
    """Test extracting glTF data from b3dm."""
    gltf_data = b"GLB_DATA_HERE" + b"\x00" * 100

    # Build b3dm with minimal header
    header = struct.pack(
        "<4sIIIIII",
        b"b3dm",
        1,
        28 + len(gltf_data),  # total length
        0,
        0,
        0,
        0,  # no feature/batch tables
    )
    b3dm_data = header + gltf_data

    extracted = extract_gltf_from_b3dm(b3dm_data)
    assert extracted.startswith(b"GLB_DATA_HERE")
    assert len(extracted) == len(gltf_data)


def test_extract_gltf_with_feature_table():
    """Test extracting glTF when feature table is present."""
    feature_json = b'{"BATCH_LENGTH":10}'
    feature_json_padded = feature_json + b" " * (32 - len(feature_json))
    feature_binary = b"\x00" * 40
    gltf_data = b"GLB" + b"\x00" * 50

    header = struct.pack(
        "<4sIIIIII",
        b"b3dm",
        1,
        28 + len(feature_json_padded) + len(feature_binary) + len(gltf_data),
        len(feature_json_padded),
        len(feature_binary),
        0,
        0,
    )
    b3dm_data = header + feature_json_padded + feature_binary + gltf_data

    extracted = extract_gltf_from_b3dm(b3dm_data)
    assert extracted == gltf_data


def test_load_file_not_found(tmp_path):
    """Test error handling for missing file."""
    with pytest.raises(FileNotFoundError):
        load_tile_content("missing.glb", tmp_path)


def test_load_unsupported_format(tmp_path):
    """Test error handling for unsupported file format."""
    bad_file = tmp_path / "test.txt"
    bad_file.write_text("not a 3d file")

    with pytest.raises(ValueError, match="Unsupported format"):
        load_tile_content("test.txt", tmp_path)
