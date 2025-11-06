# AI Agent Implementation Plan: 3D Tileset Analysis Tool

## Project Structure

```
tiled_model_specs/
├── src/
│   ├── __init__.py
│   ├── tileset_parser.py       # Phase 1
│   ├── tile_content_loader.py  # Phase 2.1
│   ├── geometry_analyzer.py    # Phase 2.2, 3.1, 3.2
│   ├── texture_analyzer.py     # Phase 2.3
│   ├── statistics_calculator.py # Phase 3.3
│   └── report_generator.py     # Phase 4
├── tests/
│   ├── __init__.py
│   ├── test_tileset_parser.py
│   ├── test_tile_content_loader.py
│   ├── test_geometry_analyzer.py
│   ├── test_texture_analyzer.py
│   ├── test_statistics_calculator.py
│   └── test_fixtures/
│       ├── simple_tileset.json
│       ├── simple_tile.b3dm
│       └── simple_model.glb
├── analyze_tileset.py          # Main CLI entry point
├── requirements.txt
└── README.md
```

---

## PHASE 1: Tileset Parser (tileset_parser.py)

### Task 1.1: Create TileInfo Data Class
**File**: `src/tileset_parser.py`

**Implement**:
```python
from dataclasses import dataclass
from typing import Optional, List

@dataclass
class TileInfo:
    """Information about a single tile in the tileset."""
    content_uri: str
    geometric_error: float
    is_leaf: bool
    bounding_volume: dict
    transform: Optional[List[float]] = None  # 4x4 matrix as 16-element list
```

**Unit Tests** (`test_tileset_parser.py`):
```python
def test_tile_info_creation():
    """Test TileInfo can be created with required fields."""
    tile = TileInfo(
        content_uri="tile.b3dm",
        geometric_error=0.5,
        is_leaf=True,
        bounding_volume={"box": [0, 0, 0, 10, 0, 0, 0, 10, 0, 0, 0, 10]}
    )
    assert tile.content_uri == "tile.b3dm"
    assert tile.geometric_error == 0.5
    assert tile.is_leaf is True
    assert tile.transform is None

def test_tile_info_with_transform():
    """Test TileInfo with transform matrix."""
    transform = [1,0,0,0, 0,1,0,0, 0,0,1,0, 10,20,30,1]
    tile = TileInfo(
        content_uri="tile.b3dm",
        geometric_error=1.0,
        is_leaf=False,
        bounding_volume={},
        transform=transform
    )
    assert len(tile.transform) == 16
    assert tile.transform[12] == 10  # Translation X
```

---

### Task 1.2: Implement parse_tileset_json Function
**File**: `src/tileset_parser.py`

**Implement**:
```python
import json
from pathlib import Path
from typing import List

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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_parse_tileset_json_success(tmp_path):
    """Test parsing valid tileset.json."""
    tileset_data = {
        "asset": {"version": "1.0"},
        "geometricError": 100,
        "root": {
            "boundingVolume": {"region": [0, 0, 1, 1, 0, 100]},
            "geometricError": 50,
            "content": {"uri": "tile.b3dm"}
        }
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
```

---

### Task 1.3: Implement traverse_tile_tree Function
**File**: `src/tileset_parser.py`

