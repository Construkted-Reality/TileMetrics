"""Tileset parser for 3D Tiles format."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

import numpy as np


@dataclass
class TileInfo:
    """Information about a single tile in the tileset."""

    content_uri: str
    geometric_error: float
    is_leaf: bool
    bounding_volume: dict
    transform: Optional[List[float]] = None  # 4x4 matrix as 16-element list


def parse_tileset_json(tileset_path: str) -> dict:
    """
    Load and parse a tileset.json file.

    Args:
        tileset_path: Path to tileset.json file

    Returns:
        Dictionary containing parsed tileset data

    Raises:
        FileNotFoundError: If tileset file doesn't exist
        json.JSONDecodeError: If file is not valid JSON
    """
    tileset_file = Path(tileset_path)

    if not tileset_file.exists():
        raise FileNotFoundError(f"Tileset file not found: {tileset_path}")

    with open(tileset_file, "r", encoding="utf-8") as f:
        tileset_data = json.load(f)

    return tileset_data


def _multiply_transforms(parent: List[float], child: List[float]) -> List[float]:
    """
    Multiply two 4x4 transformation matrices.

    Args:
        parent: Parent transform as 16-element list (column-major)
        child: Child transform as 16-element list (column-major)

    Returns:
        Combined transform as 16-element list
    """
    # Convert to numpy arrays and reshape to 4x4 matrices
    parent_mat = np.array(parent, dtype=np.float64).reshape(4, 4, order="F")
    child_mat = np.array(child, dtype=np.float64).reshape(4, 4, order="F")

    # Matrix multiplication
    result_mat = parent_mat @ child_mat

    # Convert back to list in column-major order
    return result_mat.flatten(order="F").tolist()


def traverse_tile_tree(
    tile_node: dict,
    parent_transform: Optional[List[float]] = None,
    base_path: Optional[Path] = None,
) -> List[TileInfo]:
    """
    Recursively traverse tile tree and collect tile information.

    Args:
        tile_node: Dictionary representing a tile node from tileset
        parent_transform: Transform matrix from parent tile (16 floats)
        base_path: Base directory path for resolving relative URIs

    Returns:
        List of TileInfo objects for all tiles in tree
    """
    tiles = []

    # Get current tile's transform
    current_transform = parent_transform
    if "transform" in tile_node:
        tile_transform = tile_node["transform"]
        if parent_transform is not None:
            # Combine with parent transform
            current_transform = _multiply_transforms(parent_transform, tile_transform)
        else:
            current_transform = tile_transform

    # Check if this tile has content
    has_content = "content" in tile_node
    has_children = "children" in tile_node and len(tile_node["children"]) > 0

    if has_content:
        content = tile_node["content"]
        content_uri = content.get("uri", content.get("url", ""))

        if content_uri:  # Only add if there's a valid URI
            tile_info = TileInfo(
                content_uri=content_uri,
                geometric_error=tile_node.get("geometricError", 0.0),
                is_leaf=not has_children,
                bounding_volume=tile_node.get("boundingVolume", {}),
                transform=current_transform,
            )
            tiles.append(tile_info)

    # Recursively process children
    if has_children:
        for child in tile_node["children"]:
            child_tiles = traverse_tile_tree(child, current_transform, base_path)
            tiles.extend(child_tiles)

    return tiles


def filter_highest_lod_tiles(
    tiles: List[TileInfo], geometric_error_threshold: Optional[float] = None
) -> List[TileInfo]:
    """
    Filter tiles to get only highest LOD (leaf nodes with lowest geometric error).

    Args:
        tiles: List of all tiles from tileset
        geometric_error_threshold: Optional maximum geometric error to include

    Returns:
        List of TileInfo objects representing highest LOD tiles
    """
    # First filter to leaf nodes only
    leaf_tiles = [tile for tile in tiles if tile.is_leaf]

    # Apply geometric error threshold if specified
    if geometric_error_threshold is not None:
        leaf_tiles = [
            tile
            for tile in leaf_tiles
            if tile.geometric_error <= geometric_error_threshold
        ]

    return leaf_tiles
