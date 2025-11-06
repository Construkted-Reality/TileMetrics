# TileMetrics

A Python tool for analyzing 3D tilesets created from photogrammetry data. Extracts polygon counts, texture resolution statistics, and pixel size distribution from the highest level of detail (LOD) in the tileset.

## Features

- **Polygon Count**: Counts all triangles at the highest LOD level
- **Texture Resolution**: Calculates total texture pixels and per-texture breakdown
- **Pixel Size Statistics**: Computes pixel size distribution (meters/pixel) with detailed statistics:
  - Mean, median, standard deviation
  - Percentiles (10th, 25th, 75th, 90th)
  - Min/max values
  - Histogram distribution

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

### Requirements

- Python 3.7+
- numpy >= 1.20.0
- pygltflib >= 1.15.0
- Pillow >= 9.0.0
- pytest >= 7.0.0 (for testing)

## Usage

### Basic Usage

```bash
python tilemetrics.py /path/to/tileset.json
```

This will analyze the tileset and generate a text report in `./output/report.txt`.

### Command Line Options

```bash
python tilemetrics.py <tileset_path> [options]

Arguments:
  tileset_path                Path to tileset.json file

Options:
  --output-dir DIR            Directory for output reports (default: ./output)
  --format {text,json,csv,all}  Output format (default: text)
  --geometric-error-threshold FLOAT  Maximum geometric error for tiles to include
  -h, --help                  Show help message
```

### Examples

**Generate all report formats:**
```bash
python tilemetrics.py my_tileset.json --format all --output-dir ./results
```

**Filter by geometric error:**
```bash
python tilemetrics.py my_tileset.json --geometric-error-threshold 0.5
```

**JSON output:**
```bash
python tilemetrics.py my_tileset.json --format json --output-dir ./analysis
```

## Output Formats

### Text Report (`--format text`)

Human-readable report with:
- Polygon count summary
- Texture resolution breakdown
- Pixel size statistics with percentiles
- Texel density information

Example output:
```
======================================================================
TILEMETRICS ANALYSIS REPORT
======================================================================

POLYGON COUNT (Highest LOD)
----------------------------------------------------------------------
Total Triangles: 1,234,567

TEXTURE RESOLUTION
----------------------------------------------------------------------
Total Textures: 25
Total Pixels: 134,217,728

Per-Texture Breakdown:
  Texture 0: 2048x2048 (4,194,304 pixels, PNG, embedded)
  ...

PIXEL SIZE STATISTICS
----------------------------------------------------------------------
Triangles Analyzed: 1,200,000 (of 1,234,567 total)

Mean Pixel Size:   0.012500 meters/pixel
Median Pixel Size: 0.011200 meters/pixel
Std Deviation:     0.003400

Min:  0.005000 meters/pixel
10%:  0.008000 meters/pixel
25%:  0.009500 meters/pixel
50%:  0.011200 meters/pixel
75%:  0.014000 meters/pixel
90%:  0.017000 meters/pixel
Max:  0.025000 meters/pixel

Mean Texel Density: 6400.00 pixels/m²
======================================================================
```

### JSON Report (`--format json`)

Machine-readable JSON with complete statistics including histogram data:
```json
{
  "polygon_count": 1234567,
  "textures": [...],
  "total_texture_pixels": 134217728,
  "pixel_size_statistics": {
    "mean": 0.0125,
    "median": 0.0112,
    ...
  }
}
```

### CSV Export (`--format csv`)

Per-triangle data export with columns:
- triangle_index
- world_area (square meters)
- uv_area (UV space)
- texture_width
- texture_height
- pixel_size (meters/pixel)
- texel_density (pixels/m²)

## How It Works

### 1. Tileset Parsing
- Loads and parses `tileset.json`
- Traverses the tile hierarchy tree
- Identifies leaf nodes (highest detail tiles)
- Filters by geometric error threshold if specified