**Implement**:
```python
def traverse_tile_tree(
    tile_node: dict,
    parent_transform: Optional[List[float]] = None,
    base_path: Optional[Path] = None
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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_traverse_single_tile():
    """Test traversing a single leaf tile."""
    tile_node = {
        "boundingVolume": {"box": [0,0,0,1,0,0,0,1,0,0,0,1]},
        "geometricError": 0.5,
        "content": {"uri": "tile.b3dm"}
    }
    
    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 1
    assert tiles[0].content_uri == "tile.b3dm"
    assert tiles[0].geometric_error == 0.5
    assert tiles[0].is_leaf is True

def test_traverse_tile_with_children():
    """Test traversing tile with child tiles."""
    tile_node = {
        "boundingVolume": {"box": [0,0,0,10,0,0,0,10,0,0,0,10]},
        "geometricError": 10.0,
        "content": {"uri": "parent.b3dm"},
        "children": [
            {
                "boundingVolume": {"box": [0,0,0,5,0,0,0,5,0,0,0,5]},
                "geometricError": 1.0,
                "content": {"uri": "child1.b3dm"}
            },
            {
                "boundingVolume": {"box": [5,0,0,5,0,0,0,5,0,0,0,5]},
                "geometricError": 1.0,
                "content": {"uri": "child2.b3dm"}
            }
        ]
    }
    
    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 3
    assert tiles[0].is_leaf is False
    assert tiles[1].is_leaf is True
    assert tiles[2].is_leaf is True

def test_traverse_tile_with_transform():
    """Test that transforms are accumulated through hierarchy."""
    tile_node = {
        "boundingVolume": {"box": [0,0,0,10,0,0,0,10,0,0,0,10]},
        "geometricError": 10.0,
        "transform": [1,0,0,0, 0,1,0,0, 0,0,1,0, 10,0,0,1],
        "content": {"uri": "parent.b3dm"},
        "children": [
            {
                "boundingVolume": {"box": [0,0,0,5,0,0,0,5,0,0,0,5]},
                "geometricError": 1.0,
                "transform": [1,0,0,0, 0,1,0,0, 0,0,1,0, 5,0,0,1],
                "content": {"uri": "child.b3dm"}
            }
        ]
    }
    
    tiles = traverse_tile_tree(tile_node)
    # Child should have combined transform
    assert tiles[1].transform is not None
    assert tiles[1].transform[12] == 15  # 10 + 5 translation X

def test_traverse_tile_without_content():
    """Test handling tiles without content (interior nodes)."""
    tile_node = {
        "boundingVolume": {"box": [0,0,0,10,0,0,0,10,0,0,0,10]},
        "geometricError": 10.0,
        "children": [
            {
                "boundingVolume": {"box": [0,0,0,5,0,0,0,5,0,0,0,5]},
                "geometricError": 1.0,
                "content": {"uri": "child.b3dm"}
            }
        ]
    }
    
    tiles = traverse_tile_tree(tile_node)
    assert len(tiles) == 1  # Only child with content
```

---

### Task 1.4: Implement filter_highest_lod_tiles Function
**File**: `src/tileset_parser.py`

**Implement**:
```python
def filter_highest_lod_tiles(
    tiles: List[TileInfo],
    geometric_error_threshold: Optional[float] = None
) -> List[TileInfo]:
    """
    Filter tiles to get only highest LOD (leaf nodes with lowest geometric error).
    
    Args:
        tiles: List of all tiles from tileset
        geometric_error_threshold: Optional maximum geometric error to include
        
    Returns:
        List of TileInfo objects representing highest LOD tiles
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_filter_leaf_tiles():
    """Test filtering to only leaf tiles."""
    tiles = [
        TileInfo("parent.b3dm", 10.0, False, {}),
        TileInfo("child1.b3dm", 1.0, True, {}),
        TileInfo("child2.b3dm", 1.0, True, {})
    ]
    
    highest_lod = filter_highest_lod_tiles(tiles)
    assert len(highest_lod) == 2
    assert all(t.is_leaf for t in highest_lod)

def test_filter_by_geometric_error():
    """Test filtering by geometric error threshold."""
    tiles = [
        TileInfo("tile1.b3dm", 0.1, True, {}),
        TileInfo("tile2.b3dm", 0.5, True, {}),
        TileInfo("tile3.b3dm", 1.0, True, {})
    ]
    
    highest_lod = filter_highest_lod_tiles(tiles, geometric_error_threshold=0.6)
    assert len(highest_lod) == 2
    assert all(t.geometric_error <= 0.6 for t in highest_lod)

def test_filter_empty_list():
    """Test filtering empty tile list."""
    highest_lod = filter_highest_lod_tiles([])
    assert len(highest_lod) == 0
```

---

## PHASE 2: Tile Content Loader (tile_content_loader.py)

### Task 2.1: Implement parse_b3dm_header Function
**File**: `src/tile_content_loader.py`

**Implement**:
```python
import struct
from typing import Tuple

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
    # Header format:
    # - magic: 4 bytes ('b3dm')
    # - version: 4 bytes (uint32)
    # - byteLength: 4 bytes (uint32)
    # - featureTableJSONByteLength: 4 bytes (uint32)
    # - featureTableBinaryByteLength: 4 bytes (uint32)
    # - batchTableJSONByteLength: 4 bytes (uint32)
    # - batchTableBinaryByteLength: 4 bytes (uint32)
    # Total: 28 bytes
    pass
```

