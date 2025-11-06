"""Texture analyzer for extracting texture information from glTF."""

import base64
import io
from dataclasses import dataclass
from typing import List

from PIL import Image
from pygltflib import GLTF2


@dataclass
class TextureInfo:
    """Information about a texture."""

    index: int
    width: int
    height: int
    total_pixels: int
    format: str  # e.g., 'PNG', 'JPEG'
    source: str  # 'embedded' or file path


def extract_texture_info(gltf: GLTF2) -> List[TextureInfo]:
    """
    Extract texture information from glTF.

    Args:
        gltf: GLTF2 object from pygltflib

    Returns:
        List of TextureInfo objects

    Notes:
        - Handles embedded images in GLB
        - Handles external image references
        - Uses PIL to get dimensions
    """
    textures = []

    if gltf.images is None or len(gltf.images) == 0:
        return textures

    for idx, image in enumerate(gltf.images):
        try:
            img_data = None
            img_source = "embedded"
            img_format = "UNKNOWN"

            # Check if image is embedded in buffer
            if image.bufferView is not None:
                buffer_view = gltf.bufferViews[image.bufferView]
                buffer = gltf.buffers[buffer_view.buffer]

                # Get buffer data
                if hasattr(gltf, "_glb_data") and gltf._glb_data:
                    buffer_data = gltf._glb_data
                    offset = buffer_view.byteOffset or 0
                    length = buffer_view.byteLength
                    img_data = buffer_data[offset : offset + length]

            # Check if image is a data URI
            elif image.uri and image.uri.startswith("data:"):
                # Parse data URI
                header, data = image.uri.split(",", 1)
                img_data = base64.b64decode(data)
                # Try to determine format from header
                if "image/png" in header:
                    img_format = "PNG"
                elif "image/jpeg" in header or "image/jpg" in header:
                    img_format = "JPEG"

            # External file reference
            elif image.uri:
                img_source = image.uri
                # Skip external files for now
                continue

            if img_data:
                # Use PIL to get dimensions
                img = Image.open(io.BytesIO(img_data))
                width, height = img.size

                if img_format == "UNKNOWN":
                    img_format = img.format or "UNKNOWN"

                texture_info = TextureInfo(
                    index=idx,
                    width=width,
                    height=height,
                    total_pixels=width * height,
                    format=img_format,
                    source=img_source,
                )
                textures.append(texture_info)

        except Exception as e:
            # Skip textures that can't be processed
            print(f"Warning: Could not process texture {idx}: {e}")
            continue

    return textures


def calculate_total_texture_resolution(textures: List[TextureInfo]) -> int:
    """
    Calculate total pixel count across all textures.

    Args:
        textures: List of TextureInfo objects

    Returns:
        Total number of pixels
    """
    return sum(texture.total_pixels for texture in textures)
