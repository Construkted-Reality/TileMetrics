# Implementation Plan: 3D Tileset Analysis Tool

## Overview
Create a Python tool to analyze photogrammetry-based 3D tilesets and extract:
1. Polygon count at the highest LOD level
2. Texture resolution (total pixels) at the highest LOD level  
3. Pixel size statistics (distribution) for textures at the highest LOD level

## Phase 1: Tileset Parsing & LOD Identification

### 1.1 Parse tileset.json
- Load and parse the root tileset.json file
- Traverse the tile hierarchy tree structure
- Handle both inline tile definitions and external tileset references

### 1.2 Identify Highest LOD Tiles
- Identify leaf nodes (tiles with no children) as highest detail level
- Filter by lowest geometric error values (highest detail)
- Support both "REPLACE" and "ADD" refinement strategies
- Collect URIs/paths to all highest LOD tile content files

### 1.3 Handle Tile Formats
- Support b3dm (Batched 3D Model) format - most common for photogrammetry
- Support direct glTF/GLB content (newer 3D Tiles 1.1 format)
- Parse b3dm wrapper to extract embedded glTF/GLB data

## Phase 2: Geometry & Texture Extraction

### 2.1 Parse glTF/GLB Content
- Use pygltflib or similar library to parse glTF 2.0 data
- Extract mesh primitives (vertices, indices, UV coordinates)
- Handle multiple meshes per tile
- Support Draco compression if present (KHR_draco_mesh_compression extension)

### 2.2 Extract Polygon Data
- Count triangles from index buffers (indices / 3)
- Extract vertex positions from accessors/bufferViews
- Extract UV texture coordinates (TEXCOORD_0 attribute)
- Aggregate counts across all highest LOD tiles

### 2.3 Extract Texture Data
- Identify textures referenced by materials
- Extract embedded texture images from GLB binary chunks
- Load external texture images if referenced by URI
- Record texture dimensions (width × height in pixels)
- Calculate total texture resolution (sum of all texture pixels)

## Phase 3: Pixel Size Calculation

### 3.1 Calculate Texel Density per Triangle
For each triangle, compute:
- **World-space area**: Using 3D vertex positions (Heron's formula or cross product)
- **UV-space area**: Using 2D UV coordinates  
- **Texture pixels allocated**: UV area × texture resolution (width × height)
- **Texel density**: texture pixels / world-space area (pixels/m²)

### 3.2 Calculate Physical Pixel Size
For each triangle:
- **Pixel size (m/pixel)**: √(world-space area / texture pixels allocated)
- This represents the approximate edge length of one square pixel in world space

### 3.3 Generate Statistics
- Collect pixel sizes across all triangles in highest LOD
- Calculate distribution statistics:
  - Mean, median, mode
  - Standard deviation
  - Min, max, percentiles (10th, 25th, 75th, 90th)
  - Histogram bins for visualization
- Weight statistics by triangle area (larger triangles contribute more)

## Phase 4: Output & Reporting

### 4.1 Summary Report
- Total polygon count (highest LOD)
- Total texture resolution (sum of all texture pixels)
- Per-texture breakdown (dimensions, format)
- Pixel size statistics table
- Texel density statistics

### 4.2 Detailed CSV Export
- Per-triangle data: world area, UV area, pixel size, texel density
- Per-tile summary statistics
- Per-texture information

### 4.3 Visualization (Optional)
- Histogram of pixel size distribution
- Texel density heatmap concept

## Phase 5: Implementation Details

### 5.1 Required Libraries
- `json` - Parse tileset.json
- `pygltflib` or `trimesh` - Parse glTF/GLB files
- `numpy` - Numerical computations
- `PIL/Pillow` - Image dimension extraction
- `struct` - Parse b3dm binary headers
- `pathlib` - File path handling

### 5.2 Key Algorithms

**Triangle area (3D world space):**
```
area = 0.5 * ||cross_product(v1-v0, v2-v0)||
```

**Triangle area (2D UV space):**
```
area = 0.5 * |((u1-u0)*(v2-v0) - (u2-u0)*(v1-v0))|
```

**Pixel size (meters per pixel):**
```
pixel_size = sqrt(world_area / (uv_area * texture_width * texture_height))
```

**Texel density (pixels per square meter):**
```
texel_density = (uv_area * texture_width * texture_height) / world_area
```

### 5.3 Edge Cases to Handle
- Missing UV coordinates (skip those triangles)
- Degenerate triangles (zero area)
- Multiple texture coordinates sets (use TEXCOORD_0)
- Untextured geometry (report separately)
- Transform matrices (apply to get world-space coordinates)
- Multiple LOD strategies in same tileset

## Phase 6: Tool Architecture

### 6.1 Main Components
- `TilesetParser` - Parse tileset.json hierarchy
- `TileContentLoader` - Load and parse b3dm/glTF files  
- `GeometryAnalyzer` - Extract mesh data and compute geometry
- `TextureAnalyzer` - Extract texture info and compute pixel sizes
- `StatisticsCalculator` - Generate statistical summaries
- `ReportGenerator` - Format and output results

### 6.2 CLI Interface
```bash
python analyze_tileset.py <tileset_path> [options]
  --output-dir: Where to save reports
  --format: json|csv|text
  --include-viz: Generate visualizations
  --geometric-error-threshold: Filter tiles by max geometric error
```

### 6.3 Example Usage
```bash
# Basic analysis
python analyze_tileset.py /path/to/tileset.json

# With custom output
python analyze_tileset.py /path/to/tileset.json --output-dir ./results --format csv

# Only tiles with geometric error below threshold
python analyze_tileset.py /path/to/tileset.json --geometric-error-threshold 0.5
```

## Technical Background

### 3D Tiles Format Structure
- **tileset.json**: Root file defining the hierarchy
- **Tiles**: Nodes in the tree with bounding volumes and geometric error
- **Content**: Renderable data (b3dm, glTF/GLB, pnts, i3dm)
- **Geometric Error**: Drives LOD selection - lower values = higher detail
- **Leaf Nodes**: Tiles with no children = highest detail level

### b3dm Format
- Binary wrapper around glTF/GLB data
- Header: 28 bytes (magic "b3dm", version, lengths)
- Feature Table: Batch metadata (optional)
- Batch Table: Per-feature properties (optional)
- Binary Body: Embedded glTF/GLB

### glTF Structure for Meshes
- **Accessors**: Typed views into binary buffers
- **BufferViews**: Slices of binary data
- **Meshes**: Collections of primitives
- **Primitives**: Individual renderable objects with attributes
  - POSITION: Vertex coordinates (vec3)
  - TEXCOORD_0: UV coordinates (vec2)
  - NORMAL: Vertex normals (vec3)
  - indices: Triangle indices
- **Materials**: PBR materials with texture references
- **Textures**: Image references and samplers
- **Images**: Embedded or external image data

### Texture Coordinate (UV) Mapping
- UV coordinates map 3D vertices to 2D texture space
- Range: [0, 1] for normalized coordinates
- Each triangle has 3 vertices with (u,v) coordinates
- Triangles in UV space correspond to texture pixel regions
- Pixel size varies across mesh based on UV layout efficiency

## Deliverables
1. Python script(s) implementing the analysis tool
2. `requirements.txt` with dependencies
3. `README.md` with usage instructions
4. Example output reports
5. Documentation of assumptions and limitations

## Success Criteria
- Correctly identify and process all highest LOD tiles
- Accurate polygon counting across entire highest LOD
- Correct texture resolution totals
- Meaningful pixel size statistics with proper units (meters/pixel)
- Handle edge cases gracefully with warnings
- Clear, informative output reports