**Unit Tests**:
```python
def test_parse_b3dm_header_valid():
    """Test parsing valid b3dm header."""
    header = struct.pack(
        '<4sIIIIII',
        b'b3dm',  # magic
        1,        # version
        1000,     # byteLength
        100,      # featureTableJSONByteLength
        200,      # featureTableBinaryByteLength
        50,       # batchTableJSONByteLength
        0         # batchTableBinaryByteLength
    )
    
    version, byte_length, ft_json_len, ft_bin_len = parse_b3dm_header(header)
    assert version == 1
    assert byte_length == 1000
    assert ft_json_len == 100
    assert ft_bin_len == 200

def test_parse_b3dm_header_invalid_magic():
    """Test error handling for invalid magic header."""
    header = struct.pack('<4sIIIIII', b'xxxx', 1, 1000, 0, 0, 0, 0)
    
    with pytest.raises(ValueError, match="Invalid b3dm magic header"):
        parse_b3dm_header(header)

def test_parse_b3dm_header_too_short():
    """Test error handling for truncated header."""
    header = b'b3dm'  # Only 4 bytes instead of 28
    
    with pytest.raises(ValueError, match="too short"):
        parse_b3dm_header(header)
```

---

### Task 2.2: Implement extract_gltf_from_b3dm Function
**File**: `src/tile_content_loader.py`

**Implement**:
```python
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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_extract_gltf_from_b3dm():
    """Test extracting glTF data from b3dm."""
    gltf_data = b'GLB_DATA_HERE' + b'\x00' * 100
    
    # Build b3dm with minimal header
    header = struct.pack(
        '<4sIIIIII',
        b'b3dm',
        1,
        28 + len(gltf_data),  # total length
        0, 0, 0, 0  # no feature/batch tables
    )
    b3dm_data = header + gltf_data
    
    extracted = extract_gltf_from_b3dm(b3dm_data)
    assert extracted.startswith(b'GLB_DATA_HERE')
    assert len(extracted) == len(gltf_data)

def test_extract_gltf_with_feature_table():
    """Test extracting glTF when feature table is present."""
    feature_json = b'{"BATCH_LENGTH":10}'
    feature_json_padded = feature_json + b' ' * (32 - len(feature_json))
    feature_binary = b'\x00' * 40
    gltf_data = b'GLB' + b'\x00' * 50
    
    header = struct.pack(
        '<4sIIIIII',
        b'b3dm',
        1,
        28 + len(feature_json_padded) + len(feature_binary) + len(gltf_data),
        len(feature_json_padded),
        len(feature_binary),
        0, 0
    )
    b3dm_data = header + feature_json_padded + feature_binary + gltf_data
    
    extracted = extract_gltf_from_b3dm(b3dm_data)
    assert extracted == gltf_data
```

---

### Task 2.3: Implement load_tile_content Function
**File**: `src/tile_content_loader.py`

**Implement**:
```python
from pathlib import Path
from pygltflib import GLTF2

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
    # Implementation here
    # 1. Resolve full path
    # 2. Detect format (.b3dm, .glb, .gltf)
    # 3. If b3dm, extract glTF first
    # 4. Load with pygltflib
    pass
```

**Unit Tests**:
```python
def test_load_glb_file(tmp_path):
    """Test loading GLB file directly."""
    # Create minimal valid GLB file
    # (Use pygltflib to create test fixture)
    glb_path = tmp_path / "test.glb"
    # ... create test GLB ...
    
    gltf = load_tile_content("test.glb", tmp_path)
    assert isinstance(gltf, GLTF2)

def test_load_b3dm_file(tmp_path):
    """Test loading b3dm file with embedded GLB."""
    # Create test b3dm file
    b3dm_path = tmp_path / "test.b3dm"
    # ... create test b3dm ...
    
    gltf = load_tile_content("test.b3dm", tmp_path)
    assert isinstance(gltf, GLTF2)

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
```

---

## PHASE 3: Geometry Analyzer (geometry_analyzer.py)

### Task 3.1: Create MeshData Data Class
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
import numpy as np
from dataclasses import dataclass
from typing import Optional

@dataclass
class MeshData:
    """Extracted mesh geometry data."""
    positions: np.ndarray  # Shape: (n_vertices, 3) - XYZ positions
    indices: np.ndarray    # Shape: (n_triangles, 3) - Triangle vertex indices
    uvs: Optional[np.ndarray] = None  # Shape: (n_vertices, 2) - UV coordinates
    normals: Optional[np.ndarray] = None  # Shape: (n_vertices, 3)
