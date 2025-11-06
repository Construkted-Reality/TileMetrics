# TileMetrics - Quick Start Guide

## What is TileMetrics?

**TileMetrics** is a Python tool that analyzes 3D tilesets from photogrammetry data and provides detailed metrics about polygon counts, texture resolution, and pixel size distribution at the highest level of detail.

## Installation

```bash
# Clone or download the repository
cd tiled_model_specs

# Install dependencies
pip install -r requirements.txt
```

## Basic Usage

Analyze a tileset in 3 simple steps:

```bash
# 1. Run TileMetrics on your tileset
python tilemetrics.py /path/to/your/tileset.json

# 2. View the report
cat ./output/report.txt

# 3. Done! 🎉
```

## Example Output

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

PIXEL SIZE STATISTICS
----------------------------------------------------------------------
Mean Pixel Size:   0.012500 meters/pixel
Median Pixel Size: 0.011200 meters/pixel
Min:  0.005000 meters/pixel
Max:  0.025000 meters/pixel
======================================================================
```

## Common Use Cases

### 1. Quality Assessment
Check if your photogrammetry dataset meets quality standards:
```bash
python tilemetrics.py scan.json --format text
```

### 2. Compare Multiple Scans
Generate JSON reports for programmatic comparison:
```bash
python tilemetrics.py scan1.json --format json --output-dir ./scan1
python tilemetrics.py scan2.json --format json --output-dir ./scan2
```

### 3. Detailed Analysis
Export per-triangle data for deep analysis:
```bash
python tilemetrics.py scan.json --format csv
# Opens triangle_data.csv with thousands of rows
```

### 4. Filter by Quality
Only analyze high-quality tiles:
```bash
python tilemetrics.py scan.json --geometric-error-threshold 0.5
```

## Command Options

| Option | Description | Example |
|--------|-------------|---------|
| `tileset_path` | Path to tileset.json (required) | `tileset.json` |
| `--output-dir` | Output directory | `--output-dir ./results` |
| `--format` | Output format (text/json/csv/all) | `--format all` |
| `--geometric-error-threshold` | Max geometric error | `--geometric-error-threshold 1.0` |

## What Gets Analyzed?

### 1. Polygon Count
- Total triangles at the finest detail level
- Only counts the highest LOD (leaf nodes)

### 2. Texture Resolution  
- Total pixels across all textures
- Per-texture breakdown (width × height)
- Format information (PNG, JPEG, etc.)

### 3. Pixel Size Statistics
- Physical size of texture pixels in world space
- Mean, median, standard deviation
- Percentiles (10th, 25th, 75th, 90th)
- Min and max values
- Histogram distribution

## Understanding Results

### Pixel Size (meters/pixel)
**Lower is better** = Higher resolution texture mapping

- `0.001 m/pixel` = Very high quality (1mm per pixel)
- `0.01 m/pixel` = High quality (1cm per pixel)
- `0.1 m/pixel` = Medium quality (10cm per pixel)
- `1.0 m/pixel` = Low quality (1m per pixel)

### Texel Density (pixels/m²)
**Higher is better** = More texture detail per surface area

- `1,000,000 pixels/m²` = Very high density
- `100,000 pixels/m²` = High density
- `10,000 pixels/m²` = Medium density
- `1,000 pixels/m²` = Low density

## Troubleshooting

**Problem:** "Tileset file not found"
- **Solution:** Use absolute path or check current directory

**Problem:** "No highest LOD tiles found"
- **Solution:** Remove `--geometric-error-threshold` or increase the value

**Problem:** "Could not process tile"
- **Solution:** Check that .b3dm or .glb files exist relative to tileset.json

**Problem:** Low triangle count with UVs
- **Solution:** Some meshes don't have texture coordinates (normal for untextured geometry)

## Next Steps

- Read the full [README.md](README.md) for detailed information
- Check [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for technical details
- Run tests: `./run_tests.sh`
- Modify source code in `src/` directory

## Support

For issues, questions, or contributions:
- Check existing documentation
- Review test cases in `tests/`
- Examine source code (well-documented)

## License

Provided as-is for analyzing 3D tilesets.

---

**TileMetrics** - Know your tileset metrics! 📊
