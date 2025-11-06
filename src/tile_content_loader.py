"""Tile content loader for b3dm and glTF files."""

import struct
from pathlib import Path
from typing import Tuple

from pygltflib import GLTF2


def parse_b3dm_header(b3dm_data: bytes) -> Tuple[int, int, int, int]:
    """
    Parse b3dm file header.

    Args:
        b3dm_data: Raw bytes of b3dm file

    Returns:
        Tuple of (version, byte_length, feature_table_json_length, feature_table_binary_length)

    Raises:
        ValueError: If magic header is not 'b3dm' or data is too short
    """
    if len(b3dm_data) < 28:
        raise ValueError(
            f"b3dm data too short: {len(b3dm_data)} bytes, expected at least 28"
        )

    # Parse header (28 bytes total)
    # Format: magic(4), version(4), byteLength(4), featureTableJSON(4),
    #         featureTableBinary(4), batchTableJSON(4), batchTableBinary(4)
    header_format = "<4sIIIIII"
    header_data = struct.unpack(header_format, b3dm_data[:28])

    magic = header_data[0]
    if magic != b"b3dm":
        raise ValueError(f"Invalid b3dm magic header: {magic}, expected b'b3dm'")

    version = header_data[1]
    byte_length = header_data[2]
    feature_table_json_length = header_data[3]
    feature_table_binary_length = header_data[4]

    return version, byte_length, feature_table_json_length, feature_table_binary_length


def extract_gltf_from_b3dm(b3dm_data: bytes) -> bytes:
    """
    Extract glTF/GLB data from b3dm file.

    Args:
        b3dm_data: Raw bytes of b3dm file

    Returns:
        Raw bytes of embedded glTF/GLB data

    Raises:
        ValueError: If b3dm format is invalid
    """
    version, byte_length, ft_json_len, ft_bin_len = parse_b3dm_header(b3dm_data)

    # Parse batch table lengths (they're in the header after feature table lengths)
    header_format = "<4sIIIIII"
    header_data = struct.unpack(header_format, b3dm_data[:28])
    bt_json_len = header_data[5]
    bt_bin_len = header_data[6]

    # Calculate offset to glTF data
    # Header (28) + Feature Table JSON + Feature Table Binary + Batch Table JSON + Batch Table Binary
    gltf_offset = 28 + ft_json_len + ft_bin_len + bt_json_len + bt_bin_len

    if gltf_offset >= len(b3dm_data):
        raise ValueError(
            f"Invalid b3dm: glTF offset {gltf_offset} exceeds data length {len(b3dm_data)}"
        )

    # Extract glTF data
    gltf_data = b3dm_data[gltf_offset:]

    return gltf_data


def load_tile_content(content_uri: str, base_path: Path) -> GLTF2:
    """
    Load tile content and return glTF object.

    Args:
        content_uri: URI of tile content file (relative or absolute)
        base_path: Base directory for resolving relative paths

    Returns:
        GLTF2 object from pygltflib

    Raises:
        FileNotFoundError: If content file doesn't exist
        ValueError: If file format is unsupported
    """
    # Resolve full path
    content_path = Path(content_uri)
    if not content_path.is_absolute():
        content_path = base_path / content_uri

    if not content_path.exists():
        raise FileNotFoundError(f"Tile content file not found: {content_path}")

    # Get file extension
    ext = content_path.suffix.lower()

    if ext == ".b3dm":
        # Load b3dm and extract glTF
        with open(content_path, "rb") as f:
            b3dm_data = f.read()

        gltf_data = extract_gltf_from_b3dm(b3dm_data)

        # Write temporary glb file and load it
        temp_glb = content_path.parent / f"{content_path.stem}_extracted.glb"
        with open(temp_glb, "wb") as f:
            f.write(gltf_data)

        try:
            gltf = GLTF2.load(str(temp_glb))
        finally:
            # Clean up temp file
            if temp_glb.exists():
                temp_glb.unlink()

        return gltf

    elif ext in [".glb", ".gltf"]:
        # Load directly
        return GLTF2.load(str(content_path))

    else:
        raise ValueError(
            f"Unsupported format: {ext}. Supported formats: .b3dm, .glb, .gltf"
        )
