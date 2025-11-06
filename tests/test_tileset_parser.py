"""Tests for tileset_parser module."""

import json
import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from tileset_parser import (
    TileInfo,
    filter_highest_lod_tiles,
    parse_tileset_json,
    traverse_tile_tree,
)


def test_tile_info_creation():
    """Test TileInfo can be created with required fields."""
    tile = TileInfo(
        content_uri="tile.b3dm",
        geometric_error=0.5,
        is_leaf=True,
        bounding_volume={"box": [0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0, 10]},
    )
    assert tile.content_uri == "tile.b3dm"
    assert tile.geometric_error == 0.5
    assert tile.is_leaf is True
    assert tile.transform is None


def test_tile_info_with_transform():
    """Test TileInfo with transform matrix."""
    transform = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 10, 20, 30, 1]
    tile = TileInfo(
        content_uri="tile.b3dm",
        geometric_error=1.0,
        is_leaf=False,
        bounding_volume={},
        transform=transform,
    )
    assert len(tile.transform) == 16
    assert tile.transform[12] == 10  # Translation X


def test_parse_tileset_json_success(tmp_path):
    """Test parsing valid tileset.json."""
    tileset_data = {
        "asset": {"version": "1.0"},
        "geometricError": 100,
        "root": {
            "boundingVolume": {"region": [0, 0, 1, 1, 0, 100]},
            "geometricError": 50,
            "content": {"uri": "tile.b3dm"},
        },
    }
    tileset_file = tmp_path / "tileset.json"
    tileset_file.write_text(json.dumps(tileset_data))

    result = parse_tileset_json(str(tileset_file))
    assert result["asset"]["version"] == "1.0"
    assert result["geometricError"] == 100
    assert "root" in result


def test_parse_tileset_json_file_not_found():
    """Test error handling for missing file."""
    with pytest.raises(FileNotFoundError):
        parse_tileset_json("nonexistent.json")


def test_parse_tileset_json_invalid_json(tmp_path):
    """Test error handling for invalid JSON."""
    tileset_file = tmp_path / "invalid.json"
    tileset_file.write_text("{invalid json}")

    with pytest.raises(json.JSONDecodeError):
        parse_tileset_json(str(tileset_file))


def test_traverse_single_tile():
    """Test traversing a single leaf tile."""
    tile_node = {
        "boundingVolume": {"box": [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1]},
        "geometricError": 0.5,
        "content": {"uri": "tile.b3dm"},
    }

    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 1
    assert tiles[0].content_uri == "tile.b3dm"
    assert tiles[0].geometric_error == 0.5
    assert tiles[0].is_leaf is True


def test_traverse_tile_with_children():
    """Test traversing tile with child tiles."""
    tile_node = {
        "boundingVolume": {"box": [0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0, 10]},
        "geometricError": 10.0,
        "content": {"uri": "parent.b3dm"},
        "children": [
            {
                "boundingVolume": {"box": [0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 5]},
                "geometricError": 1.0,
                "content": {"uri": "child1.b3dm"},
            },
            {
                "boundingVolume": {"box": [5, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 5]},
                "geometricError": 1.0,
                "content": {"uri": "child2.b3dm"},
            },
        ],
    }

    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 3
    assert tiles[0].is_leaf is False
    assert tiles[1].is_leaf is True
    assert tiles[2].is_leaf is True


def test_traverse_tile_with_transform():
    """Test that transforms are accumulated through hierarchy."""
    tile_node = {
        "boundingVolume": {"box": [0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0, 10]},
        "geometricError": 10.0,
        "transform": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 10, 0, 0, 1],
        "content": {"uri": "parent.b3dm"},
        "children": [
            {
                "boundingVolume": {"box": [0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 5]},
                "geometricError": 1.0,
                "transform": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 5, 0, 0, 1],
                "content": {"uri": "child.b3dm"},
            }
        ],
    }

    tiles = traverse_tile_tree(tile_node)
    # Child should have combined transform
    assert tiles[1].transform is not None
    assert abs(tiles[1].transform[12] - 15) < 0.001  # 10 + 5 translation X


def test_traverse_tile_without_content():
    """Test handling tiles without content (interior nodes)."""
    tile_node = {
        "boundingVolume": {"box": [0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0, 10]},
        "geometricError": 10.0,
        "children": [
            {
                "boundingVolume": {"box": [0, 0, 0, 5, 0, 0, 0, 5, 0, 0, 0, 5]},
                "geometricError": 1.0,
                "content": {"uri": "child.b3dm"},
            }
        ],
    }

    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 1  # Only child with content


def test_filter_leaf_tiles():
    """Test filtering to only leaf tiles."""
    tiles = [
        TileInfo("parent.b3dm", 10.0, False, {}),
        TileInfo("child1.b3dm", 1.0, True, {}),
        TileInfo("child2.b3dm", 1.0, True, {}),
    ]

    highest_lod = filter_highest_lod_tiles(tiles)
    assert len(highest_lod) == 2
    assert all(t.is_leaf for t in highest_lod)


def test_filter_by_geometric_error():
    """Test filtering by geometric error threshold."""
    tiles = [
        TileInfo("tile1.b3dm", 0.1, True, {}),
        TileInfo("tile2.b3dm", 0.5, True, {}),
        TileInfo("tile3.b3dm", 1.0, True, {}),
    ]

    highest_lod = filter_highest_lod_tiles(tiles, geometric_error_threshold=0.6)
    assert len(highest_lod) == 2
    assert all(t.geometric_error <= 0.6 for t in highest_lod)


def test_filter_empty_list():
    """Test filtering empty tile list."""
    highest_lod = filter_highest_lod_tiles([])
    assert len(highest_lod) == 0