### 2. Content Loading
- Supports `.b3dm` (Batched 3D Model) format
- Supports direct `.glb`/`.gltf` formats
- Extracts embedded glTF/GLB data from b3dm wrappers

### 3. Geometry Analysis
- Extracts mesh primitives from glTF data
- Counts triangles across all meshes
- Extracts vertex positions and UV coordinates
- Applies transform matrices if present

### 4. Texture Analysis
- Extracts texture dimensions from embedded images
- Supports PNG, JPEG formats
- Calculates total texture resolution

### 5. Pixel Size Calculation
For each triangle:
- Calculates world-space area (using 3D vertex positions)
- Calculates UV-space area (using 2D texture coordinates)
- Determines texture pixels allocated: `uv_area × texture_width × texture_height`
- Computes pixel size: `sqrt(world_area / pixels_allocated)`

### 6. Statistical Analysis
- Area-weighted statistics (larger triangles contribute more)
- Percentile calculations using cumulative area distribution
- Histogram generation (log-scale for wide ranges)

## Project Structure

```
tilemetrics/
├── src/
│   ├── tileset_parser.py       # Parse tileset.json and hierarchy
│   ├── tile_content_loader.py  # Load b3dm/glTF files
│   ├── geometry_analyzer.py    # Extract mesh data and compute geometry
│   ├── texture_analyzer.py     # Extract texture information
│   ├── statistics_calculator.py # Calculate statistics
│   └── report_generator.py     # Generate output reports
├── tests/
│   ├── test_tileset_parser.py
│   ├── test_tile_content_loader.py
│   ├── test_geometry_analyzer.py
│   ├── test_texture_analyzer.py
│   ├── test_statistics_calculator.py
│   └── test_report_generator.py
├── tilemetrics.py              # Main CLI application
├── requirements.txt
└── README.md
```

## Running Tests

Run the test suite:

```bash
./run_tests.sh
```

Or using pytest directly:

```bash
pytest tests/ -v
```

Run specific test file:

```bash
pytest tests/test_tileset_parser.py -v
```

## Technical Details

### 3D Tiles Format
- Hierarchical spatial data structure
- LOD selection based on geometric error
- Leaf nodes represent highest detail level
- Content formats: b3dm, glTF/GLB, pnts, i3dm

### Pixel Size Calculation
The tool calculates the physical size of texture pixels in world space:

**Formula:**
```
pixel_size (meters/pixel) = sqrt(world_area / texture_pixels_allocated)

where:
  world_area = 0.5 * ||cross(v1-v0, v2-v0)||  (3D triangle area)
  texture_pixels_allocated = uv_area * texture_width * texture_height
  uv_area = 0.5 * |((u1-u0)*(v2-v0) - (u2-u0)*(v1-v0))|  (2D UV triangle area)
```

### Limitations
- Only processes tiles with UV coordinates (textured geometry)
- Skips degenerate triangles (zero area)
- External texture references not fully supported
- Draco compression not yet supported

## Troubleshooting

**Error: "Tileset file not found"**
- Verify the path to tileset.json is correct
- Use absolute path if relative path doesn't work

**Warning: "Could not process tile"**
- Check that tile content files exist relative to tileset.json
- Verify tile format is supported (.b3dm, .glb, .gltf)

**No highest LOD tiles found**
- Try adjusting or removing `--geometric-error-threshold`
- Verify tileset has leaf nodes with content

**Missing UV coordinates**
- Some tiles may not have texture coordinates
- Tool will skip untextured triangles and report count

## Contributing

Contributions welcome! Please ensure:
- All tests pass (`pytest tests/`)
- New features include tests
- Code follows existing style

## License

This tool is provided as-is for analyzing 3D tilesets.

## References

- [3D Tiles Specification](https://docs.ogc.org/cs/22-025r4/22-025r4.html)
- [glTF 2.0 Specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)
- [Cesium 3D Tiles](https://cesium.com/why-cesium/3d-tiles/)