```

**Unit Tests**:
```python
def test_mesh_data_creation():
    """Test MeshData creation with required fields."""
    positions = np.array([[0,0,0], [1,0,0], [0,1,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    
    mesh = MeshData(positions=positions, indices=indices)
    assert mesh.positions.shape == (3, 3)
    assert mesh.indices.shape == (1, 3)
    assert mesh.uvs is None

def test_mesh_data_with_uvs():
    """Test MeshData with UV coordinates."""
    positions = np.array([[0,0,0], [1,0,0], [0,1,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    uvs = np.array([[0,0], [1,0], [0,1]], dtype=np.float32)
    
    mesh = MeshData(positions=positions, indices=indices, uvs=uvs)
    assert mesh.uvs.shape == (3, 2)
```

---

### Task 3.2: Implement extract_mesh_data Function
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
from pygltflib import GLTF2
import numpy as np
from typing import List

def extract_mesh_data(gltf: GLTF2) -> List[MeshData]:
    """
    Extract mesh geometry from glTF object.
    
    Args:
        gltf: GLTF2 object from pygltflib
        
    Returns:
        List of MeshData objects, one per primitive
        
    Notes:
        - Handles accessor/bufferView indirection
        - Converts buffer data to numpy arrays
        - Extracts POSITION, TEXCOORD_0, indices
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_extract_mesh_data_single_triangle():
    """Test extracting simple triangle mesh."""
    # Create minimal GLTF2 with one triangle
    gltf = create_test_gltf_triangle()  # Helper function
    
    meshes = extract_mesh_data(gltf)
    assert len(meshes) == 1
    assert meshes[0].positions.shape == (3, 3)
    assert meshes[0].indices.shape == (1, 3)

def test_extract_mesh_data_with_uvs():
    """Test extracting mesh with UV coordinates."""
    gltf = create_test_gltf_with_uvs()
    
    meshes = extract_mesh_data(gltf)
    assert meshes[0].uvs is not None
    assert meshes[0].uvs.shape[1] == 2

def test_extract_mesh_data_multiple_primitives():
    """Test extracting glTF with multiple mesh primitives."""
    gltf = create_test_gltf_multi_mesh()
    
    meshes = extract_mesh_data(gltf)
    assert len(meshes) > 1

def test_extract_mesh_data_no_uvs():
    """Test handling mesh without UV coordinates."""
    gltf = create_test_gltf_no_uvs()
    
    meshes = extract_mesh_data(gltf)
    assert meshes[0].uvs is None
```

---

### Task 3.3: Implement calculate_triangle_area_3d Function
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
import numpy as np

def calculate_triangle_area_3d(v0: np.ndarray, v1: np.ndarray, v2: np.ndarray) -> float:
    """
    Calculate area of triangle in 3D space.
    
    Args:
        v0, v1, v2: Triangle vertices as (3,) arrays [x, y, z]
        
    Returns:
        Area in square units
        
    Formula:
        area = 0.5 * ||cross(v1-v0, v2-v0)||
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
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
```

---

### Task 3.4: Implement calculate_triangle_area_2d Function
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
def calculate_triangle_area_2d(uv0: np.ndarray, uv1: np.ndarray, uv2: np.ndarray) -> float:
    """
    Calculate area of triangle in 2D UV space.
    
    Args:
        uv0, uv1, uv2: Triangle UV coordinates as (2,) arrays [u, v]
        
    Returns:
        Area in UV space (unitless, 0-1 range typically)
        
    Formula:
        area = 0.5 * |((u1-u0)*(v2-v0) - (u2-u0)*(v1-v0))|
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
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
```

---

### Task 3.5: Implement count_polygons Function
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
from typing import List

def count_polygons(meshes: List[MeshData]) -> int:
    """
    Count total number of triangles across all meshes.
    
    Args:
        meshes: List of MeshData objects
        
    Returns:
        Total triangle count
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_count_polygons_single_mesh():
    """Test counting polygons in single mesh."""
    positions = np.zeros((6, 3))
    indices = np.array([[0,1,2], [3,4,5]])
    mesh = MeshData(positions=positions, indices=indices)
    
    count = count_polygons([mesh])
    assert count == 2

def test_count_polygons_multiple_meshes():
    """Test counting polygons across multiple meshes."""
    mesh1 = MeshData(np.zeros((3, 3)), np.array([[0,1,2]]))
    mesh2 = MeshData(np.zeros((6, 3)), np.array([[0,1,2], [3,4,5]]))
    
    count = count_polygons([mesh1, mesh2])
    assert count == 3

def test_count_polygons_empty():
    """Test counting with no meshes."""
    count = count_polygons([])
    assert count == 0
```

---

### Task 3.6: Implement calculate_pixel_size_per_triangle Function
**File**: `src/geometry_analyzer.py`

**Implement**:
```python
from dataclasses import dataclass
import numpy as np

@dataclass
class TrianglePixelData:
    """Pixel size data for a single triangle."""
    world_area: float  # Square meters (or scene units)
    uv_area: float     # UV space area (0-1 range)
    texture_width: int
    texture_height: int
    pixel_size: float  # Meters per pixel (or scene units per pixel)
    texel_density: float  # Pixels per square meter

def calculate_pixel_size_per_triangle(
    mesh: MeshData,
    texture_width: int,
    texture_height: int,
    transform: Optional[np.ndarray] = None
) -> List[TrianglePixelData]:
    """
    Calculate pixel size for each triangle in mesh.
    
    Args:
        mesh: MeshData with positions, indices, and UVs
        texture_width: Width of texture in pixels
        texture_height: Height of texture in pixels
        transform: Optional 4x4 transform matrix to apply to positions
        
    Returns:
        List of TrianglePixelData for each triangle
        
    Notes:
        - Skips triangles without UV coordinates
        - Skips degenerate triangles (zero area)
        - Applies transform if provided
    """
    # Implementation here
    # For each triangle:
    #   1. Get 3D vertices and apply transform
    #   2. Calculate 3D area
    #   3. Get UV vertices
    #   4. Calculate UV area
    #   5. Calculate pixels allocated: uv_area * width * height
    #   6. Calculate pixel size: sqrt(world_area / pixels_allocated)
    #   7. Calculate texel density: pixels_allocated / world_area
    pass
```

**Unit Tests**:
```python
def test_calculate_pixel_size_simple():
    """Test pixel size calculation for simple case."""
    # 1m x 1m triangle in world space
    positions = np.array([[0,0,0], [1,0,0], [0,1,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    # Takes up 0.25 of UV space (half of 0.5 x 0.5 square)
    uvs = np.array([[0,0], [0.5,0], [0,0.5]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)
    
    # 512x512 texture
    results = calculate_pixel_size_per_triangle(mesh, 512, 512)
    
    assert len(results) == 1
    assert np.isclose(results[0].world_area, 0.5)
    assert np.isclose(results[0].uv_area, 0.125)  # 0.5 * 0.5 * 0.5
    # pixels_allocated = 0.125 * 512 * 512 = 32768
    # pixel_size = sqrt(0.5 / 32768) ≈ 0.00391
    assert results[0].pixel_size > 0

def test_calculate_pixel_size_with_transform():
    """Test pixel size with scale transform."""
    positions = np.array([[0,0,0], [1,0,0], [0,1,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    uvs = np.array([[0,0], [1,0], [0,1]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)
    
    # 2x scale transform
    transform = np.array([
        [2,0,0,0],
        [0,2,0,0],
        [0,0,2,0],
        [0,0,0,1]
    ], dtype=np.float32)
    
    results = calculate_pixel_size_per_triangle(mesh, 256, 256, transform)
    
    # Area should be 4x larger (2x scale squared)
    assert np.isclose(results[0].world_area, 2.0)

def test_calculate_pixel_size_no_uvs():
    """Test handling mesh without UVs."""
    positions = np.array([[0,0,0], [1,0,0], [0,1,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    mesh = MeshData(positions, indices, uvs=None)
    
    results = calculate_pixel_size_per_triangle(mesh, 256, 256)
    assert len(results) == 0

def test_calculate_pixel_size_degenerate_triangle():
    """Test skipping degenerate triangles."""
    positions = np.array([[0,0,0], [0,0,0], [0,0,0]], dtype=np.float32)
    indices = np.array([[0,1,2]], dtype=np.uint32)
    uvs = np.array([[0,0], [1,0], [0,1]], dtype=np.float32)
    mesh = MeshData(positions, indices, uvs)
    
    results = calculate_pixel_size_per_triangle(mesh, 256, 256)
    assert len(results) == 0  # Should skip zero-area triangle
```

---

## PHASE 4: Texture Analyzer (texture_analyzer.py)

### Task 4.1: Create TextureInfo Data Class
**File**: `src/texture_analyzer.py`

**Implement**:
```python
from dataclasses import dataclass

@dataclass
class TextureInfo:
    """Information about a texture."""
    index: int
    width: int
    height: int
    total_pixels: int
    format: str  # e.g., 'PNG', 'JPEG'
    source: str  # 'embedded' or file path
```

**Unit Tests**:
```python
def test_texture_info_creation():
    """Test TextureInfo creation."""
    info = TextureInfo(
        index=0,
        width=512,
        height=512,
        total_pixels=262144,
        format='PNG',
        source='embedded'
    )
    assert info.width == 512
    assert info.height == 512
    assert info.total_pixels == 512 * 512
```

---

### Task 4.2: Implement extract_texture_info Function
**File**: `src/texture_analyzer.py`

**Implement**:
```python
from pygltflib import GLTF2
from typing import List
from PIL import Image
import io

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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_extract_texture_info_embedded():
    """Test extracting info from embedded texture."""
    gltf = create_test_gltf_with_embedded_texture()
    
    textures = extract_texture_info(gltf)
    assert len(textures) > 0
    assert textures[0].width > 0
    assert textures[0].height > 0
    assert textures[0].source == 'embedded'

def test_extract_texture_info_external():
    """Test extracting info from external texture reference."""
    gltf = create_test_gltf_with_external_texture()
    
    textures = extract_texture_info(gltf)
    assert len(textures) > 0
    assert textures[0].source != 'embedded'

def test_extract_texture_info_no_textures():
    """Test glTF without textures."""
    gltf = create_test_gltf_no_textures()
    
    textures = extract_texture_info(gltf)
    assert len(textures) == 0
```

---

### Task 4.3: Implement calculate_total_texture_resolution Function
**File**: `src/texture_analyzer.py`

**Implement**:
```python
def calculate_total_texture_resolution(textures: List[TextureInfo]) -> int:
    """
    Calculate total pixel count across all textures.
    
    Args:
        textures: List of TextureInfo objects
        
    Returns:
        Total number of pixels
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_calculate_total_single_texture():
    """Test total resolution with single texture."""
    textures = [TextureInfo(0, 512, 512, 262144, 'PNG', 'embedded')]
    
    total = calculate_total_texture_resolution(textures)
    assert total == 262144

def test_calculate_total_multiple_textures():
    """Test total resolution with multiple textures."""
    textures = [
        TextureInfo(0, 512, 512, 262144, 'PNG', 'embedded'),
        TextureInfo(1, 1024, 1024, 1048576, 'PNG', 'embedded')
    ]
    
    total = calculate_total_texture_resolution(textures)
    assert total == 262144 + 1048576

def test_calculate_total_no_textures():
    """Test with no textures."""
    total = calculate_total_texture_resolution([])
    assert total == 0
```

---

## PHASE 5: Statistics Calculator (statistics_calculator.py)

### Task 5.1: Create PixelSizeStatistics Data Class
**File**: `src/statistics_calculator.py`

**Implement**:
```python
from dataclasses import dataclass
from typing import List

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
```

**Unit Tests**:
```python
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
        histogram_counts=[500, 450]
    )
    assert stats.mean == 0.01
    assert stats.total_triangles == 1000
```

---

### Task 5.2: Implement calculate_statistics Function
**File**: `src/statistics_calculator.py`

**Implement**:
```python
import numpy as np
from typing import List
from geometry_analyzer import TrianglePixelData

def calculate_statistics(
    triangle_data: List[TrianglePixelData],
    num_histogram_bins: int = 20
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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_calculate_statistics_uniform():
    """Test statistics with uniform pixel sizes."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0)
        for _ in range(100)
    ]
    
    stats = calculate_statistics(triangle_data)
    assert np.isclose(stats.mean, 0.01, atol=1e-6)
    assert np.isclose(stats.std_dev, 0.0, atol=1e-6)
    assert stats.total_triangles == 100

def test_calculate_statistics_varied():
    """Test statistics with varied pixel sizes."""
    pixel_sizes = np.linspace(0.001, 0.1, 100)
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, ps, 1.0/ps)
        for ps in pixel_sizes
    ]
    
    stats = calculate_statistics(triangle_data)
    assert stats.min < stats.percentile_10 < stats.percentile_25
    assert stats.percentile_25 < stats.median < stats.percentile_75
    assert stats.percentile_75 < stats.percentile_90 < stats.max

def test_calculate_statistics_histogram():
    """Test histogram generation."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0)
        for _ in range(50)
    ]
    
    stats = calculate_statistics(triangle_data, num_histogram_bins=10)
    assert len(stats.histogram_bins) == 11  # n_bins + 1 edges
    assert len(stats.histogram_counts) == 10
    assert sum(stats.histogram_counts) == 50
```

---

## PHASE 6: Report Generator (report_generator.py)

### Task 6.1: Implement generate_text_report Function
**File**: `src/report_generator.py`

**Implement**:
```python
from statistics_calculator import PixelSizeStatistics
from texture_analyzer import TextureInfo
from typing import List

def generate_text_report(
    polygon_count: int,
    texture_info: List[TextureInfo],
    pixel_stats: PixelSizeStatistics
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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_generate_text_report():
    """Test text report generation."""
    textures = [TextureInfo(0, 512, 512, 262144, 'PNG', 'embedded')]
    stats = PixelSizeStatistics(
        mean=0.01, median=0.009, std_dev=0.002,
        min=0.005, max=0.02,
        percentile_10=0.007, percentile_25=0.008,
        percentile_75=0.012, percentile_90=0.015,
        total_triangles=1000, triangles_with_uvs=950,
        histogram_bins=[], histogram_counts=[]
    )
    
    report = generate_text_report(1000, textures, stats)
    assert "Polygon Count" in report
    assert "1000" in report
    assert "512x512" in report
    assert "0.01" in report
```

---

### Task 6.2: Implement generate_json_report Function
**File**: `src/report_generator.py`

**Implement**:
```python
import json

def generate_json_report(
    polygon_count: int,
    texture_info: List[TextureInfo],
    pixel_stats: PixelSizeStatistics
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
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_generate_json_report():
    """Test JSON report generation."""
    textures = [TextureInfo(0, 512, 512, 262144, 'PNG', 'embedded')]
    stats = PixelSizeStatistics(
        mean=0.01, median=0.009, std_dev=0.002,
        min=0.005, max=0.02,
        percentile_10=0.007, percentile_25=0.008,
        percentile_75=0.012, percentile_90=0.015,
        total_triangles=1000, triangles_with_uvs=950,
        histogram_bins=[], histogram_counts=[]
    )
    
    report = generate_json_report(1000, textures, stats)
    data = json.loads(report)
    assert data['polygon_count'] == 1000
    assert 'textures' in data
    assert 'pixel_size_statistics' in data
```

---

### Task 6.3: Implement generate_csv_report Function
**File**: `src/report_generator.py`

**Implement**:
```python
import csv
import io
from geometry_analyzer import TrianglePixelData

def generate_csv_report(triangle_data: List[TrianglePixelData]) -> str:
    """
    Generate CSV with per-triangle data.
    
    Args:
        triangle_data: List of TrianglePixelData
        
    Returns:
        CSV string with headers
    """
    # Implementation here
    pass
```

**Unit Tests**:
```python
def test_generate_csv_report():
    """Test CSV report generation."""
    triangle_data = [
        TrianglePixelData(1.0, 0.1, 512, 512, 0.01, 100.0),
        TrianglePixelData(2.0, 0.2, 512, 512, 0.015, 66.67)
    ]
    
    csv_text = generate_csv_report(triangle_data)
    lines = csv_text.strip().split('\n')
    assert len(lines) == 3  # Header + 2 rows
    assert 'world_area' in lines[0]
    assert 'pixel_size' in lines[0]
```

---

## PHASE 7: Main CLI Application (analyze_tileset.py)

### Task 7.1: Implement parse_arguments Function
**File**: `analyze_tileset.py`

**Implement**:
```python
import argparse

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Analyze 3D tileset for polygon count, texture resolution, and pixel size statistics.'
    )
    parser.add_argument(
        'tileset_path',
        help='Path to tileset.json file'
    )
    parser.add_argument(
        '--output-dir',
        default='./output',
        help='Directory for output reports (default: ./output)'
    )
    parser.add_argument(
        '--format',
        choices=['text', 'json', 'csv', 'all'],
        default='text',
        help='Output format (default: text)'
    )
    parser.add_argument(
        '--geometric-error-threshold',
        type=float,
        help='Maximum geometric error for tiles to include'
    )
    return parser.parse_args()
```

**Unit Tests**:
```python
def test_parse_arguments_minimal():
    """Test parsing minimal arguments."""
    sys.argv = ['analyze_tileset.py', 'tileset.json']
    args = parse_arguments()
    assert args.tileset_path == 'tileset.json'
    assert args.format == 'text'

def test_parse_arguments_full():
    """Test parsing all arguments."""
    sys.argv = [
        'analyze_tileset.py',
        'tileset.json',
        '--output-dir', './results',
        '--format', 'json',
        '--geometric-error-threshold', '0.5'
    ]
    args = parse_arguments()
    assert args.output_dir == './results'
    assert args.format == 'json'
    assert args.geometric_error_threshold == 0.5
```

---

### Task 7.2: Implement main Function
**File**: `analyze_tileset.py`

**Implement**:
```python
from pathlib import Path
from tileset_parser import parse_tileset_json, traverse_tile_tree, filter_highest_lod_tiles
from tile_content_loader import load_tile_content
from geometry_analyzer import extract_mesh_data, count_polygons, calculate_pixel_size_per_triangle
from texture_analyzer import extract_texture_info, calculate_total_texture_resolution
from statistics_calculator import calculate_statistics
from report_generator import generate_text_report, generate_json_report, generate_csv_report

def main():
    """Main application entry point."""
    # 1. Parse arguments
    # 2. Load and parse tileset
    # 3. Filter highest LOD tiles
    # 4. Process each tile:
    #    - Load content
    #    - Extract mesh data
    #    - Extract texture info
    #    - Calculate pixel sizes
    # 5. Aggregate results
    # 6. Calculate statistics
    # 7. Generate reports
    # 8. Save to files
    pass
```

**Integration Tests**:
```python
def test_main_end_to_end(tmp_path):
    """Test complete workflow with test tileset."""
    # Create test tileset structure
    tileset_dir = tmp_path / "tileset"
    tileset_dir.mkdir()
    
    # Create test tileset.json
    # Create test b3dm file
    # ... setup test data ...
    
    # Run main with test data
    sys.argv = [
        'analyze_tileset.py',
        str(tileset_dir / 'tileset.json'),
        '--output-dir', str(tmp_path / 'output')
    ]
    
    main()
    
    # Verify outputs
    output_dir = tmp_path / 'output'
    assert (output_dir / 'report.txt').exists()
```

---

## Test Fixtures and Helpers

### Task 8.1: Create Test Fixture Generation Functions
**File**: `tests/test_fixtures/fixture_generator.py`

**Implement helper functions**:
```python
def create_test_gltf_triangle():
    """Create minimal GLTF2 with single triangle."""
    pass

def create_test_gltf_with_uvs():
    """Create GLTF2 with UV coordinates."""
    pass

def create_test_b3dm_file(gltf_data: bytes) -> bytes:
    """Create b3dm file wrapping glTF data."""
    pass

def create_test_tileset_json():
    """Create test tileset.json structure."""
    pass
```

---

## Dependencies (requirements.txt)

```
numpy>=1.20.0
pygltflib>=1.15.0
Pillow>=9.0.0
pytest>=7.0.0
```

---

## Validation Checklist

Each task is complete when:
- [ ] Function is implemented with correct signature
- [ ] All unit tests pass
- [ ] Docstring is complete
- [ ] Type hints are included
- [ ] Edge cases are handled
- [ ] Error messages are informative

---

## Implementation Order

**Recommended sequence for AI agents:**

1. Phase 1: Tasks 1.1 → 1.2 → 1.3 → 1.4
2. Phase 2: Tasks 2.1 → 2.2 → 2.3
3. Phase 3: Tasks 3.1 → 3.2 → 3.3 → 3.4 → 3.5 → 3.6
4. Phase 4: Tasks 4.1 → 4.2 → 4.3
5. Phase 5: Tasks 5.1 → 5.2
6. Phase 6: Tasks 6.1 → 6.2 → 6.3
7. Phase 7: Tasks 7.1 → 7.2
8. Create test fixtures (Task 8.1)
9. Run integration tests

---

## Success Criteria

✅ All unit tests pass
✅ Integration test completes successfully
✅ Can process real 3D tileset
✅ Reports are accurate and informative
✅ Edge cases handled gracefully
